from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from services.task_service import TaskService
from services.auth_service import AuthService
from models import User, RawData, AnnotationTask, Annotation, SystemLog
from utils.logger import log_action

task_bp = Blueprint('task', __name__)


def get_current_user_role():
    user_id = int(get_jwt_identity())
    user = AuthService.get_user_by_id(user_id)
    return user.role if user else None


def get_current_user_id():
    return int(get_jwt_identity())


@task_bp.route('/tasks', methods=['GET'])
@jwt_required()
def get_tasks():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    status = request.args.get('status')

    role = get_current_user_role()
    if role == 'admin':
        result = TaskService.get_all_tasks(page=page, per_page=per_page, status=status)
    elif role == 'annotator':
        result = TaskService.get_annotator_tasks(get_current_user_id(), page=page, per_page=per_page)
    else:
        return jsonify({'error': 'Permission denied'}), 403

    return jsonify(result), 200


@task_bp.route('/tasks', methods=['POST'])
@jwt_required()
def create_task():
    if get_current_user_role() != 'admin':
        return jsonify({'error': 'Admin access required'}), 403

    data = request.get_json()
    name = data.get('name')
    description = data.get('description', '')
    data_count = data.get('data_count', 50)
    duplicate_count = data.get('duplicate_count', 1)

    if not name:
        return jsonify({'error': 'Task name is required'}), 400

    task, error = TaskService.create_task(name, description, data_count, duplicate_count)
    if error:
        return jsonify({'error': error}), 400

    log_action(get_current_user_id(), '创建任务', f'任务名称: {name}, 数据量: {data_count}')

    return jsonify({
        'message': 'Task created successfully',
        'task': task.to_dict()
    }), 201


@task_bp.route('/tasks/<int:task_id>', methods=['GET'])
@jwt_required()
def get_task(task_id):
    task = TaskService.get_task_by_id(task_id)
    if not task:
        return jsonify({'error': 'Task not found'}), 404

    return jsonify(task.to_dict()), 200


@task_bp.route('/tasks/<int:task_id>', methods=['PUT'])
@jwt_required()
def update_task(task_id):
    if get_current_user_role() != 'admin':
        return jsonify({'error': 'Admin access required'}), 403

    data = request.get_json()
    name = data.get('name')
    description = data.get('description')
    status = data.get('status')

    task, error = TaskService.update_task(task_id, name, description, status)
    if error:
        return jsonify({'error': error}), 404

    log_action(get_current_user_id(), '更新任务', f'任务ID: {task_id}, 名称: {name}, 状态: {status}')

    return jsonify({
        'message': 'Task updated successfully',
        'task': task.to_dict()
    }), 200


@task_bp.route('/tasks/<int:task_id>', methods=['DELETE'])
@jwt_required()
def delete_task(task_id):
    if get_current_user_role() != 'admin':
        return jsonify({'error': 'Admin access required'}), 403

    success, error = TaskService.delete_task(task_id)
    if not success:
        return jsonify({'error': error}), 404

    log_action(get_current_user_id(), '删除任务', f'任务ID: {task_id}')

    return jsonify({'message': 'Task deleted successfully'}), 200


@task_bp.route('/tasks/<int:task_id>/claim', methods=['POST'])
@jwt_required()
def claim_task(task_id):
    if get_current_user_role() != 'annotator':
        return jsonify({'error': 'Only annotators can claim tasks'}), 403

    user_id = get_current_user_id()
    success, error = TaskService.claim_task(task_id, user_id)
    if not success:
        return jsonify({'error': error}), 400

    log_action(user_id, '领取任务', f'任务ID: {task_id}')

    return jsonify({'message': 'Task claimed successfully'}), 200


@task_bp.route('/tasks/<int:task_id>/stats', methods=['GET'])
@jwt_required()
def get_task_stats(task_id):
    task = TaskService.get_task_by_id(task_id)
    if not task:
        return jsonify({'error': 'Task not found'}), 404

    stats = TaskService.get_task_stats(task_id)
    return jsonify(stats), 200


@task_bp.route('/tasks/my', methods=['GET'])
@jwt_required()
def get_my_tasks():
    user_id = get_current_user_id()
    role = get_current_user_role()
    
    if role != 'annotator':
        return jsonify({'error': 'Only annotators can access this endpoint'}), 403
    
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    status = request.args.get('status')
    
    result = TaskService.get_annotator_tasks(user_id, page=page, per_page=per_page, status=status)
    return jsonify(result), 200


@task_bp.route('/tasks/<int:task_id>/start', methods=['PUT'])
@jwt_required()
def start_task(task_id):
    user_id = get_current_user_id()
    role = get_current_user_role()
    
    if role != 'annotator':
        return jsonify({'error': 'Only annotators can start tasks'}), 403
    
    task, error = TaskService.get_task_by_id(task_id)
    if error:
        return jsonify({'error': 'Task not found'}), 404
    
    if task.annotator_id != user_id:
        return jsonify({'error': 'This task is not assigned to you'}), 403
    
    if task.status == 'completed':
        return jsonify({'error': 'Task already completed'}), 400
    
    task, error = TaskService.update_task(task_id, status='in_progress')
    if error:
        return jsonify({'error': error}), 400
    
    log_action(user_id, '开始任务', f'任务ID: {task_id}')
    
    return jsonify({
        'message': 'Task started successfully',
        'task': task.to_dict()
    }), 200


@task_bp.route('/tasks/batch-data', methods=['GET'])
@jwt_required()
def get_batch_data():
    user_id = get_current_user_id()
    role = get_current_user_role()
    
    if role != 'annotator':
        return jsonify({'error': 'Only annotators can access this endpoint'}), 403
    
    task_id = request.args.get('task_id', type=int)
    batch_size = request.args.get('batch_size', 10, type=int)
    
    if not task_id:
        return jsonify({'error': 'task_id is required'}), 400
    
    task, error = TaskService.get_task_by_id(task_id)
    if error:
        return jsonify({'error': 'Task not found'}), 404
    
    if task.annotator_id != user_id:
        return jsonify({'error': 'This task is not assigned to you'}), 403
    
    data_ids = task.data_ids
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
    
    annotated_ids = [ann.data_id for ann in Annotation.query.filter(
        Annotation.task_id == task_id,
        Annotation.annotator_id == user_id
    ).all()]
    
    remaining_ids = [did for did in data_ids if did not in annotated_ids]
    
    batch_ids = remaining_ids[:batch_size]
    
    from services.data_service import DataService
    batch_data = DataService.get_data_by_ids(batch_ids)
    
    return jsonify({
        'items': batch_data.get('items', []),
        'total': len(data_ids),
        'remaining': len(remaining_ids),
        'batch_size': len(batch_ids)
    }), 200


@task_bp.route('/tasks/stats', methods=['GET'])
@jwt_required()
def get_all_task_stats():
    stats = TaskService.get_all_task_stats()
    return jsonify(stats), 200
