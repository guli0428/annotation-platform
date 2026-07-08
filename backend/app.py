from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from config import Config
from utils.db import db

jwt = JWTManager()


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    CORS(app)
    db.init_app(app)
    jwt.init_app(app)

    from controllers.auth_controller import auth_bp
    from controllers.data_controller import data_bp
    from controllers.task_controller import task_bp
    from controllers.annotation_controller import annotation_bp
    from controllers.log_controller import log_bp
    from models import User, RawData, AnnotationTask, Annotation, SystemLog

    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(data_bp, url_prefix='/api')
    app.register_blueprint(task_bp, url_prefix='/api')
    app.register_blueprint(annotation_bp, url_prefix='/api')
    app.register_blueprint(log_bp, url_prefix='/api')

    @app.route('/')
    def index():
        return jsonify({
            'message': 'Annotation System API is running',
            'version': '1.0.0'
        }), 200

    @app.route('/health')
    def health():
        return jsonify({'status': 'healthy'}), 200

    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        return jsonify({'error': 'Token has expired'}), 401

    @jwt.invalid_token_loader
    def invalid_token_callback(error_string):
        return jsonify({'error': f'Invalid token: {error_string}'}), 422

    @jwt.unauthorized_loader
    def unauthorized_callback(error_string):
        return jsonify({'error': f'Unauthorized: {error_string}'}), 401

    @jwt.needs_fresh_token_loader
    def needs_fresh_token_callback(jwt_header, jwt_payload):
        return jsonify({'error': 'Fresh token required'}), 401

    @app.errorhandler(404)
    def not_found(error):
        return jsonify({'error': 'Not found'}), 404

    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return jsonify({'error': 'Internal server error'}), 500


    print(app.url_map)
    return app


app = create_app()


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        print('Database tables created successfully')

        from services.auth_service import AuthService
        if not AuthService.get_user_by_id(1):
            default_admin = AuthService.register_user('admin', '123456', 'admin')
            print(f'Default admin created: {default_admin[0].username if default_admin[0] else "failed"}')
        else:
            print('Default admin already exists, skipping')

        from models import RawData, Annotation, AnnotationTask, SystemLog
        print(f'\n=== Database Status ===')
        print(f'RawData: {RawData.query.count()} records')
        print(f'Annotations: {Annotation.query.count()} records')
        print(f'AnnotationTasks: {AnnotationTask.query.count()} records')
        print(f'SystemLogs: {SystemLog.query.count()} records')
        print(f'======================')

    app.run(host='0.0.0.0', port=5000, debug=True)
