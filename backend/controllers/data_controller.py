from flask import Blueprint, request, jsonify, make_response
from flask_jwt_extended import jwt_required, get_jwt_identity
from services.data_service import DataService
from services.auth_service import AuthService
from models import User, RawData, AnnotationTask, Annotation, SystemLog
from sqlalchemy import or_
from utils.db import db  # ← 加这行
import csv
import json
import hashlib
import io
from datetime import datetime
from utils.logger import log_action

data_bp = Blueprint('data', __name__, url_prefix='/data')


def get_current_user_role():
    user_id = int(get_jwt_identity())
    user = AuthService.get_user_by_id(user_id)
    return user.role if user else None


def get_current_user_id():
    return int(get_jwt_identity())


@data_bp.route('/data', methods=['GET'])
@jwt_required()
def get_data_list():
    if get_current_user_role() != 'admin':
        return jsonify({'error': 'Admin access required'}), 403

    keyword = request.args.get('keyword', '')
    status = request.args.get('status')
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    last_id_param = request.args.get('last_id')
    last_id = int(last_id_param) if last_id_param else None

    result = DataService.get_data_list(
        keyword=keyword, 
        status=status, 
        page=page, 
        per_page=per_page,
        last_id=last_id
    )

    return jsonify(result), 200


@data_bp.route('/data', methods=['POST'])
@jwt_required()
def create_data():
    if get_current_user_role() != 'admin':
        return jsonify({'error': 'Admin access required'}), 403

    data = request.get_json()
    title = data.get('title')
    content = data.get('content')
    source_url = data.get('source_url')
    hash_value = data.get('hash')

    if not title or not content:
        return jsonify({'error': 'Title and content are required'}), 400

    data_obj, error = DataService.create_data(title, content, source_url, hash_value)
    if error:
        return jsonify({'error': error}), 400

    log_action(get_current_user_id(), '新增数据', f'数据ID: {data_obj.id}, 标题: {title}')

    return jsonify({
        'message': 'Data created successfully',
        'data': data_obj.to_dict()
    }), 201


@data_bp.route('/data/<int:data_id>', methods=['PUT'])
@jwt_required()
def update_data(data_id):
    if get_current_user_role() != 'admin':
        return jsonify({'error': 'Admin access required'}), 403

    data = request.get_json()

    data_obj, error = DataService.update_data(
        data_id,
        title=data.get('title'),
        content=data.get('content'),
        source_url=data.get('source_url'),
        status=data.get('status')
    )

    if error:
        return jsonify({'error': error}), 404

    log_action(get_current_user_id(), '编辑数据', f'数据ID: {data_id}')

    return jsonify({
        'message': 'Data updated successfully',
        'data': data_obj.to_dict()
    }), 200


@data_bp.route('/data/<int:data_id>', methods=['DELETE'])
@jwt_required()
def delete_data(data_id):
    if get_current_user_role() != 'admin':
        return jsonify({'error': 'Admin access required'}), 403

    success, error = DataService.delete_data(data_id)

    if error:
        return jsonify({'error': error}), 404

    log_action(get_current_user_id(), '删除数据', f'数据ID: {data_id}')

    return jsonify({'message': 'Data deleted successfully'}), 200


@data_bp.route('/data/batch', methods=['DELETE'])
@jwt_required()
def batch_delete_data():
    if get_current_user_role() != 'admin':
        return jsonify({'error': 'Admin access required'}), 403

    data = request.get_json()
    data_ids = data.get('ids', [])

    if not data_ids or not isinstance(data_ids, list):
        return jsonify({'error': 'IDs list is required'}), 400

    deleted_count = DataService.batch_delete_data(data_ids)

    log_action(get_current_user_id(), '批量删除数据', f'删除数量: {deleted_count}, ID列表: {data_ids}')

    return jsonify({
        'message': f'{deleted_count} data deleted successfully',
        'deleted_count': deleted_count
    }), 200


@data_bp.route('/data/stats', methods=['GET'])
@jwt_required()
def get_stats():
    if get_current_user_role() != 'admin':
        return jsonify({'error': 'Admin access required'}), 403

    stats = DataService.get_stats()

    return jsonify(stats), 200


