import requests
import json

url = 'http://localhost:5000/api/auth/register'
headers = {'Content-Type': 'application/json'}
data = {
    'username': 'annotator',
    'password': '123456',
    'role': 'annotator'
}

try:
    response = requests.post(url, headers=headers, json=data)
    print(f'状态码: {response.status_code}')
    print(f'响应: {response.text}')
except Exception as e:
    print(f'请求失败: {e}')