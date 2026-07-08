import sys
import random
from datetime import datetime, timedelta
sys.path.insert(0, 'd:\\ide\\annotation-platform\\backend')

from app import create_app
from models import RawData, User, AnnotationTask
from utils.db import db

app = create_app()
with app.app_context():
    # 删除旧数据
    print('=== 清理旧数据 ===')
    RawData.query.delete()
    AnnotationTask.query.delete()
    db.session.commit()
    print('旧数据已清理')
    
    # 生成10000条数据
    print('\n=== 生成新数据 ===')
    data_sources = [
        '微博', '知乎', '今日头条', '微信公众号', '网易新闻',
        '搜狐新闻', '腾讯新闻', '新浪新闻', '澎湃新闻', '36氪'
    ]
    
    categories = [
        '科技', '娱乐', '体育', '财经', '教育', '健康', '历史', '军事', '社会', '文化'
    ]
    
    total_data = 10000
    batch_size = 500
    
    for batch in range(total_data // batch_size):
        batch_data = []
        for i in range(batch_size):
            category = random.choice(categories)
            source = random.choice(data_sources)
            
            title = f'{category}新闻#{batch * batch_size + i + 1}'
            content = f'这是一条来自{source}的{category}类新闻内容。详细描述了相关事件的发展和影响。新闻编号: {batch * batch_size + i + 1}'
            source_url = f'https://{source.lower()}.com/news/{batch * batch_size + i + 1}'
            
            days_ago = random.randint(0, 365)
            published_at = datetime.now() - timedelta(days=days_ago)
            
            data_item = RawData(
                title=title,
                content=content,
                source_url=source_url,
                published_at=published_at.strftime('%Y-%m-%d %H:%M:%S'),
                hash=f'hash_{batch * batch_size + i + 1}',
                status='pending',
                created_at=datetime.now()
            )
            batch_data.append(data_item)
        
        db.session.bulk_save_objects(batch_data)
        db.session.commit()
        
        print(f'已生成 {(batch + 1) * batch_size} 条数据')
    
    total_count = RawData.query.count()
    print(f'\n数据生成完成，总数: {total_count}')
    
    # 获取用户
    print('\n=== 获取用户 ===')
    users = User.query.filter_by(role='annotator').all()
    print(f'找到 {len(users)} 个标注员用户')
    
    # 随机分配数据给用户（不平均分配）
    print('\n=== 随机分配任务 ===')
    all_data = RawData.query.filter_by(status='pending').all()
    print(f'待分配数据: {len(all_data)} 条')
    
    # 随机分配策略：每个用户随机分配30-200条数据
    for user in users:
        # 随机分配数量
        task_size = random.randint(30, 200)
        
        # 从待分配数据中随机选择
        if len(all_data) < task_size:
            task_size = len(all_data)
        
        if task_size == 0:
            continue
        
        # 随机选择数据
        selected_data = random.sample(all_data, task_size)
        data_ids = [d.id for d in selected_data]
        
        # 更新数据状态
        for data_item in selected_data:
            data_item.status = 'assigned'
        
        # 从待分配池中移除已分配的数据
        all_data = [d for d in all_data if d.id not in data_ids]
        
        # 创建任务
        task_name = f'{user.username}的标注任务'
        task = AnnotationTask(
            task_name=task_name,
            data_ids=data_ids,  # 必须提供 data_ids
            annotator_id=user.id,
            status='assigned',
            created_at=datetime.now()
        )
        db.session.add(task)
        db.session.commit()
        
        print(f'{user.username}: 分配了 {task_size} 条数据 (任务ID={task.id})')
    
    # 验证分配结果
    print('\n=== 验证结果 ===')
    
    # 数据状态分布
    pending_count = RawData.query.filter_by(status='pending').count()
    assigned_count = RawData.query.filter_by(status='assigned').count()
    annotated_count = RawData.query.filter_by(status='annotated').count()
    completed_count = RawData.query.filter_by(status='completed').count()
    
    print(f'\n数据状态分布:')
    print(f'  pending: {pending_count}')
    print(f'  assigned: {assigned_count}')
    print(f'  annotated: {annotated_count}')
    print(f'  completed: {completed_count}')
    print(f'  总计: {pending_count + assigned_count + annotated_count + completed_count}')
    
    # 任务统计
    task_count = AnnotationTask.query.count()
    print(f'\n任务总数: {task_count}')
    
    # 每个用户的任务量
    print(f'\n各用户任务量:')
    for user in users:
        user_tasks = AnnotationTask.query.filter_by(annotator_id=user.id).all()
        total_data_count = 0
        for task in user_tasks:
            total_data_count += len(task.data_ids)
        print(f'  {user.username}: {len(user_tasks)} 个任务, 共 {total_data_count} 条数据')