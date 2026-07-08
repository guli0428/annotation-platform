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

# 检查总数
cursor.execute("SELECT COUNT(*) FROM raw_data")
total = cursor.fetchone()[0]
print(f"\n总数据量: {total}条")

# 检查前5条数据
cursor.execute("SELECT id, title, status, created_at FROM raw_data ORDER BY id LIMIT 5")
print("\n前5条数据:")
for row in cursor.fetchall():
    print(f"  ID:{row[0]}, title:{row[1][:30]}, status:{row[2]}, created_at:{row[3]}")

cursor.close()
conn.close()