"""
JWT 工具函数
"""
from flask_jwt_extended import create_access_token, create_refresh_token
from datetime import timedelta


def generate_tokens(user_id, organization_id, role):
    """
    生成访问令牌和刷新令牌

    Args:
        user_id: 用户ID
        organization_id: 组织ID
        role: 用户角色

    Returns:
        dict: {'access_token': str, 'refresh_token': str}
    """
    identity = {
        'user_id': user_id,
        'organization_id': organization_id,
        'role': role
    }

    access_token = create_access_token(
        identity=identity,
        expires_delta=timedelta(days=30)
    )

    refresh_token = create_refresh_token(
        identity=identity,
        expires_delta=timedelta(days=90)
    )

    return {
        'access_token': access_token,
        'refresh_token': refresh_token
    }
