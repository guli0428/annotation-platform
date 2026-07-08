import os
import requests

def test_import():
    api_url = 'http://localhost:5000/api/data/import'
    login_url = 'http://localhost:5000/api/auth/login'
    
    login_response = requests.post(login_url, json={'username': 'admin', 'password': '123456'})
    print(f'Login status: {login_response.status_code}')
    token = login_response.json()['access_token']
    
    test_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'output', 'douban_reviews.csv')
    
    print(f'File exists: {os.path.exists(test_file)}')
    print(f'File size: {os.path.getsize(test_file)} bytes')
    
    with open(test_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()
        print(f'Number of lines: {len(lines)}')
        print(f'First line (header): {lines[0][:100]}')
        print(f'Second line: {lines[1][:100]}')
    
    with open(test_file, 'rb') as f:
        files = {'file': f}
        headers = {'Authorization': f'Bearer {token}'}
        response = requests.post(api_url, files=files, headers=headers)
        print(f'\nImport response:')
        print(f'Status: {response.status_code}')
        print(f'Content: {response.text}')

if __name__ == '__main__':
    test_import()
