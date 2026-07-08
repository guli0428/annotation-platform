import pymysql
import json

conn = pymysql.connect(
    host='localhost',
    user='root',
    password='12345678',
    database='annotation_system',
    charset='utf8mb4'
)

cursor = conn.cursor()

# 获取任务45的数据
cursor.execute("SELECT data_ids FROM annotation_tasks WHERE id = 45")
row = cursor.fetchone()
if row:
    data_ids_str = row[0]
    print(f'data_ids原始值: {data_ids_str[:100]}...')
    
    try:
        data_ids = json.loads(data_ids_str)
        print(f'解析后的data_ids: {data_ids[:10]}')
        print(f'数据总数: {len(data_ids)}')
        
        # 检查前几个数据是否存在
        for data_id in data_ids[:5]:
            cursor.execute("SELECT id, title FROM raw_data WHERE id = %s", (data_id,))
            result = cursor.fetchone()
            if result:
                print(f'  数据ID {data_id}: 存在 - {result[1][:30]}')
            else:
                print(f'  数据ID {data_id}: 不存在')
    except Exception as e:
        print(f'解析失败: {e}')

cursor.close()
conn.close()