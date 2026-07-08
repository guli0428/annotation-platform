import sys
sys.path.insert(0, 'd:\\ide\\annotation-platform\\backend')

from app import create_app
from models import RawData, AnnotationTask
from utils.db import db
from sqlalchemy import text

app = create_app()
with app.app_context():
    print('=== 当前状态 ===')
    
    # 检查数据
    with db.engine.connect() as conn:
        result = conn.execute(text("SELECT status, COUNT(*) FROM raw_data GROUP BY status"))
        for row in result:
            print(f'数据状态 {row[0]}: {row[1]} 条')
        
        # 检查任务
        result = conn.execute(text("""
            SELECT status, 
                   SUM(CASE WHEN annotator_id IS NULL THEN 1 ELSE 0 END) as available,
                   SUM(CASE WHEN annotator_id IS NOT NULL THEN 1 ELSE 0 END) as assigned,
                   COUNT(*) as total
            FROM annotation_tasks GROUP BY status
        """))
        for row in result:
            print(f'任务状态 {row[0]}: 可领取={row[1]}, 已分配={row[2]}, 总计={row[3]}')
    
    # 获取pending数据
    with db.engine.connect() as conn:
        result = conn.execute(text("SELECT id FROM raw_data WHERE status = 'pending' LIMIT 1000"))
        pending_ids = [row[0] for row in result]
        print(f'\n找到 {len(pending_ids)} 条pending数据')
    
    # 如果没有pending数据，创建一些
    if len(pending_ids) < 100:
        print('pending数据不足，创建新数据...')
        for i in range(100):
            conn.execute(text("""
                INSERT INTO raw_data (title, content, source_url, published_at, hash, status, created_at)
                VALUES (:title, :content, :source_url, :published_at, :hash, 'pending', NOW())
            """), {
                'title': f'新数据{i+1}',
                'content': f'内容{i+1}',
                'source_url': f'https://example.com/{i+1}',
                'published_at': '2026-06-26 00:00:00',
                'hash': f'hash_{i+1}'
            })
        conn.commit()
        
        result = conn.execute(text("SELECT id FROM raw_data WHERE status = 'pending' LIMIT 1000"))
        pending_ids = [row[0] for row in result]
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
        
        conn.execute(text("""
            INSERT INTO annotation_tasks (task_name, data_ids, annotator_id, status, created_at)
            VALUES (:task_name, :data_ids, NULL, 'pending', NOW())
        """), {
            'task_name': f'待领取任务-{i+1}',
            'data_ids': str(task_data_ids)
        })
    
    conn.commit()
    
    # 验证结果
    print('\n=== 验证结果 ===')
    with db.engine.connect() as conn:
        result = conn.execute(text("""
            SELECT id, task_name, data_ids 
            FROM annotation_tasks 
            WHERE status = 'pending' AND annotator_id IS NULL
            LIMIT 10
        """))
        for row in result:
            data_count = len(eval(row[2])) if row[2] else 0
            print(f'任务 {row[0]}: {row[1]}, 数据量={data_count}')
        
        result = conn.execute(text("""
            SELECT COUNT(*) FROM annotation_tasks 
            WHERE status = 'pending' AND annotator_id IS NULL
        """))
        available_count = result.fetchone()[0]
        print(f'\n可领取任务总数: {available_count}')