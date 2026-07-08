import scrapy
import hashlib
from datetime import datetime


class NewsItem(scrapy.Item):
    """新闻数据Item"""
    title = scrapy.Field()
    content = scrapy.Field()
    source_url = scrapy.Field()
    published_at = scrapy.Field()
    hash = scrapy.Field()

    def generate_hash(self):
        """生成内容哈希值用于去重"""
        content_str = f"{self.get('title', '')}{self.get('content', '')}{self.get('source_url', '')}"
        return hashlib.sha256(content_str.encode('utf-8')).hexdigest()

    def save_hash(self):
        """保存哈希值"""
        self['hash'] = self.generate_hash()
        return self['hash']
