"""
操作日志记录工具
"""
from app.models import db, OperationLog
from flask import request


def log_operation(user_id, operation_type, entity_type, entity_id=None,
                 description=None, before_value=None, after_value=None):
    """
    记录操作日志

    Args:
        user_id: 用户ID
        operation_type: 操作类型 (import, create, update, delete, export, login, etc.)
        entity_type: 实体类型 (birthday, user, organization, etc.)
        entity_id: 实体ID
        description: 描述
        before_value: 操作前的值
        after_value: 操作后的值
    """
    try:
        log = OperationLog(
            user_id=user_id,
            operation_type=operation_type,
            entity_type=entity_type,
            entity_id=entity_id,
            description=description,
            ip_address=request.remote_addr if request else None
        )

        if before_value:
            log.set_before_value(before_value)
        if after_value:
            log.set_after_value(after_value)

        db.session.add(log)
        db.session.commit()
    except Exception as e:
        print(f"记录操作日志失败: {str(e)}")
        db.session.rollback()
