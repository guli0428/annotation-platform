from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import User, RawData, AnnotationTask, Annotation, SystemLog
from services.auth_service import AuthService
from datetime import datetime

log_bp = Blueprint('log', __name__)


def get_current_user_role():
    user_id = int(get_jwt_identity())
    user = AuthService.get_user_by_id(user_id)
    return user.role if user else None


@log_bp.route('/logs', methods=['GET'])
@jwt_required()
def get_logs():
    """
    获取系统操作日志（管理员可见）
    
    参数：
        page (int, optional): 页码，默认1
        per_page (int, optional): 每页条数，默认20
        user_id (int, optional): 按用户ID筛选
        action (str, optional): 按操作类型筛选
        start_time (str, optional): 开始时间（ISO格式）
        end_time (str, optional): 结束时间（ISO格式）
    
    返回格式：
        {
            "items": [...],
            "total": 总记录数,
            "page": 当前页码,
            "per_page": 每页条数
        }
    """
    if get_current_user_role() != 'admin':
        return jsonify({'error': 'Admin access required'}), 403

    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    # 筛选参数
    user_id = request.args.get('user_id', type=int)
    action = request.args.get('action')
    start_time_str = request.args.get('start_time')
    end_time_str = request.args.get('end_time')

    query = SystemLog.query.order_by(SystemLog.timestamp.desc())

    if user_id:
        query = query.filter(SystemLog.user_id == user_id)
    
    if action:
        query = query.filter(SystemLog.action == action)
    
    if start_time_str:
        try:
            start_time = datetime.fromisoformat(start_time_str.replace('Z', '+00:00'))
            query = query.filter(SystemLog.timestamp >= start_time)
        except ValueError:
            return jsonify({'error': 'Invalid start_time format'}), 400
    
    if end_time_str:
        try:
            end_time = datetime.fromisoformat(end_time_str.replace('Z', '+00:00'))
            query = query.filter(SystemLog.timestamp <= end_time)
        except ValueError:
            return jsonify({'error': 'Invalid end_time format'}), 400

    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    logs = []
    for log in pagination.items:
        log_dict = log.to_dict()
        # 添加用户名
        if log.user:
            log_dict['username'] = log.user.username
        else:
            log_dict['username'] = '匿名'
        logs.append(log_dict)

    return jsonify({
        'items': logs,
        'total': pagination.total,
        'page': pagination.page,
        'per_page': pagination.per_page
    }), 200


@log_bp.route('/logs/actions', methods=['GET'])
@jwt_required()
def get_log_actions():
    """
    获取所有操作类型列表（用于前端筛选下拉框）
    
    返回格式：
        ["用户登录", "用户注册", "新增数据", ...]
    """
    if get_current_user_role() != 'admin':
        return jsonify({'error': 'Admin access required'}), 403

    actions = SystemLog.query.with_entities(SystemLog.action).distinct().all()
    action_list = [action[0] for action in actions]
    
    return jsonify(action_list), 200
