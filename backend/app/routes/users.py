"""
用户管理路由
"""
from flask import Blueprint, request, jsonify
from app.models import db, User, Permission
from app.middlewares.auth import admin_required, get_current_user
from app.utils.operation_logger import log_operation
from flask_jwt_extended import jwt_required, get_jwt_identity

bp = Blueprint('users', __name__)


@bp.route('/', methods=['POST'])
@jwt_required()
@admin_required
def create_user():
    """
    创建用户（仅管理员）
    """
    identity = get_jwt_identity()
    user_id = identity.get('user_id')
    org_id = identity.get('organization_id')

    data = request.get_json()

    phone = data.get('phone')
    password = data.get('password')
    nickname = data.get('nickname')
    role = data.get('role', 'member')

    if not all([phone, password]):
        return jsonify({'error': 'Phone and password are required'}), 400

    # Check if user already exists in this organization
    existing = User.query.filter_by(phone=phone, organization_id=org_id).first()
    if existing:
        return jsonify({'error': 'User already exists in this organization'}), 409

    user = User(
        phone=phone,
        nickname=nickname,
        organization_id=org_id,
        role=role
    )
    user.set_password(password)

    db.session.add(user)
    db.session.flush()

    # Grant default permissions based on role
    if role == 'member':
        default_permissions = ['can_view', 'can_import', 'can_edit', 'can_share']
    elif role == 'guest':
        default_permissions = ['can_view']
    else:  # admin
        default_permissions = []  # admin has all permissions by default

    for perm_name in default_permissions:
        perm = Permission(user_id=user.id, permission_name=perm_name)
        db.session.add(perm)

    db.session.commit()

    log_operation(
        user_id=user_id,
        operation_type='create',
        entity_type='user',
        entity_id=user.id,
        description=f'Create user {phone}',
        after_value=user.to_dict()
    )

    return jsonify(user.to_dict()), 201


@bp.route('/<int:target_user_id>', methods=['GET'])
@jwt_required()
def get_user(target_user_id):
    """
    获取用户信息
    """
    identity = get_jwt_identity()
    current_user_id = identity.get('user_id')
    org_id = identity.get('organization_id')

    user = User.query.get(target_user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404

    # Users can only view users in their organization
    if user.organization_id != org_id:
        return jsonify({'error': 'Permission denied'}), 403

    current_user = User.query.get(current_user_id)
    include_permissions = (current_user.role == 'admin' or current_user_id == target_user_id)

    return jsonify(user.to_dict(include_permissions=include_permissions)), 200


@bp.route('/<int:target_user_id>', methods=['PUT'])
@jwt_required()
def update_user(target_user_id):
    """
    更新用户信息
    """
    identity = get_jwt_identity()
    current_user_id = identity.get('user_id')
    org_id = identity.get('organization_id')

    user = User.query.get(target_user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404

    if user.organization_id != org_id:
        return jsonify({'error': 'Permission denied'}), 403

    current_user = User.query.get(current_user_id)

    # Only admin or the user themselves can update
    if current_user.role != 'admin' and current_user_id != target_user_id:
        return jsonify({'error': 'Permission denied'}), 403

    data = request.get_json()
    before_value = user.to_dict()

    # Only admin can change role
    if 'role' in data and current_user.role == 'admin':
        user.role = data['role']

    # Users can update their own info
    if 'nickname' in data:
        user.nickname = data['nickname']

    if 'avatar_url' in data:
        user.avatar_url = data['avatar_url']

    # Password update
    if 'password' in data:
        user.set_password(data['password'])

    db.session.commit()

    log_operation(
        user_id=current_user_id,
        operation_type='update',
        entity_type='user',
        entity_id=target_user_id,
        description=f'Update user {user.phone}',
        before_value=before_value,
        after_value=user.to_dict()
    )

    return jsonify(user.to_dict()), 200


@bp.route('/<int:target_user_id>', methods=['DELETE'])
@jwt_required()
@admin_required
def delete_user(target_user_id):
    """
    删除用户（仅管理员）
    """
    identity = get_jwt_identity()
    current_user_id = identity.get('user_id')
    org_id = identity.get('organization_id')

    user = User.query.get(target_user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404

    if user.organization_id != org_id:
        return jsonify({'error': 'Permission denied'}), 403

    # Cannot delete self
    if current_user_id == target_user_id:
        return jsonify({'error': 'Cannot delete yourself'}), 400

    before_value = user.to_dict()

    db.session.delete(user)
    db.session.commit()

    log_operation(
        user_id=current_user_id,
        operation_type='delete',
        entity_type='user',
        entity_id=target_user_id,
        description=f'Delete user {user.phone}',
        before_value=before_value
    )

    return jsonify({'message': 'User deleted successfully'}), 200


@bp.route('/list', methods=['GET'])
@jwt_required()
@admin_required
def list_users():
    """
    获取组织用户列表（仅管理员）
    """
    identity = get_jwt_identity()
    org_id = identity.get('organization_id')

    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 20, type=int)
    page_size = min(page_size, 100)  # Max 100 per page

    query = User.query.filter_by(organization_id=org_id)

    # Search by phone or nickname
    search = request.args.get('search')
    if search:
        query = query.filter(
            db.or_(
                User.phone.like(f'%{search}%'),
                User.nickname.like(f'%{search}%')
            )
        )

    # Filter by role
    role = request.args.get('role')
    if role:
        query = query.filter_by(role=role)

    # Pagination
    pagination = query.order_by(User.created_at.desc()).paginate(
        page=page,
        per_page=page_size,
        error_out=False
    )

    return jsonify({
        'users': [user.to_dict() for user in pagination.items],
        'pagination': {
            'page': page,
            'page_size': page_size,
            'total': pagination.total,
            'pages': pagination.pages
        }
    }), 200


@bp.route('/<int:target_user_id>/permissions', methods=['PUT'])
@jwt_required()
@admin_required
def update_permissions(target_user_id):
    """
    更新用户权限（仅管理员）
    """
    identity = get_jwt_identity()
    current_user_id = identity.get('user_id')
    org_id = identity.get('organization_id')

    user = User.query.get(target_user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404

    if user.organization_id != org_id:
        return jsonify({'error': 'Permission denied'}), 403

    data = request.get_json()
    permissions = data.get('permissions', [])

    # Remove existing permissions
    Permission.query.filter_by(user_id=target_user_id).delete()

    # Add new permissions
    for perm_name in permissions:
        perm = Permission(user_id=target_user_id, permission_name=perm_name)
        db.session.add(perm)

    db.session.commit()

    log_operation(
        user_id=current_user_id,
        operation_type='update',
        entity_type='permission',
        entity_id=target_user_id,
        description=f'Update permissions for user {user.phone}',
        after_value={'permissions': permissions}
    )

    return jsonify(user.to_dict(include_permissions=True)), 200
