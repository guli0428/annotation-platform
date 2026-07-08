import pymysql

conn = pymysql.connect(
    host='localhost',
    user='root',
    password='12345678',
    database='annotation_system',
    charset='utf8mb4'
)

cursor = conn.cursor()

# 检查raw_data表状态分布
cursor.execute("SELECT status, COUNT(*) FROM raw_data GROUP BY status")
print("=== raw_data表状态分布 ===")
for row in cursor.fetchall():
    print(f"  {row[0]}: {row[1]}条")

# 检查annotations表数量
cursor.execute("SELECT COUNT(*) FROM annotations")
annotations_count = cursor.fetchone()[0]
print(f"\n=== annotations表 ===")
print(f"  标注记录数: {annotations_count}条")

# 检查任务状态分布
cursor.execute("SELECT status, COUNT(*) FROM annotation_tasks GROUP BY status")
print(f"\n=== annotation_tasks表状态分布 ===")
for row in cursor.fetchall():
    print(f"  {row[0]}: {row[1]}条")

cursor.close()
conn.close()