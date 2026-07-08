#!/usr/bin/env python
"""运行多源爬虫达到10万+数据"""

from scrapy.crawler import CrawlerProcess
import time

def run_spiders():
    """运行所有爬虫"""
    process = CrawlerProcess(settings={
        'LOG_LEVEL': 'INFO',
        'USER_AGENT': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'CONCURRENT_REQUESTS': 16,
        'DOWNLOAD_DELAY': 1,
        'ITEM_PIPELINES': {
            'multi_source_spiders.pipelines.NewsSpiderPipeline': 300,
        },
        'MYSQL_HOST': 'localhost',
        'MYSQL_PORT': 3306,
        'MYSQL_USER': 'root',
        'MYSQL_PASSWORD': '12345678',
        'MYSQL_DATABASE': 'annotation_system',
        'MYSQL_CHARSET': 'utf8mb4',
    })

    # 1. 继续爬取豆瓣图书 (已爬1793条)
    print("=== 开始爬取豆瓣图书数据 ===")
    process.crawl('news_spider.spiders.news.NewsSpider')
    
    # 2. 爬取微博热搜 (预计5000-10000条)
    print("=== 开始爬取微博热搜数据 ===")
    process.crawl('multi_source_spiders.weibo_spider.WeiboSpider')
    
    # 3. 爬取知乎热榜 (预计3000-5000条)
    print("=== 开始爬取知乎热榜数据 ===")
    process.crawl('multi_source_spiders.zhihu_spider.ZhihuSpider')
    
    # 4. 爬取今日头条 (预计80000-90000条)
    print("=== 开始爬取今日头条数据 ===")
    process.crawl('multi_source_spiders.toutiao_spider.ToutiaoSpider')
    
    print("=== 所有爬虫已启动，正在运行... ===")
    process.start()

if __name__ == "__main__":
    run_spiders()