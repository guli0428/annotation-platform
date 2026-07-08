import bcrypt
from models import User, RawData, AnnotationTask, Annotation, SystemLog
from utils.db import db


class AuthService:
    @staticmethod
    def hash_password(password):
        return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

    @staticmethod
    def verify_password(password, password_hash):
        return bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8'))

    @staticmethod
    def register_user(username, password, role='annotator', email=None):
        if User.query.filter_by(username=username).first():
            return None, 'Username already exists'

        if email and User.query.filter_by(email=email).first():
            return None, 'Email already exists'

        password_hash = AuthService.hash_password(password)
        new_user = User(
            username=username,
            email=email if email else f'{username}@example.com',
            password=password_hash,
            role=role
        )
        db.session.add(new_user)
        db.session.commit()
        return new_user, None

    @staticmethod
    def login_user(username, password):
        user = User.query.filter_by(username=username).first()
        if not user:
            return None, 'User not found'
        if not AuthService.verify_password(password, user.password):
            return None, 'Invalid password'
        return user, None

    @staticmethod
    def get_user_by_id(user_id):
        return User.query.get(user_id)

    @staticmethod
    def get_all_users():
        return User.query.all()

    @staticmethod
    def delete_user(user_id):
        user = User.query.get(user_id)
        if not user:
            return False, 'User not found'
        db.session.delete(user)
        db.session.commit()
        return True, None

    @staticmethod
    def update_user(user_id, username=None, password=None, email=None, role=None):
        user = User.query.get(user_id)
        if not user:
            return None, 'User not found'

        if username and username != user.username:
            if User.query.filter_by(username=username).first():
                return None, 'Username already exists'
            user.username = username

        if email and email != user.email:
            if User.query.filter_by(email=email).first():
                return None, 'Email already exists'
            user.email = email

        if role and role in ['admin', 'annotator']:
            user.role = role

        if password:
            user.password = AuthService.hash_password(password)

        db.session.commit()
        return user, None
