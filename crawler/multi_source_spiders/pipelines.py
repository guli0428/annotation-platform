import pymysql
import hashlib
from itemadapter import ItemAdapter
from datetime import datetime


class NewsSpiderPipeline:
    """MySQL Pipeline for storing scraped news data - 批量插入优化"""

    def __init__(self, db_config):
        self.db_config = db_config
        self.connection = None
        self.buffer = []
        self.buffer_size = 100  # 每100条批量插入一次

    @classmethod
    def from_crawler(cls, crawler):
        """从settings获取数据库配置"""
        return cls(
            db_config={
                'host': crawler.settings.get('MYSQL_HOST', 'localhost'),
                'port': crawler.settings.get('MYSQL_PORT', 3306),
                'user': crawler.settings.get('MYSQL_USER', 'root'),
                'password': crawler.settings.get('MYSQL_PASSWORD', '12345678'),
                'database': crawler.settings.get('MYSQL_DATABASE', 'annotation_system'),
                'charset': crawler.settings.get('MYSQL_CHARSET', 'utf8mb4')
            }
        )

    def open_spider(self, spider):
        """打开爬虫时连接数据库"""
        try:
            self.connection = pymysql.connect(**self.db_config)
            spider.logger.info(f"{spider.name} 数据库连接建立")
        except Exception as e:
            spider.logger.error(f"{spider.name} 数据库连接失败: {e}")

    def close_spider(self, spider):
        """关闭爬虫时插入剩余数据并断开数据库连接"""
        if self.buffer:
            self._flush_buffer(spider)
        if self.connection:
            self.connection.close()
            spider.logger.info(f"{spider.name} 数据库连接关闭，总共保存 {len(self.buffer)} 条数据")

    def process_item(self, item, spider):
        """处理每个Item - 加入缓冲区"""
        adapter = ItemAdapter(item)
        
        title = adapter.get('title', '')
        source_url = adapter.get('source_url', '')
        item_hash = adapter.get('hash', '')
        
        # 如果没有hash则生成
        if not item_hash:
            content_str = f"{title}{adapter.get('content', '')}{source_url}"
            item_hash = hashlib.sha256(content_str.encode('utf-8')).hexdigest()
        
        self.buffer.append({
            'title': title,
            'content': adapter.get('content', ''),
            'source_url': source_url,
            'published_at': adapter.get('published_at'),
            'hash': item_hash
        })
        
        # 缓冲区满了就批量插入
        if len(self.buffer) >= self.buffer_size:
            self._flush_buffer(spider)
        
        return item

    def _flush_buffer(self, spider):
        """批量插入缓冲区数据"""
        if not self.buffer:
            return
            
        try:
            with self.connection.cursor() as cursor:
                sql = """
                INSERT IGNORE INTO raw_data (title, content, source_url, published_at, hash, created_at)
                VALUES (%s, %s, %s, %s, %s, NOW())
                """
                values = [
                    (item['title'], item['content'], item['source_url'], 
                     item['published_at'], item['hash'])
                    for item in self.buffer
                ]
                affected_rows = cursor.executemany(sql, values)
                self.connection.commit()
                
                if affected_rows > 0:
                    spider.logger.info(f"{spider.name} 批量保存 {affected_rows} 条数据")
                
                self.buffer = []
                
        except Exception as e:
            spider.logger.error(f"{spider.name} 批量保存失败: {e}")
            self.connection.rollback()

    def _calculate_hash(self, title, source_url):
        """计算MD5哈希：md5(title + source_url)"""
        content = f"{title}{source_url}"
        return hashlib.md5(content.encode('utf-8')).hexdigest()