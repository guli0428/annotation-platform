import sys
sys.path.insert(0, 'd:\\ide\\annotation-platform\\backend')

from app import create_app
from models import RawData
from utils.db import db

app = create_app()
with app.app_context():
    # 将 10000 条数据改为 pending 状态
    print('=== 更新数据状态 ===')
    
    # 获取部分数据
    total_count = RawData.query.count()
    print(f'总数据量: {total_count}')
    
    # 将前 10000 条数据改为 pending
    data_to_update = RawData.query.limit(10000).all()
    
    for data_item in data_to_update:
        data_item.status = 'pending'
    
    db.session.commit()
    
    print(f'已将 {len(data_to_update)} 条数据改为 pending 状态')
    
    # 验证状态分布
    pending_count = RawData.query.filter_by(status='pending').count()
    assigned_count = RawData.query.filter_by(status='assigned').count()
    annotated_count = RawData.query.filter_by(status='annotated').count()
    completed_count = RawData.query.filter_by(status='completed').count()
    
    print(f'\n状态分布:')
    print(f'  pending: {pending_count}')
    print(f'  assigned: {assigned_count}')
    print(f'  annotated: {annotated_count}')
    print(f'  completed: {completed_count}')