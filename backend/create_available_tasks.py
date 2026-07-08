import pymysql

# 连接数据库
conn = pymysql.connect(
    host='localhost',
    user='root',
    password='12345678',
    database='annotation_system',
    charset='utf8mb4'
)

cursor = conn.cursor()

print('=== 创建可领取任务 ===')

# 获取pending数据ID
cursor.execute("SELECT id FROM raw_data WHERE status = 'pending' LIMIT 500")
pending_ids = [row[0] for row in cursor.fetchall()]
print(f'找到 {len(pending_ids)} 条pending数据')

# 创建10个可领取任务
batch_size = len(pending_ids) // 10
for i in range(10):
    start_idx = i * batch_size
    end_idx = start_idx + batch_size if i < 9 else len(pending_ids)
    task_data_ids = pending_ids[start_idx:end_idx]
    
    if len(task_data_ids) == 0:
        continue
    
    # 直接插入数据
    cursor.execute("""
        INSERT INTO annotation_tasks (task_name, data_ids, annotator_id, status, created_at)
        VALUES (%s, %s, NULL, 'pending', NOW())
    """, (f'待领取任务-{i+1}', str(task_data_ids)))
    print(f'创建任务 {i+1}: {len(task_data_ids)} 条数据')

conn.commit()

# 验证结果
cursor.execute("""
    SELECT id, task_name, data_ids 
    FROM annotation_tasks 
    WHERE status = 'pending' AND annotator_id IS NULL
    LIMIT 10
""")

print('\n可领取任务列表:')
for row in cursor.fetchall():
    task_id, task_name, data_ids_str = row
    try:
        data_count = len(eval(data_ids_str)) if data_ids_str else 0
    except:
        data_count = 0
    print(f'  任务 {task_id}: {task_name}, 数据量={data_count}条')

cursor.execute("""
    SELECT COUNT(*) FROM annotation_tasks 
    WHERE status = 'pending' AND annotator_id IS NULL
""")
available_count = cursor.fetchone()[0]
print(f'\n可领取任务总数: {available_count}')

cursor.close()
conn.close()
print('操作完成!')