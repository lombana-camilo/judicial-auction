import scrapy

from db.models.courtModel import Court
from db.models.municipalityModel import Municipality
from db.postgres import get_db
from helpers.constructUrl import Category, construct_url, constructDocumentUrl
from helpers.loggin import generate_log_file_path
from scraper.items import CourtStateItem
from scraper.postprocessors.courtStateProcessor import CourtStateProcessor

class CourtStateSpider(scrapy.Spider):
    name = "courtStateSpider"
    
    custom_settings = {
        "LOG_FILE": generate_log_file_path("courtStateSpider"),
        "LOG_LEVEL": "INFO",
        "FEEDS": {generate_log_file_path("courtState",extension="json"): {"format": "json", "overwrite": True}}
    }

    _valid_publication_names = ["ESTADO","TRASLADO"]

    def __init__(self, *args, **kwargs):
        super(CourtStateSpider, self).__init__(*args, **kwargs)
        self.db_session = next(get_db())
        self.scraped_data = []


    def start_requests(self):
        try:
            self.logger.info("Fetching active municipalities and courts")
            active_municipalities_and_courts = (
                self.db_session.query(Municipality.id_municipality, Court)
                .join(Court, Court.id_municipality == Municipality.id_municipality)
                .filter(Municipality.active.is_(True))
                .filter(Court.id_court.isnot(None))
                .all()
            )

            if not active_municipalities_and_courts:
                self.logger.error("No active municipalities or valid courts found, aborting the scrape.")
                return

            self.logger.info(f"Total courts: {len(active_municipalities_and_courts)}")
            for _, court in active_municipalities_and_courts:
                url = construct_url(court.id_court, Category.DESPACHO)
                yield scrapy.Request(
                    url=url,
                    callback=self.parse,
                    meta={'id_court': court.id_court}
                )
        except Exception as e:
            self.logger.error(f"Error during start_requests: {str(e)}")
        finally:
            self.db_session.close()

    def parse(self, response, **kwargs):
        id_court = response.meta['id_court']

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

                # Filtering publications
                if not any(keyword in publication_title.upper() for keyword in self._valid_publication_names):
                    continue 

                publications_data.append(CourtStateItem({
                    "id_court": id_court,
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
                    "document_url": constructDocumentUrl(pdf_link)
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
                                "document_url" : constructDocumentUrl(doc_link)
                                })

            # case 3: links in main-title table
            if not documents:
                main_title_h2 = response.css("div.main-title h2::text").get("").strip().upper()
                if any(keyword in main_title_h2 for keyword in self._valid_publication_names):
                    last_row = response.css("div.main-title table tbody tr")[-1]  # Select the last row
                    link_element = last_row.css("td a[href*='.pdf']")
                    if link_element:
                        doc_name = link_element.css("::text").get("").strip()
                        doc_link = link_element.css("::attr(href)").get()
                        if doc_link:
                            documents.append({
                                "document_name": doc_name,
                                "document_url": constructDocumentUrl(doc_link)
                            })



            publication_data["documents"] = documents
            self.scraped_data.append(publication_data)

            yield publication_data
        except Exception as e:
            self.logger.error(f"Error processing PDF link: {str(e)}")

    def closed(self, spider):
        # Process all scraped data in bulk and update the database
        # self.logger.info("Processing scraped court data in bulk...")
        # processor = CourtStateProcessor(self.db_session, spider=self)
        # processor.process(self.scraped_data)
        if self.db_session:
            self.logger.info("Closing database session")
            self.db_session.close()



