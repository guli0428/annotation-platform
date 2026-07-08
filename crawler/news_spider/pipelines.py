import csv
import hashlib
import os
from itemadapter import ItemAdapter
from datetime import datetime


class NewsSpiderPipeline:
    """CSV Pipeline for storing scraped news data"""

    def __init__(self):
        self.file = None
        self.writer = None
        self.total_items = 0

    def open_spider(self, spider):
        output_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../output')
        os.makedirs(output_dir, exist_ok=True)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        file_path = os.path.join(output_dir, f'douban_books_{timestamp}.csv')
        self.file = open(file_path, 'w', encoding='utf-8', newline='')
        self.writer = csv.DictWriter(self.file, fieldnames=['title', 'content', 'source_url', 'published_at', 'hash'])
        self.writer.writeheader()
        spider.logger.info(f"CSV file opened: {file_path}")

    def close_spider(self, spider):
        if self.file:
            self.file.close()
            spider.logger.info(f"CSV file closed. Total items saved: {self.total_items}")

    def process_item(self, item, spider):
        adapter = ItemAdapter(item)
        
        title = adapter.get('title', '')
        content = adapter.get('content', '')
        source_url = adapter.get('source_url', '')
        published_at = adapter.get('published_at', '')
        
        item_hash = hashlib.md5(f"{title}{content}".encode('utf-8')).hexdigest()
        
        self.writer.writerow({
            'title': title,
            'content': content,
            'source_url': source_url,
            'published_at': published_at,
            'hash': item_hash
        })
        
        self.total_items += 1
        
        if self.total_items % 1000 == 0:
            spider.logger.info(f"Saved {self.total_items} items")
        
        return item
