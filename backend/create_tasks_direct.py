import sys
from datetime import datetime
sys.path.insert(0, 'd:\\ide\\annotation-platform\\backend')

from app import create_app
from models import RawData, AnnotationTask
from utils.db import db

app = create_app()

try:
    with app.app_context():
        print('=== 检查当前状态 ===')
        
        # 检查数据
        pending_count = RawData.query.filter_by(status='pending').count()
        assigned_count = RawData.query.filter_by(status='assigned').count()
        completed_count = RawData.query.filter_by(status='completed').count()
        
        print(f'数据状态:')
        print(f'  pending: {pending_count}')
        print(f'  assigned: {assigned_count}')
        print(f'  completed: {completed_count}')
        
        # 检查任务
        available_tasks = AnnotationTask.query.filter_by(status='pending').filter(AnnotationTask.annotator_id == None).all()
        assigned_tasks = AnnotationTask.query.filter(AnnotationTask.annotator_id != None).all()
        
        print(f'\n任务状态:')
        print(f'  可领取任务: {len(available_tasks)}')
        print(f'  已分配任务: {len(assigned_tasks)}')
        
        # 创建可领取任务
        if pending_count < 100:
            print('\n=== 创建pending数据 ===')
            for i in range(100):
                data = RawData(
                    title=f'新待分配数据{i+1}',
                    content=f'这是第{i+1}条待分配数据的内容',
                    source_url=f'https://example.com/new{i+1}',
                    published_at=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    hash=f'new_hash_{i+1}',
                    status='pending',
                    created_at=datetime.now()
                )
                db.session.add(data)
            
            db.session.commit()
            pending_count = 100
            print(f'创建了 100 条pending数据')
        
        # 创建可领取任务
        if len(available_tasks) < 10:
            print('\n=== 创建可领取任务 ===')
            
            # 获取pending数据
            pending_data = RawData.query.filter_by(status='pending').limit(500).all()
            data_ids = [d.id for d in pending_data]
            
            print(f'使用 {len(data_ids)} 条数据创建任务')
            
            # 分成10个任务
            batch_size = len(data_ids) // 10
            
            for i in range(10):
                start_idx = i * batch_size
                end_idx = start_idx + batch_size if i < 9 else len(data_ids)
                task_data_ids = data_ids[start_idx:end_idx]
                
                if len(task_data_ids) == 0:
                    continue
                
                task = AnnotationTask(
                    task_name=f'待领取任务-{i+1}',
                    data_ids=task_data_ids,
                    annotator_id=None,  # 不分配给任何人
                    status='pending',
                    created_at=datetime.now()
                )
                db.session.add(task)
                
                print(f'创建任务 {i+1}: {len(task_data_ids)} 条数据')
            
            db.session.commit()
            print('任务创建成功')
        
        # 验证结果
        print('\n=== 验证结果 ===')
        available_tasks = AnnotationTask.query.filter_by(status='pending').filter(AnnotationTask.annotator_id == None).all()
        
        print(f'可领取任务: {len(available_tasks)} 个')
        
        if available_tasks:
            print('\n可领取任务列表:')
            for task in available_tasks[:10]:
                data_count = len(task.data_ids) if task.data_ids else 0
                print(f'  ID={task.id}, 名称={task.task_name}, 数据量={data_count}条')

except Exception as e:
    print(f'错误: {e}')
    import traceback
    traceback.print_exc()