import requests

# 先登录获取token
auth_response = requests.post('http://localhost:5000/api/auth/login', json={
    'username': 'annotator',
    'password': '123456'
})

print(f'登录状态码: {auth_response.status_code}')
if auth_response.status_code == 200:
    token = auth_response.json().get('access_token')
    print(f'获取到token: {token[:20]}...')
    
    # 测试可领取任务接口
    headers = {'Authorization': f'Bearer {token}'}
    response = requests.get('http://localhost:5000/api/tasks/available', headers=headers)
    
    print(f'\n可领取任务接口状态码: {response.status_code}')
    if response.status_code == 200:
        data = response.json()
        print(f'总任务数: {data.get("total")}')
        print(f'当前页任务数: {len(data.get("items", []))}')
        if data.get('items'):
            print(f'第一个任务: {data["items"][0]["task_name"]}')
    else:
        print(f'错误: {response.text}')
else:
    print(f'登录失败: {auth_response.text}')