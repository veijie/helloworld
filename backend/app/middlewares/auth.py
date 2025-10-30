"""
认证和授权中间件
"""
from functools import wraps
from flask import jsonify
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
from app.models import User


def jwt_required_custom(fn):
    """
    JWT认证装饰器
    """
    @wraps(fn)
    def wrapper(*args, **kwargs):
        verify_jwt_in_request()
        return fn(*args, **kwargs)
    return wrapper


def get_current_user():
    """
    获取当前登录用户
    """
    identity = get_jwt_identity()
    if not identity:
        return None

    user_id = identity.get('user_id')
    if not user_id:
        return None

    return User.query.get(user_id)


def permission_required(permission_name):
    """
    权限检查装饰器

    Args:
        permission_name: 权限名称 (can_view, can_import, can_edit, etc.)
    """
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            verify_jwt_in_request()
            user = get_current_user()

            if not user:
                return jsonify({'error': 'User not found'}), 404

            if not user.has_permission(permission_name):
                return jsonify({'error': 'Permission denied'}), 403

            return fn(*args, **kwargs)
        return wrapper
    return decorator


def admin_required(fn):
    """
    管理员权限装饰器
    """
    @wraps(fn)
    def wrapper(*args, **kwargs):
        verify_jwt_in_request()
        user = get_current_user()

        if not user:
            return jsonify({'error': 'User not found'}), 404

        if user.role != 'admin':
            return jsonify({'error': 'Admin permission required'}), 403

        return fn(*args, **kwargs)
    return wrapper
