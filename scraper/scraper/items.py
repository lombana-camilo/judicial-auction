# Define here the models for your scraped items
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/items.html

import scrapy


class CourtDataItem(scrapy.Item):
    name = scrapy.Field()
    id_court = scrapy.Field()
    id_municipality = scrapy.Field()

class CourtStateItem(scrapy.Item):
    id_court= scrapy.Field()
    court_name= scrapy.Field()
    publication_title= scrapy.Field()
    fecha_publicacion= scrapy.Field()
    publication_url= scrapy.Field()
    documents= scrapy.Field()
    folder_url = scrapy.Field()
