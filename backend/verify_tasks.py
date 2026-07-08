import pymysql

conn = pymysql.connect(
    host='localhost',
    user='root',
    password='12345678',
    database='annotation_system',
    charset='utf8mb4'
)

cursor = conn.cursor()

print('=== 数据库任务数据 ===')
cursor.execute("""
    SELECT id, task_name, annotator_id, status, data_ids 
    FROM annotation_tasks 
    WHERE status = 'pending' AND annotator_id IS NULL
    LIMIT 5
""")

rows = cursor.fetchall()
print(f'找到 {len(rows)} 条可领取任务')

for row in rows:
    task_id, task_name, annotator_id, status, data_ids = row
    print(f'任务ID={task_id}, 名称={task_name}, annotator_id={annotator_id}, status={status}')
    print(f'  data_ids类型={type(data_ids)}, data_ids长度={len(str(data_ids))}')

# 检查data_ids字段
cursor.execute("DESCRIBE annotation_tasks")
print('\n=== 表结构 ===')
for row in cursor.fetchall():
    print(f'  {row[0]}: {row[1]}')

cursor.close()
conn.close()