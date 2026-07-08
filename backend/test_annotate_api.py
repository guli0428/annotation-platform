import requests

auth_response = requests.post('http://localhost:5000/api/auth/login', json={
    'username': 'annotator',
    'password': '123456'
})

print(f'登录状态码: {auth_response.status_code}')
if auth_response.status_code == 200:
    token = auth_response.json().get('access_token')
    headers = {'Authorization': f'Bearer {token}'}
    
    # 测试获取批量数据
    print('\n=== 测试获取批量数据 ===')
    response = requests.get('http://localhost:5000/api/tasks/batch-data', 
                           params={'task_id': 45, 'batch_size': 5},
                           headers=headers)
    print(f'状态码: {response.status_code}')
    if response.status_code == 200:
        data = response.json()
        print(f'items数量: {len(data.get("items", []))}')
        print(f'total: {data.get("total")}')
        if data.get('items'):
            first_data = data['items'][0]
            print(f'第一条数据ID: {first_data["id"]}, 标题: {first_data["title"][:30]}')
    
    # 使用正确的data_id测试保存标注
    print('\n=== 测试保存标注 ===')
    response = requests.post('http://localhost:5000/api/annotations/submit',
                            json={
                                'task_id': 45,
                                'data_id': 11001,
                                'label': {'category': 'tech', 'quality': 4, 'notes': '测试标注', 'is_valid': True}
                            },
                            headers=headers)
    print(f'状态码: {response.status_code}')
    print(f'响应: {response.text}')