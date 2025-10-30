"""
认证路由
"""
from flask import Blueprint, request, jsonify
from app.models import db, User, Organization, Permission
from app.utils.jwt_utils import generate_tokens
from app.utils.operation_logger import log_operation
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime
import requests

bp = Blueprint('auth', __name__)


@bp.route('/login', methods=['POST'])
def login():
    """
    密码登录
    """
    data = request.get_json()

    phone = data.get('phone')
    password = data.get('password')
    organization_name = data.get('organization')

    if not all([phone, password, organization_name]):
        return jsonify({'error': 'Missing required fields'}), 400

    # Find organization
    org = Organization.query.filter_by(name=organization_name).first()
    if not org:
        return jsonify({'error': 'Organization not found'}), 404

    # Find user
    user = User.query.filter_by(phone=phone, organization_id=org.id).first()
    if not user or not user.check_password(password):
        return jsonify({'error': 'Invalid phone or password'}), 401

    if not user.is_active:
        return jsonify({'error': 'Account is inactive'}), 403

    # Update last login
    user.last_login = datetime.utcnow()
    db.session.commit()

    # Generate tokens
    tokens = generate_tokens(user.id, user.organization_id, user.role)

    # Log operation
    log_operation(
        user_id=user.id,
        operation_type='login',
        entity_type='user',
        entity_id=user.id,
        description='Password login'
    )

    return jsonify({
        'user': user.to_dict(),
        'tokens': tokens
    }), 200


@bp.route('/wechat/login', methods=['POST'])
def wechat_login():
    """
    微信登录
    """
    data = request.get_json()
    code = data.get('code')
    organization_name = data.get('organization')

    if not all([code, organization_name]):
        return jsonify({'error': 'Missing required fields'}), 400

    # Find organization
    org = Organization.query.filter_by(name=organization_name).first()
    if not org:
        return jsonify({'error': 'Organization not found'}), 404

    # Get WeChat config
    from app.models import WechatConfig
    wechat_config = WechatConfig.query.filter_by(organization_id=org.id).first()
    if not wechat_config or not wechat_config.is_enabled:
        return jsonify({'error': 'WeChat login not configured'}), 400

    # Exchange code for access token
    try:
        response = requests.get(
            'https://api.weixin.qq.com/sns/oauth2/access_token',
            params={
                'appid': wechat_config.app_id,
                'secret': wechat_config.app_secret,
                'code': code,
                'grant_type': 'authorization_code'
            },
            timeout=10
        )
        wechat_data = response.json()

        if 'errcode' in wechat_data:
            return jsonify({'error': f'WeChat API error: {wechat_data.get("errmsg")}'}), 400

        openid = wechat_data.get('openid')
        unionid = wechat_data.get('unionid')
        access_token = wechat_data.get('access_token')

        # Get user info
        user_info_response = requests.get(
            'https://api.weixin.qq.com/sns/userinfo',
            params={
                'access_token': access_token,
                'openid': openid,
                'lang': 'zh_CN'
            },
            timeout=10
        )
        user_info = user_info_response.json()

        nickname = user_info.get('nickname')
        avatar_url = user_info.get('headimgurl')

    except Exception as e:
        return jsonify({'error': f'Failed to authenticate with WeChat: {str(e)}'}), 500

    # Find or create user
    user = User.query.filter_by(wechat_openid=openid).first()

    if not user:
        # Create new user
        user = User(
            phone=openid,  # Use openid as phone temporarily
            wechat_openid=openid,
            wechat_unionid=unionid,
            nickname=nickname,
            avatar_url=avatar_url,
            organization_id=org.id,
            role='member'
        )
        db.session.add(user)
        db.session.flush()

        # Grant default permissions for member
        default_permissions = ['can_view', 'can_import', 'can_edit', 'can_share']
        for perm_name in default_permissions:
            perm = Permission(user_id=user.id, permission_name=perm_name)
            db.session.add(perm)

        db.session.commit()

        log_operation(
            user_id=user.id,
            operation_type='create',
            entity_type='user',
            entity_id=user.id,
            description='WeChat auto-registration'
        )
    else:
        # Update user info
        user.nickname = nickname
        user.avatar_url = avatar_url

    # Update last login
    user.last_login = datetime.utcnow()
    db.session.commit()

    # Generate tokens
    tokens = generate_tokens(user.id, user.organization_id, user.role)

    # Log operation
    log_operation(
        user_id=user.id,
        operation_type='login',
        entity_type='user',
        entity_id=user.id,
        description='WeChat login'
    )

    return jsonify({
        'user': user.to_dict(),
        'tokens': tokens
    }), 200


@bp.route('/logout', methods=['POST'])
@jwt_required()
def logout():
    """
    登出
    """
    identity = get_jwt_identity()
    user_id = identity.get('user_id')

    log_operation(
        user_id=user_id,
        operation_type='logout',
        entity_type='user',
        entity_id=user_id,
        description='User logout'
    )

    return jsonify({'message': 'Logged out successfully'}), 200


@bp.route('/me', methods=['GET'])
@jwt_required()
def get_current_user():
    """
    获取当前用户信息
    """
    identity = get_jwt_identity()
    user_id = identity.get('user_id')

    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404

    return jsonify(user.to_dict(include_permissions=True)), 200
