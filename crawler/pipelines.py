import hashlib
import os


class CsvExportPipeline:
    def process_item(self, item, spider):
        content = item.get('content', '')
        title = item.get('title', '')
        combined = f"{title}{content}"
        item['hash'] = hashlib.md5(combined.encode('utf-8')).hexdigest()
        return item
