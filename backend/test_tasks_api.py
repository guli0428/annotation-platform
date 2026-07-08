import requests

auth_response = requests.post('http://localhost:5000/api/auth/login', json={
    'username': 'annotator',
    'password': '123456'
})

print(f'登录状态码: {auth_response.status_code}')
if auth_response.status_code == 200:
    token = auth_response.json().get('access_token')
    headers = {'Authorization': f'Bearer {token}'}
    
    # 测试获取任务列表
    print('\n=== 获取任务列表 ===')
    response = requests.get('http://localhost:5000/api/tasks', params={'page': 1, 'per_page': 1000}, headers=headers)
    print(f'状态码: {response.status_code}')
    if response.status_code == 200:
        data = response.json()
        items = data.get('items', [])
        print(f'items数量: {len(items)}')
        
        # 统计状态
        status_counts = {}
        for item in items:
            status = item.get('status', 'unknown')
            status_counts[status] = status_counts.get(status, 0) + 1
        
        print('\n任务状态分布:')
        for status, count in status_counts.items():
            print(f'  {status}: {count}条')
            
        # 打印前5个任务详情
        print('\n前5个任务:')
        for item in items[:5]:
            print(f"  ID:{item['id']}, name:{item['task_name']}, status:{item['status']}, annotator_id:{item.get('annotator_id')}")