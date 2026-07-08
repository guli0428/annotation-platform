from flask import Blueprint, request, jsonify, make_response
from flask_jwt_extended import jwt_required, get_jwt_identity
from services.annotation_service import AnnotationService
from services.auth_service import AuthService
from models import User, RawData, AnnotationTask, Annotation, SystemLog
from utils.logger import log_action
import json

annotation_bp = Blueprint('annotation', __name__)


def get_current_user_info():
    user_id = int(get_jwt_identity())
    user = AuthService.get_user_by_id(user_id)
    return {'id': user_id, 'role': user.role} if user else None


@annotation_bp.route('/annotations', methods=['POST'])
@jwt_required()
def create_annotation():
    current_user = get_current_user_info()
    if not current_user or current_user['role'] != 'annotator':
        return jsonify({'error': 'Only annotators can submit annotations'}), 403

    data = request.get_json()
    task_id = data.get('task_id')
    data_id = data.get('data_id')
    label = data.get('label')

    if not task_id or not data_id or not label:
        return jsonify({'error': 'task_id, data_id and label are required'}), 400

    annotation, error = AnnotationService.create_annotation(
        task_id, data_id, current_user['id'], label
    )

    if error:
        return jsonify({'error': error}), 400

    return jsonify({
        'message': 'Annotation submitted successfully',
        'annotation': annotation.to_dict()
    }), 201


@annotation_bp.route('/annotations/task/<int:task_id>', methods=['GET'])
@jwt_required()
def get_annotations_by_task(task_id):
    current_user = get_current_user_info()
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)

    if not current_user or current_user['role'] != 'admin':
        return jsonify({'error': 'Admin access required'}), 403

    result = AnnotationService.get_annotations_by_task(task_id, page=page, per_page=per_page)

    return jsonify(result), 200


@annotation_bp.route('/annotations/<int:annotation_id>/review', methods=['PUT'])
@jwt_required()
def review_annotation(annotation_id):
    current_user = get_current_user_info()
    if not current_user or current_user['role'] != 'admin':
        return jsonify({'error': 'Admin access required'}), 403

    data = request.get_json()
    approved = data.get('approved')
    quality_score = data.get('quality_score')

    if approved is None:
        return jsonify({'error': 'approved field is required'}), 400

    annotation, error = AnnotationService.review_annotation(
        annotation_id, approved, quality_score
    )

    if error:
        return jsonify({'error': error}), 404

    action_type = '审核通过' if approved else '审核驳回'
    log_action(current_user['id'], action_type, f'标注ID: {annotation_id}, 质量分数: {quality_score}')

    return jsonify({
        'message': 'Annotation reviewed successfully',
        'annotation': annotation.to_dict()
    }), 200


@annotation_bp.route('/annotations/my', methods=['GET'])
@jwt_required()
def get_my_annotations():
    current_user = get_current_user_info()
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)

    result = AnnotationService.get_annotations_by_user(
        current_user['id'], page=page, per_page=per_page
    )

    return jsonify(result), 200


@annotation_bp.route('/annotations/export', methods=['GET'])
@jwt_required()
def export_annotations():
    current_user = get_current_user_info()
    if not current_user or current_user['role'] != 'admin':
        return jsonify({'error': 'Admin access required'}), 403

    format_type = request.args.get('format', 'json')
    task_ids_str = request.args.get('task_ids', '')

    task_ids = []
    if task_ids_str:
        try:
            task_ids = [int(tid.strip()) for tid in task_ids_str.split(',')]
        except ValueError:
            return jsonify({'error': 'Invalid task_ids format'}), 400

    if format_type not in ['json', 'csv']:
        return jsonify({'error': 'Format must be json or csv'}), 400

    result = AnnotationService.export_annotations(format=format_type, task_ids=task_ids if task_ids else None)

    if format_type == 'csv':
        response = make_response(result)
        response.headers['Content-Type'] = 'text/csv'
        response.headers['Content-Disposition'] = 'attachment; filename=annotations.csv'
        return response

    return jsonify({
        'total': len(result),
        'annotations': result
    }), 200


@annotation_bp.route('/annotations/batch-submit', methods=['POST'])
@jwt_required()
def batch_submit_annotations():
    current_user = get_current_user_info()
    if not current_user or current_user['role'] != 'annotator':
        return jsonify({'error': 'Only annotators can submit annotations'}), 403

    data = request.get_json()
    task_id = data.get('task_id')
    annotations = data.get('annotations', [])

    if not task_id or not annotations:
        return jsonify({'error': 'task_id and annotations are required'}), 400

    success_count = 0
    errors = []

    for annotation_data in annotations:
        data_id = annotation_data.get('data_id')
        category = annotation_data.get('category')
        
        if not data_id or not category:
            errors.append(f'Missing required fields for data_id {data_id}')
            continue

        annotation, error = AnnotationService.create_annotation(
            task_id, data_id, current_user['id'], annotation_data
        )

        if error:
            errors.append(f'Failed to annotate data_id {data_id}: {error}')
        else:
            success_count += 1

    return jsonify({
        'message': f'Successfully submitted {success_count} annotations',
        'success_count': success_count,
        'errors': errors
    }), 200


