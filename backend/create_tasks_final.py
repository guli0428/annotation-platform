import pymysql
import random
from datetime import datetime

# 数据库配置
db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '123456',
    'database': 'annotation_platform',
    'charset': 'utf8mb4'
}

# 连接数据库
conn = pymysql.connect(**db_config)
cursor = conn.cursor()

# 获取pending数据ID
cursor.execute("SELECT id FROM raw_data WHERE status = 'pending' LIMIT 500")
pending_ids = [row[0] for row in cursor.fetchall()]

# 如果pending数据不足，创建一些
if len(pending_ids) < 100:
    for i in range(100):
        cursor.execute("""
            INSERT INTO raw_data (title, content, source_url, published_at, hash, status, created_at)
            VALUES (%s, %s, %s, %s, %s, 'pending', NOW())
        """, (f'新数据{i+1}', f'内容{i+1}', f'https://example.com/{i+1}', 
              '2026-06-26 00:00:00', f'new_hash_{i+1}'))
    conn.commit()
    cursor.execute("SELECT id FROM raw_data WHERE status = 'pending' LIMIT 500")
    pending_ids = [row[0] for row in cursor.fetchall()]

# 创建10个可领取任务
task_count = 10
batch_size = len(pending_ids) // task_count if pending_ids else 0

for i in range(task_count):
    start_idx = i * batch_size
    end_idx = start_idx + batch_size if i < task_count - 1 else len(pending_ids)
    task_data_ids = pending_ids[start_idx:end_idx]
    
    if len(task_data_ids) == 0:
        continue
    
    cursor.execute("""
        INSERT INTO annotation_tasks (task_name, data_ids, annotator_id, status, created_at)
        VALUES (%s, %s, NULL, 'pending', NOW())
    """, (f'待领取任务-{i+1}', str(task_data_ids)))

conn.commit()

# 查询结果
cursor.execute("""
    SELECT COUNT(*) FROM annotation_tasks 
    WHERE status = 'pending' AND annotator_id IS NULL
""")
count = cursor.fetchone()[0]

cursor.close()
conn.close()

print(f'可领取任务总数: {count}')