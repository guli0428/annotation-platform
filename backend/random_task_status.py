import sys
import random
from datetime import datetime
sys.path.insert(0, 'd:\\ide\\annotation-platform\\backend')

from app import create_app
from models import AnnotationTask, RawData
from utils.db import db

app = create_app()
with app.app_context():
    # 获取所有任务
    tasks = AnnotationTask.query.all()
    print(f'任务总数: {len(tasks)}')
    
    # 随机分配任务状态
    statuses = ['pending', 'assigned', 'completed']
    status_distribution = []
    
    for task in tasks:
        # 随机选择状态
        new_status = random.choice(statuses)
        task.status = new_status
        status_distribution.append(new_status)
    
    db.session.commit()
    
    # 统计任务状态分布
    pending_count = status_distribution.count('pending')
    assigned_count = status_distribution.count('assigned')
    completed_count = status_distribution.count('completed')
    
    print(f'\n任务状态分布:')
    print(f'  待处理 (pending): {pending_count}')
    print(f'  进行中 (assigned): {assigned_count}')
    print(f'  已完成 (completed): {completed_count}')
    
    # 更新数据状态匹配任务状态
    print(f'\n=== 更新数据状态 ===')
    for task in tasks:
        data_ids = task.data_ids
        
        # 根据任务状态更新数据状态
        if task.status == 'completed':
            new_data_status = 'completed'
        elif task.status == 'assigned':
            new_data_status = 'assigned'
        else:
            new_data_status = 'pending'
        
        # 更新数据状态
        if isinstance(data_ids, list) and len(data_ids) > 0:
            for data_id in data_ids:
                data = RawData.query.get(data_id)
                if data:
                    data.status = new_data_status
    
    db.session.commit()
    print('数据状态已同步更新')
    
    # 验证数据状态分布
    print(f'\n数据状态分布:')
    pending_data = RawData.query.filter_by(status='pending').count()
    assigned_data = RawData.query.filter_by(status='assigned').count()
    completed_data = RawData.query.filter_by(status='completed').count()
    
    print(f'  pending: {pending_data}')
    print(f'  assigned: {assigned_data}')
    print(f'  completed: {completed_data}')
    print(f'  总计: {pending_data + assigned_data + completed_data}')