"""
生日管理路由
"""
from flask import Blueprint, request, jsonify
from app.models import db, Birthday, YearlyBirthday
from app.middlewares.auth import permission_required, get_current_user
from app.utils.operation_logger import log_operation
from app.utils.lunar_calendar import LunarCalendarUtil
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy import and_, or_

bp = Blueprint('birthdays', __name__)


@bp.route('/', methods=['POST'])
@jwt_required()
@permission_required('can_import')
def create_birthday():
    """
    创建生日记录
    """
    identity = get_jwt_identity()
    user_id = identity.get('user_id')
    org_id = identity.get('organization_id')

    data = request.get_json()

    name = data.get('name')
    phone = data.get('phone')
    birthday_type = data.get('birthday_type')
    gender = data.get('gender', 'U')
    notes = data.get('notes')

    if not all([name, phone, birthday_type]):
        return jsonify({'error': 'Missing required fields'}), 400

    if birthday_type not in ['lunar', 'solar']:
        return jsonify({'error': 'Invalid birthday_type'}), 400

    # Check if birthday already exists
    existing = Birthday.query.filter_by(phone=phone, organization_id=org_id).first()
    if existing:
        return jsonify({'error': 'Birthday already exists for this phone'}), 409

    birthday = Birthday(
        name=name,
        phone=phone,
        gender=gender,
        organization_id=org_id,
        birthday_type=birthday_type,
        notes=notes,
        imported_by=user_id
    )

    if birthday_type == 'lunar':
        lunar_month = data.get('lunar_month')
        lunar_day = data.get('lunar_day')
        lunar_year = data.get('lunar_year')

        if not all([lunar_month, lunar_day]):
            return jsonify({'error': 'Lunar month and day are required'}), 400

        birthday.lunar_month = lunar_month
        birthday.lunar_day = lunar_day
        birthday.lunar_year = lunar_year
    else:
        solar_month = data.get('solar_month')
        solar_day = data.get('solar_day')
        solar_year = data.get('solar_year')

        if not all([solar_month, solar_day]):
            return jsonify({'error': 'Solar month and day are required'}), 400

        birthday.solar_month = solar_month
        birthday.solar_day = solar_day
        birthday.solar_year = solar_year

    db.session.add(birthday)
    db.session.commit()

    log_operation(
        user_id=user_id,
        operation_type='create',
        entity_type='birthday',
        entity_id=birthday.id,
        description=f'Create birthday for {name}',
        after_value=birthday.to_dict()
    )

    return jsonify(birthday.to_dict()), 201


@bp.route('/<int:birthday_id>', methods=['GET'])
@jwt_required()
@permission_required('can_view')
def get_birthday(birthday_id):
    """
    获取生日详情
    """
    identity = get_jwt_identity()
    org_id = identity.get('organization_id')

    birthday = Birthday.query.get(birthday_id)
    if not birthday:
        return jsonify({'error': 'Birthday not found'}), 404

    if birthday.organization_id != org_id:
        return jsonify({'error': 'Permission denied'}), 403

    return jsonify(birthday.to_dict(include_yearly=True)), 200


@bp.route('/<int:birthday_id>', methods=['PUT'])
@jwt_required()
@permission_required('can_edit')
def update_birthday(birthday_id):
    """
    更新生日记录
    """
    identity = get_jwt_identity()
    user_id = identity.get('user_id')
    org_id = identity.get('organization_id')

    birthday = Birthday.query.get(birthday_id)
    if not birthday:
        return jsonify({'error': 'Birthday not found'}), 404

    if birthday.organization_id != org_id:
        return jsonify({'error': 'Permission denied'}), 403

    current_user = get_current_user()

    # Only importer or admin can edit
    if birthday.imported_by != user_id and current_user.role != 'admin':
        return jsonify({'error': 'Only the importer or admin can edit this birthday'}), 403

    data = request.get_json()
    before_value = birthday.to_dict()

    if 'name' in data:
        birthday.name = data['name']

    if 'gender' in data:
        birthday.gender = data['gender']

    if 'notes' in data:
        birthday.notes = data['notes']

    if birthday.birthday_type == 'lunar':
        if 'lunar_month' in data:
            birthday.lunar_month = data['lunar_month']
        if 'lunar_day' in data:
            birthday.lunar_day = data['lunar_day']
        if 'lunar_year' in data:
            birthday.lunar_year = data['lunar_year']
    else:
        if 'solar_month' in data:
            birthday.solar_month = data['solar_month']
        if 'solar_day' in data:
            birthday.solar_day = data['solar_day']
        if 'solar_year' in data:
            birthday.solar_year = data['solar_year']

    birthday.last_modified_by = user_id

    # Delete existing yearly birthdays (will be regenerated)
    YearlyBirthday.query.filter_by(birthday_id=birthday_id).delete()

    db.session.commit()

    log_operation(
        user_id=user_id,
        operation_type='update',
        entity_type='birthday',
        entity_id=birthday_id,
        description=f'Update birthday for {birthday.name}',
        before_value=before_value,
        after_value=birthday.to_dict()
    )

    return jsonify(birthday.to_dict()), 200


@bp.route('/<int:birthday_id>', methods=['DELETE'])
@jwt_required()
@permission_required('can_delete')
def delete_birthday(birthday_id):
    """
    删除生日记录
    """
    identity = get_jwt_identity()
    user_id = identity.get('user_id')
    org_id = identity.get('organization_id')

    birthday = Birthday.query.get(birthday_id)
    if not birthday:
        return jsonify({'error': 'Birthday not found'}), 404

    if birthday.organization_id != org_id:
        return jsonify({'error': 'Permission denied'}), 403

    before_value = birthday.to_dict()

    db.session.delete(birthday)
    db.session.commit()

    log_operation(
        user_id=user_id,
        operation_type='delete',
        entity_type='birthday',
        entity_id=birthday_id,
        description=f'Delete birthday for {birthday.name}',
        before_value=before_value
    )

    return jsonify({'message': 'Birthday deleted successfully'}), 200