@annotation_bp.route('/annotations/submit', methods=['POST'])
@jwt_required()
def submit_annotation():
    current_user = get_current_user_info()
    if not current_user or current_user['role'] != 'annotator':
        return jsonify({'error': 'Only annotators can submit annotations'}), 403

    data = request.get_json()
    task_id = data.get('task_id')
    data_id = data.get('data_id')
    label = data.get('label')

    if not task_id or not data_id or not label:
        return jsonify({'error': 'task_id, data_id and label are required'}), 400

    annotation, error = AnnotationService.create_annotation(
        task_id, data_id, current_user['id'], label
    )

    if error:
        return jsonify({'error': error}), 400

    return jsonify({
        'message': 'Annotation submitted successfully',
        'annotation': annotation.to_dict()
    }), 201


@annotation_bp.route('/annotations/consistency', methods=['GET'])
@jwt_required()
def get_consistency():
    current_user = get_current_user_info()
    if not current_user or current_user['role'] != 'admin':
        return jsonify({'error': 'Admin access required'}), 403

    task_id = request.args.get('task_id', type=int)
    if not task_id:
        return jsonify({'error': 'task_id is required'}), 400

    approved_annotations = Annotation.query.filter(
        Annotation.task_id == task_id,
        Annotation.quality_score.isnot(None)
    ).all()

    if not approved_annotations:
        return jsonify({
            'task_id': task_id,
            'total_items': 0,
            'consistent_items': 0,
            'consistency_rate': 0.0,
            'has_duplicate': False,
            'annotator_stats': []
        }), 200

    annotations_by_data = {}
    for ann in approved_annotations:
        if ann.data_id not in annotations_by_data:
            annotations_by_data[ann.data_id] = []
        annotations_by_data[ann.data_id].append(ann)

    multi_annotated_data = {k: v for k, v in annotations_by_data.items() if len(v) >= 2}

    if not multi_annotated_data:
        return jsonify({
            'task_id': task_id,
            'total_items': len(approved_annotations),
            'consistent_items': 0,
            'consistency_rate': 0.0,
            'has_duplicate': False,
            'annotator_stats': []
        }), 200

    def serialize_label(label):
        if isinstance(label, dict):
            return json.dumps(label, sort_keys=True, ensure_ascii=False)
        return str(label)

    consistent_count = 0
    total_multi_count = len(multi_annotated_data)

    for data_id, anns in multi_annotated_data.items():
        label_counts = {}
        for ann in anns:
            serialized_label = serialize_label(ann.label)
            label_counts[serialized_label] = label_counts.get(serialized_label, 0) + 1

        max_count = max(label_counts.values())
        if max_count == len(anns):
            consistent_count += 1

    consistency_rate = (consistent_count / total_multi_count) * 100

    annotator_scores = {}
    for data_id, anns in multi_annotated_data.items():
        label_counts = {}
        for ann in anns:
            serialized_label = serialize_label(ann.label)
            label_counts[serialized_label] = label_counts.get(serialized_label, 0) + 1

        max_count = max(label_counts.values())
        majority_labels = [k for k, v in label_counts.items() if v == max_count]

        for ann in anns:
            ann_label = serialize_label(ann.label)
            annotator_id = ann.annotator_id

            if annotator_id not in annotator_scores:
                annotator_scores[annotator_id] = {'correct': 0, 'total': 0}

            annotator_scores[annotator_id]['total'] += 1
            if ann_label in majority_labels:
                annotator_scores[annotator_id]['correct'] += 1

    annotator_stats = []
    for annotator_id, scores in annotator_scores.items():
        user = User.query.get(annotator_id)
        accuracy = (scores['correct'] / scores['total']) * 100 if scores['total'] > 0 else 0.0
        annotator_stats.append({
            'annotator_id': annotator_id,
            'username': user.username if user else '未知',
            'accuracy': round(accuracy, 1),
            'total': scores['total']
        })

    annotator_stats.sort(key=lambda x: x['accuracy'], reverse=True)

    return jsonify({
        'task_id': task_id,
        'total_items': len(approved_annotations),
        'consistent_items': consistent_count,
        'consistency_rate': round(consistency_rate, 1),
        'has_duplicate': True,
        'annotator_stats': annotator_stats
    }), 200
