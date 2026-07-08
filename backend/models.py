from utils.db import db
from datetime import datetime


class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='annotator')
    status = db.Column(db.String(20), nullable=False, default='active')
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    tasks = db.relationship('AnnotationTask', back_populates='annotator', lazy='dynamic')
    annotations = db.relationship('Annotation', back_populates='annotator', lazy='dynamic')
    logs = db.relationship('SystemLog', back_populates='user', lazy='dynamic')

    def __repr__(self):
        return f'<User {self.username}>'

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'role': self.role,
            'status': self.status,
            'created_at': self.created_at.isoformat()
        }


class RawData(db.Model):
    __tablename__ = 'raw_data'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    title = db.Column(db.String(255), nullable=False)
    content = db.Column(db.Text, nullable=False)
    source_url = db.Column(db.String(500))
    published_at = db.Column(db.String(100), nullable=True)
    hash = db.Column(db.String(64), unique=True, nullable=False)
    status = db.Column(db.String(20), nullable=False, default='pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    annotations = db.relationship('Annotation', back_populates='data', lazy='dynamic')

    def __repr__(self):
        return f'<RawData {self.title}>'

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'content': self.content,
            'source_url': self.source_url,
            'published_at': self.published_at,
            'hash': self.hash,
            'status': self.status,
            'created_at': self.created_at.isoformat()
        }


class AnnotationTask(db.Model):
    __tablename__ = 'annotation_tasks'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    task_name = db.Column(db.String(255), nullable=False)
    data_ids = db.Column(db.JSON, nullable=False)
    annotator_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    deadline = db.Column(db.DateTime, nullable=True)
    status = db.Column(db.String(20), nullable=False, default='pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    annotator = db.relationship('User', back_populates='tasks')
    annotations = db.relationship('Annotation', back_populates='task', lazy='dynamic')

    def __repr__(self):
        return f'<AnnotationTask {self.task_name}>'

    def to_dict(self):
        data_ids = self.data_ids
        if isinstance(data_ids, str):
            if data_ids.strip():
                try:
                    import json
                    data_ids = json.loads(data_ids)
                except:
                    data_ids = [int(x) for x in data_ids.split() if x.strip().isdigit()]
            else:
                data_ids = []
        elif not isinstance(data_ids, list):
            data_ids = []
        
        return {
            'id': self.id,
            'task_name': self.task_name,
            'data_ids': data_ids,
            'annotator_id': self.annotator_id,
            'deadline': self.deadline.isoformat() if self.deadline else None,
            'status': self.status,
            'created_at': self.created_at.isoformat()
        }


class Annotation(db.Model):
    __tablename__ = 'annotations'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    task_id = db.Column(db.Integer, db.ForeignKey('annotation_tasks.id'), nullable=False)
    data_id = db.Column(db.Integer, db.ForeignKey('raw_data.id'), nullable=False)
    annotator_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    label = db.Column(db.JSON, nullable=False)
    submitted_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    quality_score = db.Column(db.Float, nullable=True)

    task = db.relationship('AnnotationTask', back_populates='annotations')
    data = db.relationship('RawData', back_populates='annotations')
    annotator = db.relationship('User', back_populates='annotations')

    def __repr__(self):
        return f'<Annotation {self.id} - Task {self.task_id}>'

    def to_dict(self):
        return {
            'id': self.id,
            'task_id': self.task_id,
            'data_id': self.data_id,
            'annotator_id': self.annotator_id,
            'label': self.label,
            'submitted_at': self.submitted_at.isoformat(),
            'quality_score': self.quality_score
        }


class SystemLog(db.Model):
    __tablename__ = 'system_logs'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    action = db.Column(db.String(255), nullable=False)
    details = db.Column(db.Text, nullable=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    user = db.relationship('User', back_populates='logs')

    def __repr__(self):
        return f'<SystemLog {self.action}>'

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'action': self.action,
            'details': self.details,
            'timestamp': self.timestamp.isoformat()
        }
