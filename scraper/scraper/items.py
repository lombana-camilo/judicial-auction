# Define here the models for your scraped items
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/items.html

import scrapy


class CourtDataItem(scrapy.Item):
    name = scrapy.Field()
    id_court = scrapy.Field()
    id_municipality = scrapy.Field()