@bp.route('/list', methods=['GET'])
@jwt_required()
@permission_required('can_view')
def list_birthdays():
    """
    获取生日列表
    """
    identity = get_jwt_identity()
    org_id = identity.get('organization_id')

    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 20, type=int)
    page_size = min(page_size, 100)

    query = Birthday.query.filter_by(organization_id=org_id)

    # Search by name or phone
    search = request.args.get('search')
    if search:
        query = query.filter(
            or_(
                Birthday.name.like(f'%{search}%'),
                Birthday.phone.like(f'%{search}%')
            )
        )

    # Filter by birthday type
    birthday_type = request.args.get('birthday_type')
    if birthday_type:
        query = query.filter_by(birthday_type=birthday_type)

    # Filter by gender
    gender = request.args.get('gender')
    if gender:
        query = query.filter_by(gender=gender)

    # Pagination
    pagination = query.order_by(Birthday.name).paginate(
        page=page,
        per_page=page_size,
        error_out=False
    )

    return jsonify({
        'birthdays': [b.to_dict() for b in pagination.items],
        'pagination': {
            'page': page,
            'page_size': page_size,
            'total': pagination.total,
            'pages': pagination.pages
        }
    }), 200


@bp.route('/yearly', methods=['GET'])
@jwt_required()
@permission_required('can_view')
def get_yearly_birthdays():
    """
    获取年度生日列表
    """
    identity = get_jwt_identity()
    org_id = identity.get('organization_id')

    year = request.args.get('year', type=int)
    month = request.args.get('month', type=int)
    day = request.args.get('day', type=int)

    if not year:
        return jsonify({'error': 'Year is required'}), 400

    # Generate yearly birthdays if not exists
    birthdays = Birthday.query.filter_by(organization_id=org_id).all()

    for birthday in birthdays:
        existing = YearlyBirthday.query.filter_by(
            birthday_id=birthday.id,
            year=year
        ).first()

        if not existing:
            # Generate for this year
            try:
                yearly_data = LunarCalendarUtil.generate_yearly_birthday(birthday, year)

                yearly_birthday = YearlyBirthday(
                    birthday_id=birthday.id,
                    year=yearly_data['year'],
                    calculated_month=yearly_data['calculated_month'],
                    calculated_day=yearly_data['calculated_day'],
                    original_lunar_month=yearly_data['original_lunar_month'],
                    original_lunar_day=yearly_data['original_lunar_day'],
                    is_adjusted=yearly_data['is_adjusted'],
                    adjustment_note=yearly_data['adjustment_note']
                )
                db.session.add(yearly_birthday)
            except Exception as e:
                print(f"Failed to generate yearly birthday for {birthday.name}: {str(e)}")

    db.session.commit()

    # Query yearly birthdays
    query = db.session.query(Birthday, YearlyBirthday).join(
        YearlyBirthday,
        Birthday.id == YearlyBirthday.birthday_id
    ).filter(
        Birthday.organization_id == org_id,
        YearlyBirthday.year == year
    )

    if month:
        query = query.filter(YearlyBirthday.calculated_month == month)

    if day:
        query = query.filter(YearlyBirthday.calculated_day == day)

    results = query.order_by(
        YearlyBirthday.calculated_month,
        YearlyBirthday.calculated_day
    ).all()

    return jsonify({
        'year': year,
        'birthdays': [
            {
                **birthday.to_dict(),
                'yearly': yearly.to_dict()
            }
            for birthday, yearly in results
        ]
    }), 200


@bp.route('/<int:birthday_id>/generate-yearly', methods=['POST'])
@jwt_required()
@permission_required('can_view')
def generate_yearly_birthdays(birthday_id):
    """
    为指定生日生成年度日历
    """
    identity = get_jwt_identity()
    user_id = identity.get('user_id')
    org_id = identity.get('organization_id')

    birthday = Birthday.query.get(birthday_id)
    if not birthday:
        return jsonify({'error': 'Birthday not found'}), 404

    if birthday.organization_id != org_id:
        return jsonify({'error': 'Permission denied'}), 403

    data = request.get_json()
    start_year = data.get('start_year', 2025)
    end_year = data.get('end_year', 2076)

    # Delete existing
    YearlyBirthday.query.filter_by(birthday_id=birthday_id).delete()

    # Generate
    yearly_birthdays = LunarCalendarUtil.batch_generate_yearly_birthdays(
        birthday,
        start_year,
        end_year
    )

    for yearly_data in yearly_birthdays:
        yearly_birthday = YearlyBirthday(
            birthday_id=birthday_id,
            year=yearly_data['year'],
            calculated_month=yearly_data['calculated_month'],
            calculated_day=yearly_data['calculated_day'],
            original_lunar_month=yearly_data['original_lunar_month'],
            original_lunar_day=yearly_data['original_lunar_day'],
            is_adjusted=yearly_data['is_adjusted'],
            adjustment_note=yearly_data['adjustment_note']
        )
        db.session.add(yearly_birthday)

    db.session.commit()

    log_operation(
        user_id=user_id,
        operation_type='generate',
        entity_type='yearly_birthday',
        entity_id=birthday_id,
        description=f'Generate yearly birthdays for {birthday.name} ({start_year}-{end_year})'
    )

    return jsonify({
        'message': 'Yearly birthdays generated successfully',
        'count': len(yearly_birthdays)
    }), 200
