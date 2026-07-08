import sys
sys.path.insert(0, 'd:\\ide\\annotation-platform\\backend')

from app import create_app
from utils.db import db
from sqlalchemy import inspect

app = create_app()
with app.app_context():
    inspector = inspect(db.engine)
    
    # 检查所有表
    print('=== 数据库表 ===')
    tables = inspector.get_table_names()
    for table in tables:
        print(f'  {table}')
    
    # 检查 raw_data 表是否存在
    if 'raw_data' in tables:
        print('\n=== raw_data 表结构 ===')
        columns = inspector.get_columns('raw_data')
        for col in columns:
            print(f'  {col["name"]}: {col["type"]}')
        
        # 查询数据数量
        from sqlalchemy import text
        with db.engine.connect() as conn:
            result = conn.execute(text('SELECT COUNT(*) FROM raw_data'))
            count = result.fetchone()[0]
            print(f'\n数据总数: {count}')
            
            # 查询前5条数据
            if count > 0:
                result = conn.execute(text('SELECT id, title, status FROM raw_data LIMIT 5'))
                print('\n前5条数据:')
                for row in result:
                    print(f'  ID={row[0]}, Title={row[1]}, Status={row[2]}')