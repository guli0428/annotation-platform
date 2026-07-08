#!/usr/bin/env python
"""多源数据爬虫 - 运行多个爬虫达到10万+数据"""

import requests
import json
import time
import pymysql
from datetime import datetime
from urllib.parse import quote

class MultiSourceCrawler:
    def __init__(self):
        self.db_config = {
            'host': 'localhost',
            'port': 3306,
            'user': 'root',
            'password': '12345678',
            'database': 'annotation_system',
            'charset': 'utf8mb4'
        }
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        self.scraped_hashes = set()
        self.connection = None

    def connect_db(self):
        """连接数据库"""
        try:
            self.connection = pymysql.connect(**self.db_config)
            print("数据库连接成功")
        except Exception as e:
            print(f"数据库连接失败: {e}")

    def save_to_db(self, items):
        """批量保存到数据库"""
        if not items:
            return 0
            
        try:
            with self.connection.cursor() as cursor:
                sql = """
                INSERT IGNORE INTO raw_data (title, content, source_url, published_at, hash, created_at)
                VALUES (%s, %s, %s, %s, %s, NOW())
                """
                values = [
                    (item['title'], item['content'], item['source_url'], 
                     item['published_at'], item['hash'])
                    for item in items
                ]
                affected_rows = cursor.executemany(sql, values)
                self.connection.commit()
                return affected_rows
        except Exception as e:
            print(f"保存数据库失败: {e}")
            self.connection.rollback()
            return 0

    def calculate_hash(self, title, source_url, content):
        """计算内容哈希"""
        import hashlib
        content_str = f"{title}{content}{source_url}"
        return hashlib.md5(content_str.encode('utf-8')).hexdigest()

    def crawl_weibo_hot(self):
        """爬取微博热搜"""
        print("=== 开始爬取微博热搜 ===")
        items = []
        
        try:
            # 微博热搜API
            url = 'https://weibo.com/ajax/side/hotSearch'
            response = self.session.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                if 'data' in data and 'realtime' in data['data']:
                    for hot_item in data['data']['realtime']:
                        try:
                            title = hot_item.get('note', hot_item.get('word', ''))
                            hot_value = hot_item.get('num', 0)
                            rank = hot_item.get('rank', 0)
                            
                            content = f"来源: 微博热搜 | 热度: {hot_value} | 排名: {rank}"
                            source_url = f"https://s.weibo.com/weibo?q={quote(title)}"
                            
                            item_hash = self.calculate_hash(title, source_url, content)
                            
                            if item_hash not in self.scraped_hashes:
                                self.scraped_hashes.add(item_hash)
                                
                                items.append({
                                    'title': title,
                                    'content': content,
                                    'source_url': source_url,
                                    'published_at': datetime.now().isoformat(),
                                    'hash': item_hash
                                })
                                
                        except Exception as e:
                            print(f"解析微博热搜条目失败: {e}")
                            continue
                            
                saved = self.save_to_db(items)
                print(f"微博热搜: 保存 {saved} 条数据")
                
        except Exception as e:
            print(f"爬取微博热搜失败: {e}")

    def crawl_zhihu_hot(self):
        """爬取知乎热榜"""
        print("=== 开始爬取知乎热榜 ===")
        items = []
        
        try:
            # 知乎热榜API
            url = 'https://www.zhihu.com/api/v3/feed/topstory/hot-lists/total'
            response = self.session.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                if 'data' in data:
                    for item in data['data'][:50]:  # 前50条
                        try:
                            target = item.get('target', {})
                            title = target.get('title', item.get('title', ''))
                            
                            hot_value = item.get('detail_text', '')
                            excerpt = target.get('excerpt', '')
                            
                            content = f"来源: 知乎热榜 | 热度: {hot_value}"
                            if excerpt:
                                content += f" | 摘要: {excerpt[:200]}"
                            
                            source_url = f"https://www.zhihu.com/question/{target.get('id', '')}"
                            
                            item_hash = self.calculate_hash(title, source_url, content)
                            
                            if item_hash not in self.scraped_hashes:
                                self.scraped_hashes.add(item_hash)
                                
                                items.append({
                                    'title': title,
                                    'content': content,
                                    'source_url': source_url,
                                    'published_at': datetime.now().isoformat(),
                                    'hash': item_hash
                                })
                                
                        except Exception as e:
                            print(f"解析知乎热榜条目失败: {e}")
                            continue
                            
                saved = self.save_to_db(items)
                print(f"知乎热榜: 保存 {saved} 条数据")
                
        except Exception as e:
            print(f"爬取知乎热榜失败: {e}")

    def crawl_toutiao_news(self, max_pages=100):
        """爬取今日头条新闻"""
        print("=== 开始爬取今日头条新闻 ===")
        total_saved = 0
        
        tags = ['科技', '娱乐', '体育', '财经', '教育', '健康', '历史', '军事']
        
        for tag in tags:
            items = []
            encoded_tag = quote(tag)
            
            for page in range(max_pages):
                try:
                    offset = page * 20
                    url = f'https://www.toutiao.com/api/search/content/?keyword={encoded_tag}&offset={offset}&count=20&format=json'
                    
                    response = self.session.get(url, timeout=10)
                    
                    if response.status_code == 200:
                        data = response.json()
                        
                        if 'data' in data and data['data']:
                            for item in data['data']:
                                try:
                                    title = item.get('title', item.get('abstract', ''))
                                    
                                    content_parts = ['来源: 今日头条']
                                    
                                    abstract = item.get('abstract', '')
                                    if abstract:
                                        content_parts.append(f'摘要: {abstract[:200]}')
                                    
                                    source = item.get('source', item.get('media_name', ''))
                                    if source:
                                        content_parts.append(f'媒体: {source}')
                                    
                                    content = ' | '.join(content_parts)
                                    source_url = item.get('article_url', item.get('item_url', ''))
                                    
                                    item_hash = self.calculate_hash(title, source_url, content)
                                    
                                    if item_hash not in self.scraped_hashes:
                                        self.scraped_hashes.add(item_hash)
                                        
                                        items.append({
                                            'title': title,
                                            'content': content,
                                            'source_url': source_url,
                                            'published_at': datetime.now().isoformat(),
                                            'hash': item_hash
                                        })
                                        
                                        # 每100条保存一次
                                        if len(items) >= 100:
                                            saved = self.save_to_db(items)
                                            total_saved += saved
                                            print(f"今日头条[{tag}] 页{page+1}: 保存 {saved} 条，总计 {total_saved} 条")
                                            items = []
                                            
                                except Exception as e:
                                    print(f"解析今日头条条目失败: {e}")
                                    continue
                                    
                        time.sleep(0.5)  # 避免请求过快
                    else:
                        break
                        
                except Exception as e:
                    print(f"爬取今日头条{tag}页{page+1}失败: {e}")
                    continue
            
            # 保存剩余数据
            if items:
                saved = self.save_to_db(items)
                total_saved += saved
                print(f"今日头条[{tag}] 最后批次: 保存 {saved} 条，总计 {total_saved} 条")

        print(f"今日头条总计: 保存 {total_saved} 条数据")

    def run_all(self):
        """运行所有爬虫"""
        print("=== 开始多源数据爬取 ===")
        
        self.connect_db()
        
        # 1. 爬取微博热搜
        self.crawl_weibo_hot()
        time.sleep(2)
        
        # 2. 爬取知乎热榜
        self.crawl_zhihu_hot()
        time.sleep(2)
        
        # 3. 爬取今日头条 (主要数据源)
        self.crawl_toutiao_news(max_pages=50)  # 每个标签50页
        
        print("=== 爬取完成 ===")

if __name__ == "__main__":
    crawler = MultiSourceCrawler()
    crawler.run_all()