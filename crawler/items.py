import scrapy
from scrapy.item import Item, Field


class ReviewItem(Item):
    title = Field()
    content = Field()
    source_url = Field()
    published_at = Field()
    hash = Field()
