print("开始执行...")

import pymysql

print("连接数据库...")
conn = pymysql.connect(
    host='localhost',
    user='root',
    password='123456',
    database='annotation_platform',
    charset='utf8mb4'
)

print("创建cursor...")
cursor = conn.cursor()

print("查询pending数据...")
cursor.execute("SELECT COUNT(*) FROM raw_data WHERE status = 'pending'")
pending_count = cursor.fetchone()[0]
print(f"pending数据数量: {pending_count}")

print("查询可领取任务...")
cursor.execute("""
    SELECT COUNT(*) FROM annotation_tasks 
    WHERE status = 'pending' AND annotator_id IS NULL
""")
available_count = cursor.fetchone()[0]
print(f"可领取任务数量: {available_count}")

if available_count < 10:
    print("创建可领取任务...")
    
    if pending_count < 100:
        print("创建pending数据...")
        for i in range(100):
            cursor.execute("""
                INSERT INTO raw_data (title, content, source_url, published_at, hash, status, created_at)
                VALUES (%s, %s, %s, %s, %s, 'pending', NOW())
            """, (f'新数据{i+1}', f'内容{i+1}', f'https://example.com/{i+1}', 
                  '2026-06-26 00:00:00', f'new_hash_{i+1}'))
        conn.commit()
        pending_count = 100
    
    # 获取pending数据ID
    cursor.execute("SELECT id FROM raw_data WHERE status = 'pending' LIMIT 500")
    pending_ids = [row[0] for row in cursor.fetchall()]
    print(f"获取到 {len(pending_ids)} 条pending数据")
    
    # 创建10个任务
    batch_size = len(pending_ids) // 10
    for i in range(10):
        start_idx = i * batch_size
        end_idx = start_idx + batch_size if i < 9 else len(pending_ids)
        task_data_ids = pending_ids[start_idx:end_idx]
        
        cursor.execute("""
            INSERT INTO annotation_tasks (task_name, data_ids, annotator_id, status, created_at)
            VALUES (%s, %s, NULL, 'pending', NOW())
        """, (f'待领取任务-{i+1}', str(task_data_ids)))
    
    conn.commit()
    print("任务创建完成")

print("验证结果...")
cursor.execute("""
    SELECT COUNT(*) FROM annotation_tasks 
    WHERE status = 'pending' AND annotator_id IS NULL
""")
final_count = cursor.fetchone()[0]
print(f"最终可领取任务数量: {final_count}")

cursor.close()
conn.close()
print("执行完成!")