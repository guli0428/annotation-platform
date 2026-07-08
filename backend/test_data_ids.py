import sys
sys.path.insert(0, 'd:\\ide\\annotation-platform\\backend')

from app import create_app
from models import AnnotationTask

app = create_app()
with app.app_context():
    task = AnnotationTask.query.first()
    print('data_ids type:', type(task.data_ids))
    print('data_ids:', repr(task.data_ids))
    print('to_dict:', task.to_dict())