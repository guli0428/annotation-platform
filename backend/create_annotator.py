import sys
sys.path.insert(0, 'd:\\ide\\annotation-platform\\backend')

from app import create_app
from services.auth_service import AuthService

app = create_app()
with app.app_context():
    # 创建标注员用户
    user, error = AuthService.register_user('annotator', '123456', 'annotator')
    
    if error:
        print(f'创建用户失败: {error}')
        # 尝试查找用户
        existing_user = AuthService.get_user_by_username('annotator')
        if existing_user:
            print(f'用户已存在: ID={existing_user.id}, Username={existing_user.username}, Role={existing_user.role}')
    else:
        print(f'创建用户成功: ID={user.id}, Username={user.username}, Role={user.role}')
    
    # 验证登录
    login_user, login_error = AuthService.authenticate_user('annotator', '123456')
    if login_error:
        print(f'登录验证失败: {login_error}')
    else:
        print(f'登录验证成功: ID={login_user.id}, Username={login_user.username}')