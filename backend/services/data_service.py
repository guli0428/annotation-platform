from models import User, RawData, AnnotationTask, Annotation, SystemLog
from utils.db import db
from sqlalchemy import or_


class DataService:
    """
    数据服务层 - 提供数据查询、创建、更新、删除等操作
    """

    @staticmethod
    def get_data_list(keyword=None, status=None, page=1, per_page=20, last_id=None):
        """
        获取数据列表，支持游标分页和普通分页两种模式
        
        游标分页说明：
        - 适用场景：无筛选条件（keyword和status都为空）的情况下
        - 原理：使用 id > last_id 替代 OFFSET，避免大数据量下的性能问题
        - 优势：OFFSET分页在数据量大时需要扫描跳过的所有行，游标分页直接定位
        
        普通分页说明：
        - 适用场景：存在筛选条件（keyword或status）时
        - 原因：复杂筛选条件下，游标分页优势不明显，且难以实现跳页功能
        
        索引建议：
        建议在以下字段上创建索引以提升查询性能：
        - CREATE INDEX idx_rawdata_id ON raw_data(id);              -- 主键默认有索引，但显式声明便于维护
        - CREATE INDEX idx_rawdata_status ON raw_data(status);      -- 状态筛选常用
        - CREATE INDEX idx_rawdata_created_at ON raw_data(created_at); -- 时间排序常用
        
        EXPLAIN分析建议：
        查询前可执行 EXPLAIN ANALYZE 查看执行计划：
        EXPLAIN ANALYZE SELECT * FROM raw_data WHERE id > 0 ORDER BY id ASC LIMIT 20;
        理想执行计划应显示使用了索引扫描（Index Scan）而非全表扫描（Seq Scan）
        
        Args:
            keyword (str, optional): 搜索关键词，匹配标题或内容
            status (str, optional): 状态筛选
            page (int, optional): 页码，普通分页使用，默认1
            per_page (int, optional): 每页条数，默认20
            last_id (int, optional): 游标分页的起始ID，首次请求不传或传0
        
        Returns:
            dict: 包含数据列表、总数、分页信息和游标信息
        """
        query = RawData.query

        # 构建筛选条件
        has_filter = False
        if keyword:
            has_filter = True
            query = query.filter(
                or_(
                    RawData.title.ilike(f'%{keyword}%'),
                    RawData.content.ilike(f'%{keyword}%')
                )
            )

        if status:
            has_filter = True
            query = query.filter_by(status=status)

        # 统计总数（无论哪种分页方式都需要）
        total = query.count()

        # 判断使用哪种分页方式
        use_cursor_pagination = not has_filter and last_id is not None

        if use_cursor_pagination:
            # 游标分页：使用 id > last_id 替代 OFFSET
            # 按id升序排列，确保顺序稳定
            cursor_query = query.filter(RawData.id > last_id).order_by(RawData.id.asc()).limit(per_page)
            items = cursor_query.all()
            
            # 计算下一页游标（最后一条记录的id）
            next_cursor = items[-1].id if items else None
            
            return {
                # 兼容旧格式：items
                'items': [data.to_dict() for data in items],
                # 新格式：data
                'data': [data.to_dict() for data in items],
                'total': total,
                'page': page,
                'per_page': per_page,
                'next_cursor': next_cursor,
                'pages': (total + per_page - 1) // per_page if total > 0 else 0
            }
        else:
            # 普通分页：使用OFFSET分页
            # 按创建时间降序排列，最新的数据在前
            query = query.order_by(RawData.created_at.desc())
            
            pagination = query.paginate(page=page, per_page=per_page, error_out=False)
            
            # 计算下一页游标（当前页最后一条记录的id）
            next_cursor = pagination.items[-1].id if pagination.items else None
            
            return {
                'items': [data.to_dict() for data in pagination.items],
                'data': [data.to_dict() for data in pagination.items],
                'total': pagination.total,
                'page': pagination.page,
                'per_page': pagination.per_page,
                'next_cursor': next_cursor,
                'pages': pagination.pages
            }

    @staticmethod
    def get_data_by_id(data_id):
        """
        根据ID获取单条数据
        
        Args:
            data_id (int): 数据ID
        
        Returns:
            RawData: 数据对象或None
        """
        return RawData.query.get(data_id)

    @staticmethod
    def create_data(title, content, source_url=None, hash_value=None):
        """
        创建新数据
        
        Args:
            title (str): 标题
            content (str): 内容
            source_url (str, optional): 来源链接
            hash_value (str, optional): 内容哈希值，用于去重
        
        Returns:
            tuple: (新数据对象, 错误信息)
        """
        new_data = RawData(
            title=title,
            content=content,
            source_url=source_url,
            hash=hash_value,
            status='pending'
        )
        db.session.add(new_data)
        db.session.commit()
        return new_data, None

    @staticmethod
    def update_data(data_id, title=None, content=None, source_url=None, status=None):
        """
        更新数据
        
        Args:
            data_id (int): 数据ID
            title (str, optional): 新标题
            content (str, optional): 新内容
            source_url (str, optional): 新来源链接
            status (str, optional): 新状态
        
        Returns:
            tuple: (更新后的数据对象, 错误信息)
        """
        data = RawData.query.get(data_id)
        if not data:
            return None, 'Data not found'

        if title is not None:
            data.title = title
        if content is not None:
            data.content = content
        if source_url is not None:
            data.source_url = source_url
        if status is not None:
            data.status = status

        db.session.commit()
        return data, None

    @staticmethod
    def delete_data(data_id):
        """
        删除单条数据
        
        Args:
            data_id (int): 数据ID
        
        Returns:
            tuple: (是否成功, 错误信息)
        """
        data = RawData.query.get(data_id)
        if not data:
            return False, 'Data not found'

        db.session.delete(data)
        db.session.commit()
        return True, None

    @staticmethod
    def batch_delete_data(data_ids):
        """
        批量删除数据
        
        Args:
            data_ids (list): 数据ID列表
        
        Returns:
            int: 删除成功的数量
        """
        deleted_count = 0
        for data_id in data_ids:
            data = RawData.query.get(data_id)
            if data:
                db.session.delete(data)
                deleted_count += 1

        db.session.commit()
        return deleted_count

    @staticmethod
    def get_stats():
        """
        获取数据统计信息
        
        Returns:
            dict: 各状态的数据量统计
        """
        total = RawData.query.count()
        pending = RawData.query.filter_by(status='pending').count()
        assigned = RawData.query.filter_by(status='assigned').count()
        annotated = RawData.query.filter(RawData.status.in_(['annotated', 'completed'])).count()
        cleaned = RawData.query.filter_by(status='cleaned').count()

        return {
            'total': total,
            'pending': pending,
            'assigned': assigned,
            'annotated': annotated,
            'cleaned': cleaned
        }

    @staticmethod
    def get_data_by_ids(data_ids):
        """
        根据ID列表获取数据
        
        Args:
            data_ids (list): 数据ID列表
        
        Returns:
            dict: 包含数据列表和总数
        """
        if not data_ids:
            return {'items': [], 'total': 0}
        
        data_list = RawData.query.filter(RawData.id.in_(data_ids)).all()
        return {
            'items': [data.to_dict() for data in data_list],
            'total': len(data_list)
        }

    @staticmethod
    def get_next_data(user_id, task_id=None):
        """
        获取标注员的下一条待标注数据
        
        Args:
            user_id (int): 用户ID
            task_id (int, optional): 任务ID，不传则获取所有任务中的下一条
        
        Returns:
            dict or None: 待标注数据的字典，若无则返回None
        """
        query = AnnotationTask.query.filter_by(annotator_id=user_id)
        
        if task_id:
            query = query.filter_by(id=task_id)
        
        tasks = query.filter(AnnotationTask.status.in_(['assigned', 'in_progress'])).all()
        
        for task in tasks:
            data_ids = task.data_ids if isinstance(task.data_ids, list) else []
            
            if not data_ids:
                continue
            
            annotated_ids = [ann.data_id for ann in Annotation.query.filter(
                Annotation.task_id == task.id,
                Annotation.annotator_id == user_id
            ).all()]
            
            remaining_ids = [did for did in data_ids if did not in annotated_ids]
            
            if remaining_ids:
                data = RawData.query.get(remaining_ids[0])
                if data:
                    return {
                        'id': data.id,
                        'title': data.title,
                        'content': data.content,
                        'source_url': data.source_url,
                        'task_id': task.id,
                        'task_name': task.task_name,
                        'remaining_count': len(remaining_ids)
                    }
        
        return None
