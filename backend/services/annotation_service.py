from models import User, RawData, AnnotationTask, Annotation, SystemLog
from utils.db import db
from datetime import datetime


class AnnotationService:
    @staticmethod
    def create_annotation(task_id, data_id, annotator_id, label):
        task = AnnotationTask.query.get(task_id)
        if not task:
            return None, 'Task not found'

        if task.annotator_id is None:
            task.annotator_id = annotator_id
            task.status = 'assigned'
            db.session.commit()
        elif task.annotator_id != annotator_id:
            return None, 'Task not assigned to this annotator'

        if task.deadline and task.deadline < datetime.utcnow():
            return None, 'Task deadline has passed'

        existing = Annotation.query.filter_by(
            task_id=task_id,
            data_id=data_id,
            annotator_id=annotator_id
        ).first()
        if existing:
            return None, 'Annotation already exists for this data'

        data = RawData.query.get(data_id)
        if not data:
            return None, 'Data not found'

        if data_id not in task.data_ids:
            return None, 'Data not in task scope'

        new_annotation = Annotation(
            task_id=task_id,
            data_id=data_id,
            annotator_id=annotator_id,
            label=label
        )
        db.session.add(new_annotation)
        db.session.commit()
        return new_annotation, None

    @staticmethod
    def get_annotations_by_task(task_id, page=1, per_page=20):
        query = Annotation.query.filter_by(task_id=task_id).order_by(Annotation.submitted_at.desc())
        pagination = query.paginate(page=page, per_page=per_page, error_out=False)

        return {
            'items': [ann.to_dict() for ann in pagination.items],
            'total': pagination.total,
            'page': pagination.page,
            'per_page': pagination.per_page,
            'pages': pagination.pages
        }

    @staticmethod
    def get_annotations_by_user(user_id, page=1, per_page=20):
        query = Annotation.query.filter_by(annotator_id=user_id).order_by(Annotation.submitted_at.desc())
        pagination = query.paginate(page=page, per_page=per_page, error_out=False)

        return {
            'items': [ann.to_dict() for ann in pagination.items],
            'total': pagination.total,
            'page': pagination.page,
            'per_page': pagination.per_page,
            'pages': pagination.pages
        }

    @staticmethod
    def review_annotation(annotation_id, approved, quality_score=None):
        annotation = Annotation.query.get(annotation_id)
        if not annotation:
            return None, 'Annotation not found'

        task = AnnotationTask.query.get(annotation.task_id)
        if task:
            task.status = 'reviewed' if approved else 'needs_revision'

        annotation.quality_score = quality_score
        db.session.commit()
        return annotation, None

    @staticmethod
    def get_all_annotations(task_ids=None, start_date=None, end_date=None):
        query = Annotation.query

        if task_ids:
            query = query.filter(Annotation.task_id.in_(task_ids))
        if start_date:
            query = query.filter(Annotation.submitted_at >= start_date)
        if end_date:
            query = query.filter(Annotation.submitted_at <= end_date)

        return query.order_by(Annotation.submitted_at.desc()).all()

    @staticmethod
    def export_annotations(format='json', task_ids=None):
        annotations = AnnotationService.get_all_annotations(task_ids=task_ids)

        result = []
        for ann in annotations:
            ann_dict = ann.to_dict()
            task = AnnotationTask.query.get(ann.task_id)
            data = RawData.query.get(ann.data_id)
            annotator = Annotation.query.get(ann.annotator_id)

            ann_dict['task_name'] = task.task_name if task else None
            ann_dict['data_title'] = data.title if data else None
            ann_dict['annotator_name'] = annotator.username if annotator else None
            result.append(ann_dict)

        if format == 'csv':
            return AnnotationService._to_csv(result)
        return result

    @staticmethod
    def _to_csv(data):
        if not data:
            return ''

        headers = ['id', 'task_id', 'task_name', 'data_id', 'data_title',
                   'annotator_id', 'annotator_name', 'label', 'submitted_at', 'quality_score']

        csv_lines = [','.join(headers)]
        for row in data:
            line = [
                str(row.get('id', '')),
                str(row.get('task_id', '')),
                str(row.get('task_name', '')),
                str(row.get('data_id', '')),
                str(row.get('data_title', '')),
                str(row.get('annotator_id', '')),
                str(row.get('annotator_name', '')),
                str(row.get('label', '')).replace(',', ';'),
                str(row.get('submitted_at', '')),
                str(row.get('quality_score', ''))
            ]
            csv_lines.append(','.join(line))

        return '\n'.join(csv_lines)
