from datetime import datetime, timedelta
import scrapy
from config.envs import envs

#db
from db.postgres import get_db

#helpers
from enums.categories import Category
from enums.spider_names import SpiderNames
from helpers.database_handler import DatabaseHandler
from helpers.logger import LoggerHelper
from helpers.url_builder import URLBuilder
from scraper.items import CourtStateItem

class CourtStateSpider(scrapy.Spider):
    name = SpiderNames.COURT_STATE.value
    
    custom_settings = {
        "LOG_FILE": LoggerHelper.generate_log_file_path("courtStateSpider"),
        "LOG_LEVEL": "INFO",
        "FEEDS": {LoggerHelper.generate_log_file_path("courtState",extension="json"): {"format": "json", "overwrite": True}},
        "DOWNLOAD_WARNSIZE": 100 * 1024 * 1024,  # 100 MB
        "DOWNLOAD_MAXSIZE": 200 * 1024 * 1024,  # 200 MB
    }

    _valid_publication_names = ["ESTADO","TRASLADO"]

    def __init__(self, *args, **kwargs):
        super(CourtStateSpider, self).__init__(*args, **kwargs)
        self.db_handler = DatabaseHandler(next(get_db()))
        self.cleanup_days = int(envs["cleanup"]["movements_and_files"])
        self.cutoff_date = datetime.now() - timedelta(days=self.cleanup_days)


    def start_requests(self):
        try:
            self.logger.info("Fetching active courts")
            active_courts = self.db_handler.fetch_active_courts()

            if not active_courts:
                self.logger.error("No active municipalities or valid courts found, aborting the scrape.")
                return

            self.logger.info(f"Total courts: {len(active_courts)}")
            for court in active_courts:
                url = URLBuilder.construct_url(court.id_court, Category.DESPACHO)
                yield scrapy.Request(
                    url=url,
                    callback=self.parse,
                    meta={
                        'id_court': court.id_court,
                        'court_name': court.name
                    }
                )
        except Exception as e:
            self.logger.error(f"Error during start_requests: {str(e)}")
        finally:
            self.db_handler.close()

    def parse(self, response, **kwargs):
        id_court = response.meta['id_court']
        court_name = response.meta['court_name']

        # Extract publication elements
        publications = response.css("ul.list-group .list-group-item")

        if not publications:
            self.logger.warning(f"No publications found on {response.url}.")
            return

        publications_data = []
        for idx, publication in enumerate(publications):
            try:
                link_element = publication.css("a")
                if not link_element:
                    continue

                publication_url = link_element.attrib.get("href")
                publication_title = link_element.css("::text").get("").strip()
                fecha_publicacion_text_elements = publication.css("p.publish-date::text").getall()
                fecha_publicacion = fecha_publicacion_text_elements[1].strip()

                try:
                    fecha_publicacion_date = datetime.strptime(fecha_publicacion, "%Y-%m-%d")
                except ValueError:
                    self.logger.warning(f"Invalid fecha_publicacion format: {fecha_publicacion}. Skipping.")
                    continue


                # Filtering publications
                if not any(keyword in publication_title.upper() for keyword in self._valid_publication_names):
                    continue 

                # Skip publications older than the cutoff date
                if fecha_publicacion_date < self.cutoff_date:
                    self.logger.info(f"Skipping publication '{publication_title}' with date {fecha_publicacion_date} as it exceeds cleanup_days.")
                    continue


                publications_data.append(CourtStateItem({
                    "id_court": id_court,
                    "court_name": court_name,
                    "publication_title": publication_title,
                    "fecha_publicacion": fecha_publicacion,
                    "publication_url": publication_url,
                    } ))
            except Exception as e:
                self.logger.error(f"Error extracting publication data: {str(e)}")
                continue

        for publication_data in publications_data:
            yield scrapy.Request(
                url=publication_data["publication_url"],
                callback=self.parse_documents,
                meta={'publication_data': publication_data}
            )

    def parse_documents(self, response):
        publication_data = response.meta['publication_data']
        publication_data["documents"] = []

        try:
            # searching for PDF links!
            documents = []

            # case 1: link in main title > p > a
            pdf_element = response.css("div.main-title p > a[href*='.pdf']")
            pdf_link = pdf_element.css("::attr(href)").get()
            pdf_name = pdf_element.css("::text").get("").strip()
            if pdf_link:
                documents.append({
                    "document_name":pdf_name,
                    "document_url": URLBuilder.construct_document_url(pdf_link)
                })

            # case 2: links in "div.docs-publicacion"
            if not documents:
                docs_section = response.css("div.docs-publicacion")
                if docs_section:
                    # Extract all PDF links and filter by keywords
                    pdf_rows = docs_section.css("table tbody tr")
                    for row in pdf_rows:
                        doc_name = row.css("td a::text").get("").strip().upper()
                        doc_link = row.css("td a::attr(href)").get()
                        
                        if doc_link and any(keyword in doc_name for keyword in self._valid_publication_names):
                            documents.append({
                                "document_name": doc_name,
                                "document_url" : URLBuilder.construct_document_url(doc_link)
                                })

            # case 3: links in main-title table
            if not documents:
                main_title_h2 = response.css("div.main-title h2::text").get("").strip().upper()
                if any(keyword in main_title_h2 for keyword in self._valid_publication_names):
                    table_rows = response.css("div.main-title table tbody tr")
                    if table_rows:
                        # Iterate through the rows in reverse order to get the last valid link
                        for row in reversed(table_rows):
                            link_element = row.css("td a[href*='.pdf']")
                            if link_element:
                                doc_name = link_element.css("::text").get("").strip()
                                doc_link = link_element.css("::attr(href)").get()
                                if doc_link:
                                    documents.append({
                                        "document_name": doc_name,
                                        "document_url": URLBuilder.construct_document_url(doc_link)
                                    })
                                    # Stop once a valid link is found
                                    break  

            if not documents:
                self.logger.warning(f"No documents found for the url {response.url}.")


            publication_data["documents"] = documents

            yield publication_data
        except Exception as e:
            self.logger.error(f"Error processing PDF link: {str(e)}")

    def closed(self, spider):
        if self.db_handler:
            self.logger.info("Closing database session")
            self.db_handler.close()



