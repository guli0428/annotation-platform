import scrapy
from datetime import datetime
from urllib.parse import quote

# 今日头条 - 每日更新，每天约500-1000条
TAGS = ['科技', '娱乐', '体育', '财经', '教育', '健康', '历史', '军事']
START_URLS = []

for tag in TAGS:
    encoded_tag = quote(tag)
    for page in range(0, 200):  # 每个标签200页
        START_URLS.append(f'https://www.toutiao.com/api/search/content/?keyword={encoded_tag}&offset={page*20}&count=20&format=json')

class ToutiaoSpider(scrapy.Spider):
    """今日头条爬虫"""
    name = "toutiao"
    allowed_domains = ["toutiao.com"]
    start_urls = START_URLS

    def __init__(self, *args, **kwargs):
        super(ToutiaoSpider, self).__init__(*args, **kwargs)
        self.total_items = 0
        self.max_items = int(kwargs.get('max_items', 100000))

    def parse(self, response):
        """解析今日头条API响应"""
        try:
            import json
            data = json.loads(response.text)
            
            if 'data' in data:
                for item in data['data']:
                    if self.total_items >= self.max_items:
                        return
                    
                    try:
                        news_item = self._parse_toutiao_item(item)
                        if news_item:
                            self.total_items += 1
                            yield news_item
                    except Exception as e:
                        self.logger.error(f"解析今日头条条目失败: {e}")
                        
        except Exception as e:
            self.logger.error(f"解析今日头条响应失败: {e}")

    def _parse_toutiao_item(self, item):
        """解析单个今日头条条目"""
        try:
            from multi_source_spiders.items import NewsItem
            
            data_item = NewsItem()
            
            # 获取标题
            data_item['title'] = item.get('title', item.get('abstract', ''))
            
            # 内容
            content_parts = [
                f'来源: 今日头条',
            ]
            
            # 获取摘要
            abstract = item.get('abstract', '')
            if abstract:
                content_parts.append(f'摘要: {abstract[:200]}')
            
            # 获取作者
            source = item.get('source', item.get('media_name', ''))
            if source:
                content_parts.append(f'来源: {source}')
            
            data_item['content'] = ' | '.join(content_parts)
            data_item['source_url'] = item.get('article_url', item.get('item_url', ''))
            data_item['published_at'] = datetime.now().isoformat()
            
            data_item.save_hash()
            
            return data_item
            
        except Exception as e:
            self.logger.error(f"解析今日头条条目失败: {e}")
            return None