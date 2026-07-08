import os
import sys
import time
import json
import requests
import csv
import hashlib
import random
from datetime import datetime
from bs4 import BeautifulSoup


USER_AGENTS = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Edge/120.0.0.0',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15',
]

MOVIE_IDS = [
    '1292052', '1291546', '1295644', '26683290', '27010768',
    '27590735', '27605698', '30163509', '30253814', '30393559',
    '33456735', '34178735', '35414158', '35561387', '35668728',
]


def get_session():
    session = requests.Session()
    session.headers.update({
        'User-Agent': random.choice(USER_AGENTS),
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        'Referer': 'https://movie.douban.com/',
    })
    return session


def crawl_movie_comments(session, movie_id, max_pages=10):
    comments = []
    base_url = f'https://movie.douban.com/subject/{movie_id}/comments'
    
    for page in range(max_pages):
        start = page * 20
        url = f'{base_url}?start={start}&limit=20&status=P&sort=new_score'
        
        try:
            response = session.get(url)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            comment_items = soup.select('div.comment-item')
            
            if not comment_items:
                break
            
            for item in comment_items:
                content = item.select_one('span.short')
                if not content:
                    content = item.select_one('span.full')
                
                if not content:
                    continue
                
                content_text = content.get_text(strip=True)
                if len(content_text) < 10:
                    continue
                
                title = item.select_one('span.comment-info a')
                title_text = title.get_text(strip=True) if title else '电影评论'
                
                date_str = item.select_one('span.comment-time')
                published_at = date_str.get_text(strip=True) if date_str else ''
                
                comments.append({
                    'title': title_text[:200],
                    'content': content_text[:2000],
                    'source_url': f'https://movie.douban.com/subject/{movie_id}/',
                    'published_at': published_at,
                })
            
            print(f'  Movie {movie_id}: Page {page+1}/{max_pages} - {len(comment_items)} comments')
            time.sleep(random.uniform(2, 4))
            
        except Exception as e:
            print(f'  Error crawling movie {movie_id} page {page}: {e}')
            break
    
    return comments


def save_to_csv(comments, filename):
    output_dir = os.path.dirname(filename)
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    fieldnames = ['title', 'content', 'source_url', 'published_at', 'hash']
    
    with open(filename, 'w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        
        for comment in comments:
            combined = f"{comment['title']}{comment['content']}"
            comment['hash'] = hashlib.md5(combined.encode('utf-8')).hexdigest()
            writer.writerow(comment)
    
    print(f'\n[INFO] Saved {len(comments)} comments to {filename}')


def import_to_database(file_path):
    api_url = 'http://localhost:5000/api/data/import'
    login_url = 'http://localhost:5000/api/auth/login'
    
    try:
        print('\n[INFO] Logging in to backend...')
        login_response = requests.post(
            login_url,
            json={'username': 'admin', 'password': '123456'}
        )
        login_response.raise_for_status()
        token = login_response.json()['access_token']
        
        print('[INFO] Importing data to database...')
        with open(file_path, 'r', encoding='utf-8') as f:
            files = {'file': f}
            headers = {'Authorization': f'Bearer {token}'}
            response = requests.post(api_url, files=files, headers=headers)
            
        if response.status_code == 200:
            data = response.json()
            print(f'[SUCCESS] Data imported successfully. Total: {data.get("total", 0)}, Skipped: {data.get("skipped", 0)}')
            return True
        else:
            print(f'[ERROR] Import failed: {response.text}')
            return False
            
    except Exception as e:
        print(f'[ERROR] Import error: {e}')
        return False


def main():
    print('=' * 60)
    print('  Douban Crawler & Data Import Tool')
    print('=' * 60)
    
    session = get_session()
    all_comments = []
    
    print('\n[INFO] Starting to crawl Douban movie comments...')
    
    for i, movie_id in enumerate(MOVIE_IDS, 1):
        print(f'\n[INFO] Crawling movie {i}/{len(MOVIE_IDS)}: {movie_id}')
        comments = crawl_movie_comments(session, movie_id, max_pages=5)
        all_comments.extend(comments)
        print(f'  Found {len(comments)} comments')
    
    print(f'\n[INFO] Total comments crawled: {len(all_comments)}')
    
    output_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'output', 'douban_reviews.csv')
    save_to_csv(all_comments, output_file)
    
    print('\n[INFO] Importing data to database...')
    if import_to_database(output_file):
        print('\n' + '=' * 60)
        print('  All tasks completed successfully!')
        print('=' * 60)
    else:
        print('\n[ERROR] Failed to import data')
        sys.exit(1)


if __name__ == '__main__':
    main()
