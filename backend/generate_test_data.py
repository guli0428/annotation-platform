import sys
import random
from datetime import datetime, timedelta
sys.path.insert(0, 'd:\\ide\\annotation-platform\\backend')

from app import create_app
from models import RawData
from utils.db import db

app = create_app()
with app.app_context():
    print('=== 生成测试数据 ===')
    
    # 定义数据源和分类
    data_sources = [
        '微博', '知乎', '今日头条', '微信公众号', '网易新闻',
        '搜狐新闻', '腾讯新闻', '新浪新闻', '澎湃新闻', '36氪',
        '虎嗅', '界面新闻', '豆瓣', 'Reddit', 'Hacker News'
    ]
    
    categories = [
        '科技', '娱乐', '体育', '财经', '教育', '健康', '历史', '军事', '社会', '文化'
    ]
    
    # 生成1000条数据
    data_count = 1000
    print(f'生成 {data_count} 条数据...')
    
    batch_size = 100
    for batch in range(data_count // batch_size):
        batch_data = []
        for i in range(batch_size):
            # 随机生成标题和内容
            category = random.choice(categories)
            source = random.choice(data_sources)
            
            title = f'{category}新闻#{batch * batch_size + i + 1}: {source}发布的最新消息'
            content = f'这是一条来自{source}的{category}类新闻内容。详细描述了相关事件的发展和影响。'
            source_url = f'https://{source.lower()}.com/news/{batch * batch_size + i + 1}'
            
            # 随机时间（过去30天内）
            days_ago = random.randint(0, 30)
            published_at = datetime.now() - timedelta(days=days_ago)
            
            # 随机状态
            status = random.choice(['pending', 'assigned', 'annotated', 'completed'])
            
            # 创建数据记录
            data_item = RawData(
                title=title,
                content=content,
                source_url=source_url,
                published_at=published_at.strftime('%Y-%m-%d %H:%M:%S'),
                hash=f'hash_{batch * batch_size + i + 1}',
                status=status,
                created_at=datetime.now()
            )
            batch_data.append(data_item)
        
        # 批量插入
        db.session.bulk_save_objects(batch_data)
        db.session.commit()
        
        if (batch + 1) % 10 == 0:
            print(f'已生成 {(batch + 1) * batch_size} 条数据')
    
    # 验证数据
    total_count = RawData.query.count()
    print(f'\n生成完成，总数据量: {total_count}')
    
    # 状态分布
    pending_count = RawData.query.filter_by(status='pending').count()
    assigned_count = RawData.query.filter_by(status='assigned').count()
    annotated_count = RawData.query.filter_by(status='annotated').count()
    completed_count = RawData.query.filter_by(status='completed').count()
    
    print(f'\n状态分布:')
    print(f'  pending: {pending_count}')
    print(f'  assigned: {assigned_count}')
    print(f'  annotated: {annotated_count}')
    print(f'  completed: {completed_count}')