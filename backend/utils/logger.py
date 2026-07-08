from models import User, RawData, AnnotationTask, Annotation, SystemLog
from utils.db import db
from datetime import datetime


def log_action(user_id, action, details=''):
    """
    记录系统操作日志

    Args:
        user_id (int): 用户ID，匿名操作可传None
        action (str): 操作类型，如"用户登录"、"新增数据"等
        details (str, optional): 操作详情，默认为空字符串

    Returns:
        bool: 是否记录成功
    """
    try:
        log_entry = SystemLog(
            user_id=user_id,
            action=action,
            details=details,
            timestamp=datetime.utcnow()
        )
        db.session.add(log_entry)
        db.session.commit()
        return True
    except Exception as e:
        db.session.rollback()
        print(f'Failed to log action: {e}')
        return False


def batch_log_actions(log_entries):
    """
    批量记录系统操作日志

    Args:
        log_entries (list): 日志条目列表，每个条目为dict，包含user_id, action, details

    Returns:
        int: 成功记录的数量
    """
    success_count = 0
    try:
        for entry in log_entries:
            log_entry = SystemLog(
                user_id=entry.get('user_id'),
                action=entry.get('action', ''),
                details=entry.get('details', ''),
                timestamp=datetime.utcnow()
            )
            db.session.add(log_entry)
        
        db.session.commit()
        success_count = len(log_entries)
    except Exception as e:
        db.session.rollback()
        print(f'Failed to batch log actions: {e}')
    
    return success_count
