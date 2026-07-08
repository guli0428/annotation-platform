from models import User, RawData, AnnotationTask, Annotation, SystemLog
from utils.db import db
from datetime import datetime


class TaskService:
    @staticmethod
    def create_task(task_name, data_ids, annotator_id=None, deadline=None):
        if annotator_id:
            annotator = User.query.get(annotator_id)
            if not annotator:
                return None, 'Annotator not found'
            if annotator.role != 'annotator':
                return None, 'User is not an annotator'

        new_task = AnnotationTask(
            task_name=task_name,
            data_ids=data_ids,
            annotator_id=annotator_id,
            deadline=deadline,
            status='pending' if not annotator_id else 'assigned'
        )
        db.session.add(new_task)
        db.session.commit()
        return new_task, None

    @staticmethod
    def get_task_list(page=1, per_page=20, status=None, annotator_id=None):
        query = AnnotationTask.query

        if status:
            query = query.filter_by(status=status)
        if annotator_id:
            query = query.filter_by(annotator_id=annotator_id)

        query = query.order_by(AnnotationTask.created_at.desc())

        pagination = query.paginate(page=page, per_page=per_page, error_out=False)

        return {
            'items': [task.to_dict() for task in pagination.items],
            'total': pagination.total,
            'page': pagination.page,
            'per_page': pagination.per_page,
            'pages': pagination.pages
        }

    @staticmethod
    def get_task_by_id(task_id):
        task = AnnotationTask.query.get(task_id)
        if not task:
            return None, 'Task not found'
        return task, None

    @staticmethod
    def get_available_tasks(page=1, per_page=20):
        query = AnnotationTask.query.filter(
            AnnotationTask.annotator_id.is_(None),
            AnnotationTask.status == 'pending'
        ).order_by(AnnotationTask.created_at.desc())

        pagination = query.paginate(page=page, per_page=per_page, error_out=False)

        return {
            'items': [task.to_dict() for task in pagination.items],
            'total': pagination.total,
            'page': pagination.page,
            'per_page': pagination.per_page,
            'pages': pagination.pages
        }

    @staticmethod
    def claim_task(task_id, user_id):
        task = AnnotationTask.query.get(task_id)
        if not task:
            return None, 'Task not found'

        if task.annotator_id:
            return None, 'Task already claimed'

        if task.status != 'pending':
            return None, 'Task is not available'

        user = User.query.get(user_id)
        if not user:
            return None, 'User not found'

        if user.role != 'annotator':
            return None, 'Only annotators can claim tasks'

        task.annotator_id = user_id
        task.status = 'assigned'
        db.session.commit()
        return task, None

    @staticmethod
    def update_task(task_id, task_name=None, data_ids=None, annotator_id=None, deadline=None, status=None):
        task = AnnotationTask.query.get(task_id)
        if not task:
            return None, 'Task not found'

        if task_name is not None:
            task.task_name = task_name
        if data_ids is not None:
            task.data_ids = data_ids
        if deadline is not None:
            task.deadline = deadline
        if status is not None:
            task.status = status
        if annotator_id is not None:
            if annotator_id:
                annotator = User.query.get(annotator_id)
                if not annotator:
                    return None, 'Annotator not found'
                if annotator.role != 'annotator':
                    return None, 'User is not an annotator'
            task.annotator_id = annotator_id

        db.session.commit()
        return task, None

    @staticmethod
    def delete_task(task_id):
        task = AnnotationTask.query.get(task_id)
        if not task:
            return False, 'Task not found'

        db.session.delete(task)
        db.session.commit()
        return True, None

    @staticmethod
    def get_all_tasks(page=1, per_page=20, status=None):
        query = AnnotationTask.query

        if status:
            query = query.filter_by(status=status)

        query = query.order_by(AnnotationTask.created_at.desc())

        pagination = query.paginate(page=page, per_page=per_page, error_out=False)

        return {
            'items': [task.to_dict() for task in pagination.items],
            'total': pagination.total,
            'page': pagination.page,
            'per_page': pagination.per_page,
            'pages': pagination.pages
        }

    @staticmethod
    def get_annotator_tasks(annotator_id, page=1, per_page=20, status=None):
        query = AnnotationTask.query.filter_by(annotator_id=annotator_id)

        if status:
            query = query.filter_by(status=status)

        query = query.order_by(AnnotationTask.created_at.desc())

        pagination = query.paginate(page=page, per_page=per_page, error_out=False)

        return {
            'items': [task.to_dict() for task in pagination.items],
            'total': pagination.total,
            'page': pagination.page,
            'per_page': pagination.per_page,
            'pages': pagination.pages
        }
