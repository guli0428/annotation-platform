import scrapy
import json
import random
from items import ReviewItem


class DoubanSpider(scrapy.Spider):
    name = 'douban'
    allowed_domains = ['douban.com']

    MOVIE_IDS = [
        '1292052', '1291546', '1295644', '26683290', '27010768',
        '27590735', '27605698', '30163509', '30253814', '30393559',
        '33456735', '34178735', '35414158', '35561387', '35668728',
    ]

    USER_AGENTS = [
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Edge/120.0.0.0',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15',
    ]

    def start_requests(self):
        for movie_id in self.MOVIE_IDS:
            url = f'https://movie.douban.com/subject/{movie_id}/comments?start=0&limit=20&status=P&sort=new_score'
            headers = {
                'User-Agent': random.choice(self.USER_AGENTS),
                'Referer': f'https://movie.douban.com/subject/{movie_id}/',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            }
            yield scrapy.Request(url, callback=self.parse_page, headers=headers, meta={'movie_id': movie_id, 'start': 0})

    def parse_page(self, response):
        movie_id = response.meta.get('movie_id')
        start = response.meta.get('start', 0)

        comments = response.css('div.comment-item')
        if not comments:
            self.logger.warning(f'No comments found on page for movie {movie_id}')
            return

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

            item = ReviewItem()
            item['title'] = title.strip()[:200]
            item['content'] = content.strip()[:2000]
            item['source_url'] = f'https://movie.douban.com/subject/{movie_id}/'
            item['published_at'] = published_at

            yield item

        next_start = start + 20
        if next_start < 200:
            next_url = f'https://movie.douban.com/subject/{movie_id}/comments?start={next_start}&limit=20&status=P&sort=new_score'
            headers = {
                'User-Agent': random.choice(self.USER_AGENTS),
                'Referer': response.url,
            }
            yield scrapy.Request(next_url, callback=self.parse_page, headers=headers, meta={'movie_id': movie_id, 'start': next_start})
