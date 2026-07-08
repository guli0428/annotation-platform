import scrapy
from scrapy.crawler import CrawlerProcess
import random


class DoubanSpider(scrapy.Spider):
    name = 'douban'
    allowed_domains = ['douban.com']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        print('Spider initialized')

    def start_requests(self):
        print('start_requests called')
        movie_id = '1292052'
        url = f'https://movie.douban.com/subject/{movie_id}/comments?start=0&limit=20&status=P&sort=new_score'
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Referer': f'https://movie.douban.com/subject/{movie_id}/',
        }
        print(f'Yielding request to: {url}')
        yield scrapy.Request(url, callback=self.parse_page, headers=headers)

    def parse_page(self, response):
        print(f'Parsing page: {response.url}')
        print(f'Response status: {response.status}')
        print(f'Response length: {len(response.text)}')
        
        comments = response.css('div.comment-item')
        print(f'Found {len(comments)} comments')
        
        for comment in comments:
            content = comment.css('span.short::text').get()
            if not content:
                content = comment.css('span.full::text').get()

            if not content or len(content.strip()) < 10:
                continue

            title = comment.css('span.comment-info a::text').get()
            if not title:
                title = '电影评论'

            date_str = comment.css('span.comment-time::text').get()
            published_at = date_str.strip() if date_str else ''

            print(f'Title: {title[:30]}')
            print(f'Content: {content[:50]}')


if __name__ == '__main__':
    print('Starting crawler process...')
    process = CrawlerProcess({
        'USER_AGENT': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'DOWNLOAD_DELAY': 2,
        'CONCURRENT_REQUESTS': 1,
        'LOG_ENABLED': True,
        'LOG_LEVEL': 'DEBUG',
    })

    print('Crawling DoubanSpider...')
    process.crawl(DoubanSpider)
    
    print('Starting process...')
    process.start()
    
    print('Process finished')
