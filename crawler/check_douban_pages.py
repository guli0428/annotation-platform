import requests
from bs4 import BeautifulSoup

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
}

# 豆瓣图书分类页面
categories = [
    'https://book.douban.com/category/文学',
    'https://book.douban.com/category/流行',
    'https://book.douban.com/category/文化',
    'https://book.douban.com/category/生活',
    'https://book.douban.com/category/经管',
    'https://book.douban.com/category/科技',
]

for cat in categories:
    try:
        response = requests.get(cat, headers=headers, timeout=10)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 查找分页信息
        paginator = soup.find('div', class_='paginator')
        if paginator:
            pages = paginator.find_all('a')
            last_page = max([int(a.text) for a in pages if a.text.isdigit()])
            print(f'{cat}: {last_page} 页')
        else:
            print(f'{cat}: 无分页')
            
    except Exception as e:
        print(f'{cat}: 错误 - {e}')

# 检查热门标签页面
tags_url = 'https://book.douban.com/tag/'
try:
    response = requests.get(tags_url, headers=headers, timeout=10)
    soup = BeautifulSoup(response.text, 'html.parser')
    tags = soup.find_all('a', class_='tag')
    print(f'\n找到 {len(tags)} 个热门标签')
    for tag in tags[:10]:
        print(f'  {tag.text.strip()}')
except Exception as e:
    print(f'标签页面错误: {e}')