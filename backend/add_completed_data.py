import sys
import random
from datetime import datetime
sys.path.insert(0, 'd:\\ide\\annotation-platform\\backend')

from app import create_app
from models import RawData, AnnotationTask, User
from utils.db import db

app = create_app()
with app.app_context():
    # 1. 将部分 assigned 数据改为 completed
    print('=== 更新已完成为0的问题 ===')
    assigned_data = RawData.query.filter_by(status='assigned').all()
    print(f'当前 assigned 数据: {len(assigned_data)} 条')
    
    # 随机将30%的 assigned 改为 completed
    completed_count = int(len(assigned_data) * 0.3)
    if completed_count > 0:
        random.shuffle(assigned_data)
        for data_item in assigned_data[:completed_count]:
            data_item.status = 'completed'
        db.session.commit()
        print(f'已将 {completed_count} 条数据改为 completed')
    
    # 2. 生成更多数据（5000条）
    print('\n=== 生成更多数据 ===')
    data_sources = [
        '微博', '知乎', '今日头条', '微信公众号', '网易新闻',
        '搜狐新闻', '腾讯新闻', '新浪新闻', '澎湃新闻', '36氪'
    ]
    
    categories = [
        '科技', '娱乐', '体育', '财经', '教育', '健康', '历史', '军事', '社会', '文化'
    ]
    
    new_data_count = 5000
    batch_size = 500
    
    for batch in range(new_data_count // batch_size):
        batch_data = []
        for i in range(batch_size):
            category = random.choice(categories)
            source = random.choice(data_sources)
            
            title = f'新闻#{RawData.query.count() + batch * batch_size + i + 1}'
            content = f'来自{source}的{category}类新闻内容'
            source_url = f'https://{source.lower()}.com/news/{batch * batch_size + i + 1}'
            
            data_item = RawData(
                title=title,
                content=content,
                source_url=source_url,
                published_at=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                hash=f'hash_new_{batch * batch_size + i + 1}',
                status='pending',
                created_at=datetime.now()
            )
            batch_data.append(data_item)
        
        db.session.bulk_save_objects(batch_data)
        db.session.commit()
    
    print(f'已生成 {new_data_count} 条新数据')
    
    # 3. 增加任务总数（多分配几轮）
    print('\n=== 增加任务总数 ===')
    users = User.query.filter_by(role='annotator').all()
    pending_data = RawData.query.filter_by(status='pending').all()
    print(f'待分配数据: {len(pending_data)} 条')
    
    # 给每个用户创建2-3个任务
    task_created = 0
    for user in users:
        task_count = random.randint(2, 3)
        for _ in range(task_count):
            if len(pending_data) < 30:
                break
            
            task_size = random.randint(30, min(150, len(pending_data)))
            selected_data = random.sample(pending_data, task_size)
            data_ids = [d.id for d in selected_data]
            
            for data_item in selected_data:
                data_item.status = 'assigned'
            
            pending_data = [d for d in pending_data if d.id not in data_ids]
            
            task = AnnotationTask(
                task_name=f'{user.username}的标注任务#{task_created + 1}',
                data_ids=data_ids,
                annotator_id=user.id,
                status='assigned',
                created_at=datetime.now()
            )
            db.session.add(task)
            db.session.commit()
            
            task_created += 1
    
    print(f'创建了 {task_created} 个新任务')
    
    # 4. 验证结果
    print('\n=== 验证结果 ===')
    total_count = RawData.query.count()
    pending_count = RawData.query.filter_by(status='pending').count()
    assigned_count = RawData.query.filter_by(status='assigned').count()
    completed_count = RawData.query.filter_by(status='completed').count()
    annotated_count = RawData.query.filter_by(status='annotated').count()
    
    print(f'\n数据状态分布:')
    print(f'  pending: {pending_count}')
    print(f'  assigned: {assigned_count}')
    print(f'  annotated: {annotated_count}')
    print(f'  completed: {completed_count}')
    print(f'  总计: {total_count}')
    
    # 任务总数
    task_count = AnnotationTask.query.count()
    print(f'\n任务总数: {task_count}')
    
    # 每个用户的任务量
    print(f'\n各用户任务量:')
    for user in users:
        user_tasks = AnnotationTask.query.filter_by(annotator_id=user.id).all()
        total_data_count = sum(len(task.data_ids) for task in user_tasks)
        print(f'  {user.username}: {len(user_tasks)} 个任务, 共 {total_data_count} 条数据')