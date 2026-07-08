import pymysql

db_config = {'host': 'localhost', 'port': 3306, 'user': 'root', 'password': '12345678', 'database': 'annotation_system', 'charset': 'utf8mb4'}
connection = pymysql.connect(**db_config)
with connection.cursor() as cursor:
    cursor.execute('SELECT COUNT(*) FROM raw_data')
    count = cursor.fetchone()[0]
    print(f'最终数据量: {count} 条')
    
    # 查看部分数据
    cursor.execute('SELECT title, content FROM raw_data LIMIT 5')
    print('\n数据样例:')
    for row in cursor.fetchall():
        print(f'  标题: {row[0]}')
        print(f'  内容: {row[1][:50]}...')
connection.close()