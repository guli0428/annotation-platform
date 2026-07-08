BOT_NAME = "news_spider"

SPIDER_MODULES = ["news_spider.spiders"]
NEWSPIDER_MODULE = "news_spider.spiders"

ROBOTSTXT_OBEY = False

USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"

CONCURRENT_REQUESTS = 1

DOWNLOAD_DELAY = 3

COOKIES_ENABLED = True

TELNETCONSOLE_ENABLED = False

DEFAULT_REQUEST_HEADERS = {
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    "Accept-Encoding": "gzip, deflate, br",
    "Connection": "keep-alive",
    "Cache-Control": "max-age=0",
    "Sec-Ch-Ua": "\"Not_A Brand\";v=\"8\", \"Chromium\";v=\"120\", \"Google Chrome\";v=\"120\"",
    "Sec-Ch-Ua-Mobile": "?0",
    "Sec-Ch-Ua-Platform": "\"Windows\"",
    "Sec-Fetch-Dest": "document",
    "Sec-Fetch-Mode": "navigate",
    "Sec-Fetch-Site": "none",
    "Sec-Fetch-User": "?1",
    "Upgrade-Insecure-Requests": "1",
    "Referer": "https://book.douban.com/",
}

SPIDER_MIDDLEWARES = {}

DOWNLOADER_MIDDLEWARES = {}

ITEM_PIPELINES = {
    "news_spider.pipelines.NewsSpiderPipeline": 300,
}

AUTOTHROTTLE_ENABLED = True
AUTOTHROTTLE_START_DELAY = 5
AUTOTHROTTLE_MAX_DELAY = 20
AUTOTHROTTLE_TARGET_CONCURRENCY = 0.5

HTTPCACHE_ENABLED = False

LOG_LEVEL = "INFO"

FEED_EXPORT_ENCODING = "utf-8"

RETRY_TIMES = 5
RETRY_HTTP_CODES = [500, 502, 503, 504, 408, 429]

CONCURRENT_REQUESTS_PER_DOMAIN = 1

FEED_STORAGE_ENCODING = 'utf-8'

DOWNLOAD_TIMEOUT = 60
