"""
分享功能路由
"""
from flask import Blueprint, request, jsonify
from app.models import db, ShareLink, Organization
from app.middlewares.auth import permission_required
from app.utils.operation_logger import log_operation
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime, timedelta

bp = Blueprint('share', __name__)


@bp.route('/generate', methods=['POST'])
@jwt_required()
@permission_required('can_share')
def generate_share_link():
    """
    生成分享链接
    """
    identity = get_jwt_identity()
    user_id = identity.get('user_id')
    org_id = identity.get('organization_id')

    data = request.get_json()

    share_type = data.get('share_type', 'view_only')
    expires_days = data.get('expires_days')
    max_access_count = data.get('max_access_count')

    if share_type not in ['view_only', 'can_edit', 'calendar']:
        return jsonify({'error': 'Invalid share_type'}), 400

    # Calculate expiration
    expires_at = None
    if expires_days:
        expires_at = datetime.utcnow() + timedelta(days=expires_days)

    # Generate share code
    share_code = ShareLink.generate_share_code()

    share_link = ShareLink(
        share_code=share_code,
        organization_id=org_id,
        created_by=user_id,
        share_type=share_type,
        expires_at=expires_at,
        max_access_count=max_access_count
    )

    db.session.add(share_link)
    db.session.commit()

    log_operation(
        user_id=user_id,
        operation_type='create',
        entity_type='share_link',
        entity_id=share_link.id,
        description=f'Generate share link: {share_code}',
        after_value=share_link.to_dict()
    )

    return jsonify(share_link.to_dict()), 201


@bp.route('/<share_code>', methods=['GET'])
def access_share_link(share_code):
    """
    访问分享链接（公开接口）
    """
    share_link = ShareLink.query.filter_by(share_code=share_code).first()

    if not share_link:
        return jsonify({'error': 'Share link not found'}), 404

    if not share_link.is_active:
        return jsonify({'error': 'Share link is inactive'}), 403

    if share_link.is_expired():
        return jsonify({'error': 'Share link has expired'}), 403

    # Increment access count
    share_link.increment_access()

    # Get organization info
    org = Organization.query.get(share_link.organization_id)

    return jsonify({
        'share_link': share_link.to_dict(),
        'organization': org.to_dict() if org else None
    }), 200


@bp.route('/list', methods=['GET'])
@jwt_required()
@permission_required('can_share')
def list_share_links():
    """
    获取分享链接列表
    """
    identity = get_jwt_identity()
    org_id = identity.get('organization_id')

    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 20, type=int)
    page_size = min(page_size, 100)

    query = ShareLink.query.filter_by(organization_id=org_id)

    # Filter by status
    status = request.args.get('status')
    if status == 'active':
        query = query.filter_by(is_active=True)
    elif status == 'inactive':
        query = query.filter_by(is_active=False)

    # Pagination
    pagination = query.order_by(ShareLink.created_at.desc()).paginate(
        page=page,
        per_page=page_size,
        error_out=False
    )

    return jsonify({
        'share_links': [link.to_dict() for link in pagination.items],
        'pagination': {
            'page': page,
            'page_size': page_size,
            'total': pagination.total,
            'pages': pagination.pages
        }
    }), 200


@bp.route('/<int:share_id>', methods=['DELETE'])
@jwt_required()
@permission_required('can_share')
def delete_share_link(share_id):
    """
    删除分享链接
    """
    identity = get_jwt_identity()
    user_id = identity.get('user_id')
    org_id = identity.get('organization_id')

    share_link = ShareLink.query.get(share_id)
    if not share_link:
        return jsonify({'error': 'Share link not found'}), 404

    if share_link.organization_id != org_id:
        return jsonify({'error': 'Permission denied'}), 403

    before_value = share_link.to_dict()

    db.session.delete(share_link)
    db.session.commit()

    log_operation(
        user_id=user_id,
        operation_type='delete',
        entity_type='share_link',
        entity_id=share_id,
        description=f'Delete share link: {share_link.share_code}',
        before_value=before_value
    )

    return jsonify({'message': 'Share link deleted successfully'}), 200


@bp.route('/<int:share_id>/toggle', methods=['PUT'])
@jwt_required()
@permission_required('can_share')
def toggle_share_link(share_id):
    """
    启用/禁用分享链接
    """
    identity = get_jwt_identity()
    user_id = identity.get('user_id')
    org_id = identity.get('organization_id')

    share_link = ShareLink.query.get(share_id)
    if not share_link:
        return jsonify({'error': 'Share link not found'}), 404

    if share_link.organization_id != org_id:
        return jsonify({'error': 'Permission denied'}), 403

    share_link.is_active = not share_link.is_active
    db.session.commit()

    log_operation(
        user_id=user_id,
        operation_type='update',
        entity_type='share_link',
        entity_id=share_id,
        description=f'Toggle share link: {share_link.share_code} -> {share_link.is_active}',
        after_value=share_link.to_dict()
    )

    return jsonify(share_link.to_dict()), 200
