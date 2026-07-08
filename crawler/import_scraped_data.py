import os
import sys
import requests
import glob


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
        with open(file_path, 'rb') as f:
            files = {'file': f}
            headers = {'Authorization': f'Bearer {token}'}
            response = requests.post(api_url, files=files, headers=headers)
            
        if response.status_code == 200:
            data = response.json()
            print(f'[SUCCESS] Data imported successfully. Inserted: {data.get("inserted_count", 0)}, Skipped: {data.get("skipped_count", 0)}')
            return True
        else:
            print(f'[ERROR] Import failed: {response.text}')
            return False
            
    except Exception as e:
        print(f'[ERROR] Import error: {e}')
        return False


def main():
    print('=' * 60)
    print('  Import Scraped Data to Database')
    print('=' * 60)
    
    output_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'output')
    csv_files = glob.glob(os.path.join(output_dir, 'douban_books_*.csv'))
    
    if not csv_files:
        print('[ERROR] No scraped CSV files found')
        sys.exit(1)
    
    latest_file = max(csv_files, key=os.path.getmtime)
    print(f'\n[INFO] Found scraped file: {os.path.basename(latest_file)}')
    print(f'[INFO] File size: {os.path.getsize(latest_file)} bytes')
    
    with open(latest_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()
        print(f'[INFO] Total lines: {len(lines)}')
        print(f'[INFO] Records to import: {len(lines) - 1}')
    
    if import_to_database(latest_file):
        print('\n' + '=' * 60)
        print('  Data imported successfully!')
        print('=' * 60)
    else:
        print('\n[ERROR] Failed to import data')
        sys.exit(1)


if __name__ == '__main__':
    main()
