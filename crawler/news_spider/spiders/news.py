import scrapy
from datetime import datetime
from news_spider.items import NewsItem
from urllib.parse import quote, unquote
import hashlib


TAGS = [
    '小说', '文学', '历史', '心理学', '哲学', '经济', '管理', 
    '编程', '科技', '科学', '传记', '悬疑', '推理', '科幻',
    '爱情', '青春', '励志', '职场', '教育', '政治', '社会',
    '文化', '艺术', '设计', '摄影', '旅行', '美食', '健康',
    '外国文学', '中国文学', '经典', '名著', '畅销', '热门',
    '网络小说', '玄幻', '武侠', '奇幻', '惊悚', '恐怖', '言情',
    '军事', '纪实', '散文', '诗歌', '戏剧', '童话', '寓言',
    '科普', '传记', '自传', '回忆录', '商业', '投资', '理财',
    '互联网', '人工智能', '机器学习', '数据科学', '深度学习', '算法',
]

PAGES_PER_TAG = 20


START_URLS = []
for tag in TAGS:
    encoded_tag = quote(tag, safe='')
    for page in range(0, PAGES_PER_TAG * 20, 20):
        START_URLS.append(f'https://book.douban.com/tag/{encoded_tag}?start={page}&type=T')


class NewsSpider(scrapy.Spider):
    name = "news"
    allowed_domains = ["book.douban.com"]
    start_urls = START_URLS

    def __init__(self, *args, **kwargs):
        super(NewsSpider, self).__init__(*args, **kwargs)
        self.total_items = 0
        self.max_items = int(kwargs.get('max_items', 50000))
        self.scraped_hashes = set()

    def parse(self, response):
        url = response.url
        tag = 'unknown'
        if '/tag/' in url:
            try:
                tag_part = url.split('/tag/')[1].split('?')[0]
                tag = unquote(tag_part)
            except:
                pass
        
        items = response.css('li.subject-item')
        
        for item in items:
            if self.total_items >= self.max_items:
                self.logger.info(f'达到最大条数限制: {self.max_items}')
                return
            
            news_item = self._parse_item(item, response, tag)
            if news_item:
                item_hash = news_item['hash']
                if item_hash not in self.scraped_hashes:
                    self.scraped_hashes.add(item_hash)
                    self.total_items += 1
                    yield news_item

    def _parse_item(self, selector, response, tag):
        try:
            item = NewsItem()

            title = selector.css('div.info h2 a::attr(title)').get()
            if not title:
                title = selector.css('div.info h2 a::text').get()
            if not title:
                return None
            item['title'] = title.strip()

            source_url = selector.css('div.info h2 a::attr(href)').get()
            item['source_url'] = source_url if source_url else response.url

            pub_info = selector.css('div.pub::text').get()
            rating = selector.css('span.rating_nums::text').get()
            
            content_parts = [f'标签: {tag}']
            if pub_info:
                content_parts.append(pub_info.strip())
            if rating:
                content_parts.append(f'评分: {rating.strip()}')
            
            summary = selector.css('p::text').get()
            if summary:
                content_parts.append(summary.strip()[:200])
            
            item['content'] = ' | '.join(content_parts)
            item['published_at'] = datetime.now().isoformat()

            item_hash = hashlib.md5(f"{item['title']}{item['content']}".encode('utf-8')).hexdigest()
            item['hash'] = item_hash

            return item

        except Exception as e:
            self.logger.error(f"Error parsing item: {e}")
            return None
