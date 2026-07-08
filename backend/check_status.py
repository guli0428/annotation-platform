import sys
sys.path.insert(0, 'd:\\ide\\annotation-platform\\backend')

from app import create_app
from models import RawData, AnnotationTask
from utils.db import db

app = create_app()
with app.app_context():
    print('=== 数据状态 ===')
    pending_data = RawData.query.filter_by(status='pending').count()
    assigned_data = RawData.query.filter_by(status='assigned').count()
    completed_data = RawData.query.filter_by(status='completed').count()
    
    print(f'pending: {pending_data}')
    print(f'assigned: {assigned_data}')
    print(f'completed: {completed_data}')
    print(f'总计: {pending_data + assigned_data + completed_data}')
    
    print('\n=== 任务状态 ===')
    all_tasks = AnnotationTask.query.all()
    pending_tasks = [t for t in all_tasks if t.status == 'pending' and not t.annotator_id]
    assigned_tasks = [t for t in all_tasks if t.annotator_id]
    
    print(f'可领取任务: {len(pending_tasks)}')
    print(f'已分配任务: {len(assigned_tasks)}')
    print(f'总任务数: {len(all_tasks)}')
    
    if pending_tasks:
        print('\n可领取任务:')
        for task in pending_tasks[:5]:
            print(f'  ID={task.id}, 名称={task.task_name}, 数据量={len(task.data_ids)}')