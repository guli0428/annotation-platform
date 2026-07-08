import scrapy
from datetime import datetime
from urllib.parse import quote

# 知乎热榜 - 每日更新，每天约50条
START_URLS = [
    'https://www.zhihu.com/api/v3/feed/topstory/hot-lists/total',
    'https://www.zhihu.com/billboard',
]

class ZhihuSpider(scrapy.Spider):
    """知乎热榜爬虫"""
    name = "zhihu"
    allowed_domains = ["zhihu.com"]
    start_urls = START_URLS

    def __init__(self, *args, **kwargs):
        super(ZhihuSpider, self).__init__(*args, **kwargs)
        self.total_items = 0
        self.max_items = int(kwargs.get('max_items', 100000))

    def parse(self, response):
        """解析知乎热榜响应"""
        # 如果是API响应
        if 'api/v3/feed/topstory' in response.url:
            try:
                import json
                data = json.loads(response.text)
                
                if 'data' in data:
                    for item in data['data'][:50]:  # 前50条
                        if self.total_items >= self.max_items:
                            return
                        
                        try:
                            news_item = self._parse_zhihu_item(item)
                            if news_item:
                                self.total_items += 1
                                yield news_item
                        except Exception as e:
                            self.logger.error(f"解析知乎条目失败: {e}")
                            
            except Exception as e:
                self.logger.error(f"解析知乎API响应失败: {e}")
                
        # 如果是页面响应
        else:
            items = response.css('div.HotItem')
            for item in items:
                if self.total_items >= self.max_items:
                    return
                
                try:
                    news_item = self._parse_zhihu_page_item(item)
                    if news_item:
                        self.total_items += 1
                        yield news_item
                except Exception as e:
                    self.logger.error(f"解析知乎页面条目失败: {e}")

    def _parse_zhihu_item(self, item):
        """解析单个知乎热榜条目"""
        try:
            from multi_source_spiders.items import NewsItem
            
            data_item = NewsItem()
            
            # 获取标题
            target = item.get('target', {})
            data_item['title'] = target.get('title', item.get('title', ''))
            
            # 内容
            hot_value = item.get('detail_text', '')
            content_parts = [
                f'来源: 知乎热榜',
                f'热度: {hot_value}',
            ]
            
            # 获取摘要
            excerpt = target.get('excerpt', '')
            if excerpt:
                content_parts.append(f'摘要: {excerpt[:200]}')
            
            data_item['content'] = ' | '.join(content_parts)
            data_item['source_url'] = f"https://www.zhihu.com/question/{target.get('id', '')}"
            data_item['published_at'] = datetime.now().isoformat()
            
            data_item.save_hash()
            
            return data_item
            
        except Exception as e:
            self.logger.error(f"解析知乎条目失败: {e}")
            return None

    def _parse_zhihu_page_item(self, item):
        """解析知乎页面条目"""
        try:
            from multi_source_spiders.items import NewsItem
            
            data_item = NewsItem()
            
            # 获取标题
            title = item.css('div.HotItem-title a::text').get()
            if not title:
                return None
            data_item['title'] = title.strip()
            
            # 热度
            hot_value = item.css('div.HotItem-metrics::text').get()
            content_parts = [
                f'来源: 知乎热榜',
                f'热度: {hot_value.strip() if hot_value else "N/A"}',
            ]
            
            data_item['content'] = ' | '.join(content_parts)
            data_item['source_url'] = item.css('div.HotItem-title a::attr(href)').get()
            data_item['published_at'] = datetime.now().isoformat()
            
            data_item.save_hash()
            
            return data_item
            
        except Exception as e:
            self.logger.error(f"解析知乎页面条目失败: {e}")
            return None