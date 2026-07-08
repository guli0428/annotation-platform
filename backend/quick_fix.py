import sys
import random
from datetime import datetime
sys.path.insert(0, 'd:\\ide\\annotation-platform\\backend')

from app import create_app
from models import RawData, AnnotationTask, User
from utils.db import db
from sqlalchemy import text

app = create_app()
with app.app_context():
    # 1. 将部分 assigned 数据改为 completed（随机222条）
    print('=== 更新已完成为0 ===')
    result = db.session.execute(text("SELECT id FROM raw_data WHERE status = 'assigned'"))
    assigned_ids = [row[0] for row in result]
    print(f'当前 assigned 数据: {len(assigned_ids)} 条')
    
    random.shuffle(assigned_ids)
    completed_count = min(222, len(assigned_ids))
    for data_id in assigned_ids[:completed_count]:
        db.session.execute(text("UPDATE raw_data SET status = 'completed' WHERE id = :id"), {'id': data_id})
    db.session.commit()
    print(f'已将 {completed_count} 条数据改为 completed')
    
    # 2. 生成3000条新数据
    print('\n=== 生成更多数据 ===')
    data_sources = ['微博', '知乎', '今日头条', '网易新闻', '搜狐新闻', '腾讯新闻', '新浪新闻', '澎湃新闻', '36氪', '微信公众号']
    categories = ['科技', '娱乐', '体育', '财经', '教育', '健康', '历史', '军事', '社会', '文化']
    
    existing_count = RawData.query.count()
    new_data = []
    for i in range(3000):
        new_data.append({
            'title': f'新闻#{existing_count + i + 1}',
            'content': f'来自{random.choice(data_sources)}的{random.choice(categories)}类新闻内容',
            'source_url': f'https://example.com/news/{existing_count + i + 1}',
            'published_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'hash': f'hash_new_{existing_count + i + 1}',
            'status': 'pending',
            'created_at': datetime.now()
        })
    
    db.session.execute(text("""
        INSERT INTO raw_data (title, content, source_url, published_at, hash, status, created_at)
        VALUES (:title, :content, :source_url, :published_at, :hash, :status, :created_at)
    """), new_data)
    db.session.commit()
    print(f'已生成 3000 条新数据')
    
    # 3. 增加任务
    print('\n=== 增加任务 ===')
    users = User.query.filter_by(role='annotator').all()
    
    # 获取所有 pending 数据
    result = db.session.execute(text("SELECT id FROM raw_data WHERE status = 'pending'"))
    pending_ids = [row[0] for row in result]
    random.shuffle(pending_ids)
    
    task_created = 0
    task_data = []
    for user in users:
        for _ in range(3):  # 每个用户3个任务
            if len(pending_ids) < 30:
                break
            task_size = random.randint(30, 100)
            if len(pending_ids) < task_size:
                task_size = len(pending_ids)
            
            selected_ids = pending_ids[:task_size]
            pending_ids = pending_ids[task_size:]
            
            # 更新状态
            for data_id in selected_ids:
                db.session.execute(text("UPDATE raw_data SET status = 'assigned' WHERE id = :id"), {'id': data_id})
            
            # 创建任务
            db.session.execute(text("""
                INSERT INTO annotation_tasks (task_name, data_ids, annotator_id, status, created_at)
                VALUES (:task_name, :data_ids, :annotator_id, 'assigned', :created_at)
            """), {
                'task_name': f'{user.username}的标注任务#{task_created + 1}',
                'data_ids': str(selected_ids),
                'annotator_id': user.id,
                'created_at': datetime.now()
            })
            
            task_created += 1
    
    db.session.commit()
    print(f'创建了 {task_created} 个新任务')
    
    # 4. 验证
    print('\n=== 验证结果 ===')
    result = db.session.execute(text("SELECT status, COUNT(*) FROM raw_data GROUP BY status"))
    for row in result:
        print(f'  {row[0]}: {row[1]}')
    
    total = db.session.execute(text("SELECT COUNT(*) FROM raw_data")).fetchone()[0]
    print(f'\n总计: {total} 条数据')
    
    task_count = db.session.execute(text("SELECT COUNT(*) FROM annotation_tasks")).fetchone()[0]
    print(f'任务总数: {task_count}')
    
    print('\n各用户任务量:')
    for user in users:
        result = db.session.execute(text("SELECT COUNT(*), SUM(JSON_LENGTH(data_ids)) FROM annotation_tasks WHERE annotator_id = :id"), {'id': user.id})
        task_count, data_count = result.fetchone()
        print(f'  {user.username}: {task_count} 个任务, 共 {data_count} 条数据')