@data_bp.route('/data/export', methods=['GET'])
@jwt_required()
def export_data():
    if get_current_user_role() != 'admin':
        return jsonify({'error': 'Admin access required'}), 403

    keyword = request.args.get('keyword', '')
    status = request.args.get('status')
    limit = request.args.get('limit', 10000, type=int)
    
    if limit > 10000:
        limit = 10000

    query = RawData.query

    if keyword:
        query = query.filter(
            or_(
                RawData.title.ilike(f'%{keyword}%'),
                RawData.content.ilike(f'%{keyword}%')
            )
        )

    if status:
        query = query.filter_by(status=status)

    query = query.order_by(RawData.created_at.desc())
    
    data_list = query.limit(limit).all()

    output = io.StringIO()
    output.write('\ufeff')
    
    writer = csv.writer(output)
    writer.writerow(['ID', '标题', '内容', '来源链接', '状态', '创建时间'])

    status_mapping = {
        'pending': '待处理',
        'assigned': '已分配',
        'annotated': '已标注',
        'cleaned': '已清洗',
        'completed': '已完成'
    }

    for data in data_list:
        writer.writerow([
            data.id,
            data.title,
            data.content,
            data.source_url or '',
            status_mapping.get(data.status, data.status),
            data.created_at.strftime('%Y-%m-%d %H:%M:%S') if data.created_at else ''
        ])

    log_action(get_current_user_id(), '导出数据', f'关键词: {keyword}, 状态: {status}, 数量: {len(data_list)}')

    response = make_response(output.getvalue())
    response.headers['Content-Type'] = 'text/csv; charset=utf-8'
    response.headers['Content-Disposition'] = 'attachment; filename=data_export.csv'
    response.headers['X-Filename'] = 'data_export.csv'

    return response


@data_bp.route('/data/next', methods=['GET'])
@jwt_required()
def get_next_data():
    user_id = get_current_user_id()
    role = get_current_user_role()
    
    if role != 'annotator':
        return jsonify({'error': 'Only annotators can access this endpoint'}), 403
    
    task_id = request.args.get('task_id', type=int)
    
    result = DataService.get_next_data(user_id, task_id=task_id)
    
    if result:
        return jsonify(result), 200
    else:
        return jsonify(None), 200


@data_bp.route('/data/import', methods=['POST'])
@jwt_required()
def import_data():
    if get_current_user_role() != 'admin':
        return jsonify({'error': 'Admin access required'}), 403

    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    filename = file.filename.lower()
    if not (filename.endswith('.csv') or filename.endswith('.json')):
        return jsonify({'error': 'Only CSV and JSON files are supported'}), 400

    cn_to_en = {
        '标题': 'title',
        '内容': 'content',
        '来源链接': 'source_url',
        'source': 'source_url',
        'url': 'source_url'
    }

    try:
        data_list = []
        
        if filename.endswith('.csv'):
            file_content = file.stream.read().decode('utf-8-sig')
            file_content = file_content.replace('\ufeff', '')
            csv_reader = csv.DictReader(io.StringIO(file_content))
            for row in csv_reader:
                mapped_row = {cn_to_en.get(k, k): v for k, v in row.items()}
                data_list.append(mapped_row)
        else:
            json_data = json.load(file.stream)
            if isinstance(json_data, list):
                data_list = json_data
            elif isinstance(json_data, dict) and 'data' in json_data:
                data_list = json_data['data']
            else:
                return jsonify({'error': 'JSON file must contain a list of objects or have a "data" key'}), 400

        inserted_count = 0
        skipped_count = 0
        errors = []

        for item in data_list:
            title = item.get('title', item.get('name', item.get('topic', '')))
            content = item.get('content', item.get('text', item.get('description', '')))
            source_url = item.get('source_url', item.get('url', item.get('source', '')))
            
            if not title or not content:
                skipped_count += 1
                continue

            hash_value = hashlib.md5(f'{title}{content}'.encode()).hexdigest()
            
            try:
                new_data, error = DataService.create_data(
                    title=title,
                    content=content,
                    source_url=source_url if source_url else None,
                    hash_value=hash_value
                )
                if error:
                    skipped_count += 1
                else:
                    inserted_count += 1
            except Exception as e:
                skipped_count += 1
                errors.append(str(e))

        log_action(get_current_user_id(), '导入数据', f'文件: {file.filename}, 成功导入: {inserted_count}, 跳过: {skipped_count}')

        return jsonify({
            'message': f'Successfully imported {inserted_count} records',
            'inserted_count': inserted_count,
            'skipped_count': skipped_count,
            'errors': errors
        }), 200

    except Exception as e:
        return jsonify({'error': f'Failed to parse file: {str(e)}'}), 400
