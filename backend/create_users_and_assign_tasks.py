import sys
import random
sys.path.insert(0, 'd:\\ide\\annotation-platform\\backend')

from app import create_app
from services.auth_service import AuthService
from services.task_service import TaskService
from models import RawData, User
from utils.db import db

app = create_app()
with app.app_context():
    # 创建多个标注员用户
    users = []
    usernames = ['annotator1', 'annotator2', 'annotator3', 'annotator4', 'annotator5']
    
    print('=== 创建标注员用户 ===')
    for username in usernames:
        user, error = AuthService.register_user(username, '123456', 'annotator')
        if error:
            # 用户已存在，直接查询
            existing_user = User.query.filter_by(username=username).first()
            if existing_user:
                users.append(existing_user)
                print(f'用户 {username} 已存在 (ID: {existing_user.id})')
        else:
            users.append(user)
            print(f'创建用户 {username} 成功 (ID: {user.id})')
    
    print(f'\n总共 {len(users)} 个标注员用户')
    
    # 获取所有数据
    print('\n=== 获取数据 ===')
    data_list = RawData.query.filter_by(status='pending').limit(500).all()
    print(f'找到 {len(data_list)} 条 pending 状态的数据')
    
    if len(data_list) > 0:
        # 为每个用户创建任务
        print('\n=== 创建任务 ===')
        batch_size = len(data_list) // len(users)  # 每个用户分配的数据量
        
        for i, user in enumerate(users):
            # 获取该用户的数据批次
            start_idx = i * batch_size
            end_idx = start_idx + batch_size if i < len(users) - 1 else len(data_list)
            user_data = data_list[start_idx:end_idx]
            
            if len(user_data) == 0:
                continue
            
            data_ids = [d.id for d in user_data]
            task_name = f'标注任务-{i+1} ({user.username})'
            
            # 创建任务
            task, error = TaskService.create_task(
                task_name=task_name,
                data_ids=data_ids,
                annotator_id=user.id
            )
            
            if error:
                print(f'为用户 {user.username} 创建任务失败: {error}')
            else:
                print(f'为用户 {user.username} 创建任务成功: 任务ID={task.id}, 数据量={len(data_ids)}')
                
                # 更新数据状态为 assigned
                for data_item in user_data:
                    data_item.status = 'assigned'
                db.session.commit()
    
    print('\n=== 任务分配完成 ===')
    
    # 验证任务
    print('\n=== 验证任务 ===')
    all_tasks = TaskService.get_task_list(page=1, per_page=100)
    print(f'总任务数: {all_tasks.get("total", 0)}')
    
    for task_item in all_tasks.get('items', []):
        print(f'任务 {task_item.get("task_name")}: 标注员={task_item.get("annotator_id")}, 状态={task_item.get("status")}')