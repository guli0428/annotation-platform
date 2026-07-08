import pymysql

config = {'host': 'localhost', 'port': 3306, 'user': 'root', 'password': '12345678', 'database': 'annotation_system', 'charset': 'utf8mb4'}
conn = pymysql.connect(**config)

try:
    with conn.cursor() as cursor:
        # 1. 将 processing 改为 assigned（进行中）
        cursor.execute("UPDATE raw_data SET status = 'assigned' WHERE status = 'processing'")
        affected1 = cursor.rowcount
        
        # 2. 将 completed 改为 annotated（已完成）
        cursor.execute("UPDATE raw_data SET status = 'annotated' WHERE status = 'completed'")
        affected2 = cursor.rowcount
        
        conn.commit()
        
        # 统计
        cursor.execute('SELECT status, COUNT(*) FROM raw_data GROUP BY status')
        print('状态更新完成:')
        print(f'  processing → assigned: {affected1}条')
        print(f'  completed → annotated: {affected2}条')
        print('\n当前状态分布:')
        for row in cursor.fetchall():
            print(f'  {row[0]}: {row[1]}条')
            
finally:
    conn.close()