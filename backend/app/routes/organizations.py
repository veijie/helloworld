"""
组织管理路由
"""
from flask import Blueprint, request, jsonify
from app.models import db, Organization
from app.middlewares.auth import admin_required
from app.utils.operation_logger import log_operation
from flask_jwt_extended import jwt_required, get_jwt_identity

bp = Blueprint('organizations', __name__)


@bp.route('/', methods=['POST'])
def create_organization():
    """
    创建组织（公开接口，用于初始化）
    """
    data = request.get_json()

    name = data.get('name')
    description = data.get('description')

    if not name:
        return jsonify({'error': 'Organization name is required'}), 400

    # Check if organization already exists
    existing = Organization.query.filter_by(name=name).first()
    if existing:
        return jsonify({'error': 'Organization name already exists'}), 409

    org = Organization(name=name, description=description)
    db.session.add(org)
    db.session.commit()

    return jsonify(org.to_dict()), 201


@bp.route('/<int:org_id>', methods=['GET'])
@jwt_required()
def get_organization(org_id):
    """
    获取组织信息
    """
    identity = get_jwt_identity()
    user_org_id = identity.get('organization_id')

    # Users can only view their own organization
    if org_id != user_org_id:
        return jsonify({'error': 'Permission denied'}), 403

    org = Organization.query.get(org_id)
    if not org:
        return jsonify({'error': 'Organization not found'}), 404

    return jsonify(org.to_dict()), 200


@bp.route('/<int:org_id>', methods=['PUT'])
@jwt_required()
@admin_required
def update_organization(org_id):
    """
    更新组织信息（仅管理员）
    """
    identity = get_jwt_identity()
    user_id = identity.get('user_id')
    user_org_id = identity.get('organization_id')

    if org_id != user_org_id:
        return jsonify({'error': 'Permission denied'}), 403

    org = Organization.query.get(org_id)
    if not org:
        return jsonify({'error': 'Organization not found'}), 404

    data = request.get_json()
    before_value = org.to_dict()

    if 'name' in data:
        # Check if new name already exists
        existing = Organization.query.filter_by(name=data['name']).first()
        if existing and existing.id != org_id:
            return jsonify({'error': 'Organization name already exists'}), 409
        org.name = data['name']

    if 'description' in data:
        org.description = data['description']

    db.session.commit()

    log_operation(
        user_id=user_id,
        operation_type='update',
        entity_type='organization',
        entity_id=org_id,
        description='Update organization',
        before_value=before_value,
        after_value=org.to_dict()
    )

    return jsonify(org.to_dict()), 200


@bp.route('/<int:org_id>', methods=['DELETE'])
@jwt_required()
@admin_required
def delete_organization(org_id):
    """
    删除组织（仅管理员）
    """
    identity = get_jwt_identity()
    user_id = identity.get('user_id')
    user_org_id = identity.get('organization_id')

    if org_id != user_org_id:
        return jsonify({'error': 'Permission denied'}), 403

    org = Organization.query.get(org_id)
    if not org:
        return jsonify({'error': 'Organization not found'}), 404

    before_value = org.to_dict()

    db.session.delete(org)
    db.session.commit()

    log_operation(
        user_id=user_id,
        operation_type='delete',
        entity_type='organization',
        entity_id=org_id,
        description='Delete organization',
        before_value=before_value
    )

    return jsonify({'message': 'Organization deleted successfully'}), 200


@bp.route('/<int:org_id>/stats', methods=['GET'])
@jwt_required()
def get_organization_stats(org_id):
    """
    获取组织统计信息
    """
    identity = get_jwt_identity()
    user_org_id = identity.get('organization_id')

    if org_id != user_org_id:
        return jsonify({'error': 'Permission denied'}), 403

    org = Organization.query.get(org_id)
    if not org:
        return jsonify({'error': 'Organization not found'}), 404

    from datetime import datetime, timedelta
    from app.models import Birthday, YearlyBirthday

    now = datetime.now()
    current_year = now.year
    current_month = now.month
    current_day = now.day

    # Total birthdays
    total_birthdays = Birthday.query.filter_by(organization_id=org_id).count()

    # Lunar birthdays
    lunar_count = Birthday.query.filter_by(organization_id=org_id, birthday_type='lunar').count()

    # Solar birthdays
    solar_count = Birthday.query.filter_by(organization_id=org_id, birthday_type='solar').count()

    # This month's birthdays
    month_birthdays = db.session.query(Birthday).join(YearlyBirthday).filter(
        Birthday.organization_id == org_id,
        YearlyBirthday.year == current_year,
        YearlyBirthday.calculated_month == current_month
    ).count()

    # This week's birthdays
    week_start = now - timedelta(days=now.weekday())
    week_end = week_start + timedelta(days=7)

    week_birthdays = db.session.query(Birthday).join(YearlyBirthday).filter(
        Birthday.organization_id == org_id,
        YearlyBirthday.year == current_year,
        YearlyBirthday.calculated_month == current_month,
        YearlyBirthday.calculated_day >= week_start.day,
        YearlyBirthday.calculated_day < week_end.day
    ).count()

    # Today's birthdays
    today_birthdays = db.session.query(Birthday).join(YearlyBirthday).filter(
        Birthday.organization_id == org_id,
        YearlyBirthday.year == current_year,
        YearlyBirthday.calculated_month == current_month,
        YearlyBirthday.calculated_day == current_day
    ).count()

    return jsonify({
        'organization': org.to_dict(),
        'stats': {
            'total_users': org.users.count(),
            'total_birthdays': total_birthdays,
            'lunar_birthdays': lunar_count,
            'solar_birthdays': solar_count,
            'month_birthdays': month_birthdays,
            'week_birthdays': week_birthdays,
            'today_birthdays': today_birthdays
        }
    }), 200
