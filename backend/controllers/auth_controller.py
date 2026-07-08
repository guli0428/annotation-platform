from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from services.auth_service import AuthService
from models import User, RawData, AnnotationTask, Annotation, SystemLog
from utils.logger import log_action

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    email = data.get('email')
    role = data.get('role', 'annotator')

    if not username or not password:
        return jsonify({'error': 'Username and password are required'}), 400

    if role not in ['admin', 'annotator']:
        return jsonify({'error': 'Invalid role. Must be admin or annotator'}), 400

    user, error = AuthService.register_user(username, password, role, email)
    if error:
        return jsonify({'error': error}), 400

    log_action(user.id, '用户注册', f'用户名: {username}, 邮箱: {email or ""}, 角色: {role}')

    return jsonify({
        'message': 'User registered successfully',
        'user': user.to_dict()
    }), 201


@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({'error': 'Username and password are required'}), 400

    user, error = AuthService.login_user(username, password)
    if error:
        return jsonify({'error': error}), 401

    access_token = create_access_token(identity=str(user.id))

    log_action(user.id, '用户登录', f'用户名: {username}, 角色: {user.role}')

    return jsonify({
        'access_token': access_token,
        'user': user.to_dict()
    }), 200


@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def get_current_user():
    user_id = int(get_jwt_identity())

    user = AuthService.get_user_by_id(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404

    return jsonify(user.to_dict()), 200


@auth_bp.route('/users', methods=['GET'])
@jwt_required()
def get_users():
    user_id = int(get_jwt_identity())
    current_user = AuthService.get_user_by_id(user_id)
    if not current_user or current_user.role != 'admin':
        return jsonify({'error': 'Permission denied'}), 403

    users = AuthService.get_all_users()
    return jsonify([user.to_dict() for user in users]), 200


@auth_bp.route('/users/<int:user_id>', methods=['PUT'])
@jwt_required()
def update_user(user_id):
    current_user_id = int(get_jwt_identity())
    current_user = AuthService.get_user_by_id(current_user_id)
    if not current_user or current_user.role != 'admin':
        return jsonify({'error': 'Permission denied'}), 403

    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    email = data.get('email')
    role = data.get('role')

    user, error = AuthService.update_user(user_id, username, password, email, role)
    if error:
        return jsonify({'error': error}), 400

    log_action(current_user_id, '更新用户', f'更新用户ID: {user_id}, 用户名: {username or ""}, 邮箱: {email or ""}, 角色: {role or ""}')

    return jsonify({
        'message': 'User updated successfully',
        'user': user.to_dict()
    }), 200


@auth_bp.route('/users/<int:user_id>', methods=['DELETE'])
@jwt_required()
def delete_user(user_id):
    current_user_id = int(get_jwt_identity())
    current_user = AuthService.get_user_by_id(current_user_id)
    if not current_user or current_user.role != 'admin':
        return jsonify({'error': 'Permission denied'}), 403

    success, error = AuthService.delete_user(user_id)
    if not success:
        return jsonify({'error': error}), 404

    log_action(current_user_id, '删除用户', f'删除用户ID: {user_id}')

    return jsonify({'message': 'User deleted successfully'}), 200
