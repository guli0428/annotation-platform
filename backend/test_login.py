import requests
import json

url = 'http://localhost:5000/api/auth/login'
headers = {'Content-Type': 'application/json'}
data = {
    'username': 'annotator',
    'password': '123456'
}

try:
    response = requests.post(url, headers=headers, json=data)
    print(f'状态码: {response.status_code}')
    print(f'响应内容: {response.text}')
    
    if response.status_code == 200:
        result = response.json()
        print(f'\nToken: {result.get("access_token")}')
        print(f'User: {result.get("user")}')
except Exception as e:
    print(f'请求失败: {e}')