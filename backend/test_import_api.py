import requests
import json

auth_response = requests.post('http://localhost:5000/api/auth/login', json={
    'username': 'admin',
    'password': '123456'
})

print(f'登录状态码: {auth_response.status_code}')
if auth_response.status_code == 200:
    token = auth_response.json().get('access_token')
    headers = {'Authorization': f'Bearer {token}'}
    
    # 测试导入JSON文件
    print('\n=== 测试导入JSON文件 ===')
    json_data = [
        {'title': 'AI测试数据1', 'content': '这是第一条AI测试数据，关于人工智能的应用。', 'source_url': 'https://example.com'},
        {'title': '大数据测试数据2', 'content': '这是第二条大数据测试数据，关于数据分析技术。', 'source_url': 'https://example.com'},
        {'title': '科技测试数据3', 'content': '这是第三条科技测试数据，关于科技创新。', 'source_url': 'https://example.com'}
    ]
    
    response = requests.post('http://localhost:5000/api/data/import', 
                           files={'file': ('test.json', json.dumps(json_data), 'application/json')},
                           headers=headers)
    print(f'状态码: {response.status_code}')
    print(f'响应: {response.text}')