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

try:
    # 连接数据库
    conn = pymysql.connect(**db_config)
    cursor = conn.cursor()
    
    print('=== 检查当前状态 ===')
    
    # 检查数据
    cursor.execute("SELECT status, COUNT(*) FROM raw_data GROUP BY status")
    for row in cursor.fetchall():
        print(f'数据状态 {row[0]}: {row[1]} 条')
    
    # 检查任务
    cursor.execute("""
        SELECT status, 
               SUM(CASE WHEN annotator_id IS NULL THEN 1 ELSE 0 END) as available,
               SUM(CASE WHEN annotator_id IS NOT NULL THEN 1 ELSE 0 END) as assigned,
               COUNT(*) as total
        FROM annotation_tasks GROUP BY status
    """)
    for row in cursor.fetchall():
        print(f'任务状态 {row[0]}: 可领取={row[1]}, 已分配={row[2]}, 总计={row[3]}')
    
    # 获取pending数据ID
    cursor.execute("SELECT id FROM raw_data WHERE status = 'pending' LIMIT 500")
    pending_ids = [row[0] for row in cursor.fetchall()]
    print(f'\n找到 {len(pending_ids)} 条pending数据')
    
    # 如果pending数据不足，创建一些
    if len(pending_ids) < 100:
        print('pending数据不足，创建新数据...')
        for i in range(100):
            title = f'新待分配数据{i+1}'
            content = f'这是第{i+1}条待分配数据的内容'
            source_url = f'https://example.com/new{i+1}'
            hash_value = f'new_hash_{i+1}'
            
            cursor.execute("""
                INSERT INTO raw_data (title, content, source_url, published_at, hash, status, created_at)
                VALUES (%s, %s, %s, %s, %s, 'pending', NOW())
            """, (title, content, source_url, '2026-06-26 00:00:00', hash_value))
        
        conn.commit()
        
        # 重新获取pending数据
        cursor.execute("SELECT id FROM raw_data WHERE status = 'pending' LIMIT 500")
        pending_ids = [row[0] for row in cursor.fetchall()]
        print(f'创建后找到 {len(pending_ids)} 条pending数据')
    
    # 创建可领取任务
    print('\n=== 创建可领取任务 ===')
    task_count = 10
    batch_size = len(pending_ids) // task_count if pending_ids else 0
    
    for i in range(task_count):
        start_idx = i * batch_size
        end_idx = start_idx + batch_size if i < task_count - 1 else len(pending_ids)
        task_data_ids = pending_ids[start_idx:end_idx]
        
        if len(task_data_ids) == 0:
            continue
        
        task_name = f'待领取任务-{i+1}'
        data_ids_str = str(task_data_ids)
        
        cursor.execute("""
            INSERT INTO annotation_tasks (task_name, data_ids, annotator_id, status, created_at)
            VALUES (%s, %s, NULL, 'pending', NOW())
        """, (task_name, data_ids_str))
        
        print(f'创建任务 {i+1}: {len(task_data_ids)} 条数据')
    
    conn.commit()
    
    # 验证结果
    print('\n=== 验证结果 ===')
    cursor.execute("""
        SELECT id, task_name, data_ids 
        FROM annotation_tasks 
        WHERE status = 'pending' AND annotator_id IS NULL
        LIMIT 10
    """)
    
    for row in cursor.fetchall():
        task_id, task_name, data_ids_str = row
        try:
            data_count = len(eval(data_ids_str)) if data_ids_str else 0
        except:
            data_count = 0
        print(f'任务 {task_id}: {task_name}, 数据量={data_count}')
    
    cursor.execute("""
        SELECT COUNT(*) FROM annotation_tasks 
        WHERE status = 'pending' AND annotator_id IS NULL
    """)
    available_count = cursor.fetchone()[0]
    print(f'\n可领取任务总数: {available_count}')
    
    cursor.close()
    conn.close()
    print('\n操作完成!')
    
except Exception as e:
    print(f'错误: {e}')
    import traceback
    traceback.print_exc()