@data_bp.route('/quality/stats', methods=['GET'])
@jwt_required()
def get_quality_stats():
    """获取数据质量统计（真实数据）"""
    from sqlalchemy import func
    from datetime import datetime, timedelta
    
    # 1. 总数据量
    total = RawData.query.count()
    
    # 2. 各状态数据量
    pending = RawData.query.filter_by(status='pending').count()
    assigned = RawData.query.filter_by(status='assigned').count()
    annotated = RawData.query.filter_by(status='annotated').count()
    cleaned = RawData.query.filter_by(status='cleaned').count()
    
    # 3. 质量指标
    # 短文本（内容少于50字）
    short_text = RawData.query.filter(func.length(RawData.content) < 50).count()
    
    # 重复数据（按标题分组计数 > 1）
    duplicate_count = db.session.query(RawData.title).group_by(RawData.title).having(func.count() > 1).count()
    
    # 4. 近7天数据趋势
    daily_stats = []
    for i in range(7, -1, -1):
        day = datetime.now() - timedelta(days=i)
        day_count = RawData.query.filter(
            func.date(RawData.created_at) == day.date()
        ).count()
        daily_stats.append({
            'date': day.strftime('%Y-%m-%d'),
            'count': day_count
        })
    
    return jsonify({
        'total': total,
        'cleaned': cleaned,
        'short_text': short_text,
        'duplicates': duplicate_count,
        'status_distribution': {
            'pending': pending,
            'assigned': assigned,
            'annotated': annotated,
            'cleaned': cleaned
        },
        'daily_trend': daily_stats
    })
from sqlalchemy import text  # 在文件顶部确保有这行

@data_bp.route('/quality/clean', methods=['POST'])
@jwt_required()
def run_clean():
    """执行数据清洗（分批处理版）"""
    if get_current_user_role() != 'admin':
        return jsonify({'error': 'Admin access required'}), 403
    
    from sqlalchemy import func
    
    before_count = RawData.query.count()
    
    try:
        # 1. 删除短文本
        short_deleted = RawData.query.filter(
            func.length(RawData.content) < 50
        ).delete(synchronize_session=False)
        print(f'删除短文本: {short_deleted} 条')
        
        # 2. 删除空标题
        empty_deleted = RawData.query.filter(
            func.length(RawData.title) < 2
        ).delete(synchronize_session=False)
        print(f'删除空标题: {empty_deleted} 条')
        
        # 3. 标记所有 pending/annotated 为 cleaned
        updated = RawData.query.filter(
            RawData.status.in_(['pending', 'annotated'])
        ).update(
            {RawData.status: 'cleaned'},
            synchronize_session=False
        )
        print(f'标记清洗: {updated} 条')
        
        # 4. 分批删除重复数据（使用 text() 包裹）
        duplicate_deleted = 0
        
        while True:
            # 找出一个重复标题
            result = db.session.execute(text("""
                SELECT title FROM raw_data 
                GROUP BY title 
                HAVING COUNT(*) > 1 
                LIMIT 1
            """)).fetchone()
            
            if not result:
                break
            
            title = result[0]
            
            # 删除该标题下除了 ID 最小以外的所有记录
            deleted = db.session.execute(text("""
                DELETE FROM raw_data 
                WHERE title = :title 
                AND id != (
                    SELECT min_id FROM (
                        SELECT MIN(id) as min_id FROM raw_data WHERE title = :title
                    ) AS t
                )
            """), {"title": title})
            
            duplicate_deleted += deleted.rowcount
            db.session.commit()
            
            print(f'删除重复标题 "{title}": {deleted.rowcount} 条')
        
        db.session.commit()
        
        after_count = RawData.query.count()
        
        return jsonify({
            'message': '清洗完成！',
            'before_count': before_count,
            'after_count': after_count,
            'removed_count': before_count - after_count,
            'short_text_removed': short_deleted,
            'empty_title_removed': empty_deleted,
            'duplicate_removed': duplicate_deleted
        }), 200
        
    except Exception as e:
        db.session.rollback()
        print('清洗报错:', str(e))
        return jsonify({'error': str(e)}), 500