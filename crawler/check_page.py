import requests
from bs4 import BeautifulSoup

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
}
response = requests.get('https://book.douban.com/latest', headers=headers)
soup = BeautifulSoup(response.text, 'html.parser')

h2s = soup.find_all('h2')
print('所有 h2 标签:')
for h2 in h2s:
    print(f'  {h2.text.strip()}')
    print(f'  父元素: {h2.parent.name}')
    print(f'  父元素class: {h2.parent.get("class", [])}')
    print()

links = soup.find_all('a', href=True)
book_links = [a for a in links if 'book.douban.com/subject' in a['href']]
print(f'找到 {len(book_links)} 个图书链接')
if book_links[:3]:
    for link in book_links[:3]:
        print(f'  标题: {link.text.strip()}')
        print(f'  链接: {link["href"]}')
        print(f'  父元素class: {link.parent.get("class", [])}')
        print()

articles = soup.find_all('article')
print(f'\n找到 {len(articles)} 个 article 标签')
if articles:
    print('第一个 article 的结构:')
    print(articles[0].prettify()[:800])
