import scrapy
from datetime import datetime
from urllib.parse import quote
import json

# 微博热搜数据源 - 每日更新，每天约50-100条
START_URLS = [
    'https://weibo.com/ajax/side/hotSearch',
    'https://weibo.com/ajax/v6/fuzzy/search/find',
]

class WeiboSpider(scrapy.Spider):
    """微博热搜爬虫"""
    name = "weibo"
    allowed_domains = ["weibo.com"]
    start_urls = START_URLS

    def __init__(self, *args, **kwargs):
        super(WeiboSpider, self).__init__(*args, **kwargs)
        self.total_items = 0
        self.max_items = int(kwargs.get('max_items', 100000))

    def parse(self, response):
        """解析微博热搜API响应"""
        try:
            data = json.loads(response.text)
            
            if 'data' in data and 'realtime' in data['data']:
                items = data['data']['realtime']
                
                for item in items:
                    if self.total_items >= self.max_items:
                        return
                    
                    try:
                        news_item = self._parse_weibo_item(item)
                        if news_item:
                            self.total_items += 1
                            yield news_item
                    except Exception as e:
                        self.logger.error(f"解析微博条目失败: {e}")
                        
        except Exception as e:
            self.logger.error(f"解析微博响应失败: {e}")

    def _parse_weibo_item(self, item):
        """解析单个微博热搜条目"""
        try:
            from multi_source_spiders.items import NewsItem
            
            data_item = NewsItem()
            data_item['title'] = item.get('note', item.get('word', ''))
            
            # 内容包含热度、排名等信息
            hot_value = item.get('num', 0)
            rank = item.get('rank', 0)
            content_parts = [
                f'来源: 微博热搜',
                f'热度: {hot_value}',
                f'排名: {rank}'
            ]
            
            # 提取话题描述
            if 'note' in item:
                content_parts.append(f'描述: {item.get("note", "")}')
            
            data_item['content'] = ' | '.join(content_parts)
            data_item['source_url'] = f"https://s.weibo.com/weibo?q={quote(data_item['title'])}"
            data_item['published_at'] = datetime.now().isoformat()
            
            # 生成内容哈希
            data_item.save_hash()
            
            return data_item
            
        except Exception as e:
            self.logger.error(f"解析微博条目失败: {e}")
            return None