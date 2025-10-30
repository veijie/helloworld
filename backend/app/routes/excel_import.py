"""
Excel导入路由
"""
from flask import Blueprint, request, jsonify, send_file
from app.models import db, Birthday, YearlyBirthday
from app.middlewares.auth import permission_required
from app.utils.operation_logger import log_operation
from app.utils.lunar_calendar import LunarCalendarUtil
from flask_jwt_extended import jwt_required, get_jwt_identity
import openpyxl
from openpyxl import Workbook
import os
import tempfile

bp = Blueprint('excel', __name__)


def allowed_file(filename):
    """检查文件扩展名"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in {'xlsx', 'xls'}


@bp.route('/import', methods=['POST'])
@jwt_required()
@permission_required('can_import')
def import_excel():
    """
    导入Excel文件
    """
    identity = get_jwt_identity()
    user_id = identity.get('user_id')
    org_id = identity.get('organization_id')

    # Check if file is present
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400

    file = request.files['file']

    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    if not allowed_file(file.filename):
        return jsonify({'error': 'Invalid file type. Only .xlsx and .xls are allowed'}), 400

    try:
        # Read Excel file
        workbook = openpyxl.load_workbook(file)
        sheet = workbook.active

        # Validate headers
        headers = [cell.value for cell in sheet[1]]
        required_headers = ['姓名', '手机号', '生日类型']

        for required in required_headers:
            if required not in headers:
                return jsonify({'error': f'Missing required column: {required}'}), 400

        # Get column indices
        name_idx = headers.index('姓名')
        phone_idx = headers.index('手机号')
        birthday_type_idx = headers.index('生日类型')
        gender_idx = headers.index('性别') if '性别' in headers else None
        notes_idx = headers.index('备注') if '备注' in headers else None

        lunar_month_idx = headers.index('农历月') if '农历月' in headers else None
        lunar_day_idx = headers.index('农历日') if '农历日' in headers else None
        lunar_year_idx = headers.index('农历年') if '农历年' in headers else None

        solar_month_idx = headers.index('阳历月') if '阳历月' in headers else None
        solar_day_idx = headers.index('阳历日') if '阳历日' in headers else None
        solar_year_idx = headers.index('阳历年') if '阳历年' in headers else None

        # Process rows
        success_count = 0
        error_count = 0
        errors = []

        for row_idx, row in enumerate(sheet.iter_rows(min_row=2, values_only=True), start=2):
            try:
                name = row[name_idx]
                phone = str(row[phone_idx]) if row[phone_idx] else None
                birthday_type = row[birthday_type_idx]

                if not all([name, phone, birthday_type]):
                    errors.append({
                        'row': row_idx,
                        'error': 'Missing required fields'
                    })
                    error_count += 1
                    continue

                # Normalize birthday_type
                if birthday_type in ['lunar', '农历', '阴历']:
                    birthday_type = 'lunar'
                elif birthday_type in ['solar', '阳历', '公历']:
                    birthday_type = 'solar'
                else:
                    errors.append({
                        'row': row_idx,
                        'error': f'Invalid birthday type: {birthday_type}'
                    })
                    error_count += 1
                    continue

                gender = row[gender_idx] if gender_idx is not None else 'U'
                if gender in ['男', 'M', 'm']:
                    gender = 'M'
                elif gender in ['女', 'F', 'f']:
                    gender = 'F'
                else:
                    gender = 'U'

                notes = row[notes_idx] if notes_idx is not None else None

                # Check if birthday already exists
                existing = Birthday.query.filter_by(
                    phone=phone,
                    organization_id=org_id
                ).first()

                if existing:
                    # Update existing
                    birthday = existing
                    birthday.name = name
                    birthday.gender = gender
                    birthday.birthday_type = birthday_type
                    birthday.notes = notes
                    birthday.last_modified_by = user_id
                else:
                    # Create new
                    birthday = Birthday(
                        name=name,
                        phone=phone,
                        gender=gender,
                        organization_id=org_id,
                        birthday_type=birthday_type,
                        notes=notes,
                        imported_by=user_id
                    )
                    db.session.add(birthday)

                # Set birthday dates
                if birthday_type == 'lunar':
                    if lunar_month_idx is None or lunar_day_idx is None:
                        errors.append({
                            'row': row_idx,
                            'error': 'Missing lunar month or day columns'
                        })
                        error_count += 1
                        continue

                    lunar_month = int(row[lunar_month_idx]) if row[lunar_month_idx] else None
                    lunar_day = int(row[lunar_day_idx]) if row[lunar_day_idx] else None
                    lunar_year = int(row[lunar_year_idx]) if lunar_year_idx and row[lunar_year_idx] else None

                    if not all([lunar_month, lunar_day]):
                        errors.append({
                            'row': row_idx,
                            'error': 'Missing lunar month or day'
                        })
                        error_count += 1
                        continue

                    birthday.lunar_month = lunar_month
                    birthday.lunar_day = lunar_day
                    birthday.lunar_year = lunar_year

                else:  # solar
                    if solar_month_idx is None or solar_day_idx is None:
                        errors.append({
                            'row': row_idx,
                            'error': 'Missing solar month or day columns'
                        })
                        error_count += 1
                        continue

                    solar_month = int(row[solar_month_idx]) if row[solar_month_idx] else None
                    solar_day = int(row[solar_day_idx]) if row[solar_day_idx] else None
                    solar_year = int(row[solar_year_idx]) if solar_year_idx and row[solar_year_idx] else None

                    if not all([solar_month, solar_day]):
                        errors.append({
                            'row': row_idx,
                            'error': 'Missing solar month or day'
                        })
                        error_count += 1
                        continue

                    birthday.solar_month = solar_month
                    birthday.solar_day = solar_day
                    birthday.solar_year = solar_year

                db.session.flush()

                # Delete existing yearly birthdays for this birthday
                if existing:
                    YearlyBirthday.query.filter_by(birthday_id=birthday.id).delete()

                success_count += 1

            except Exception as e:
                errors.append({
                    'row': row_idx,
                    'error': str(e)
                })
                error_count += 1

        db.session.commit()

        log_operation(
            user_id=user_id,
            operation_type='import',
            entity_type='birthday',
            description=f'Import Excel: {success_count} success, {error_count} errors'
        )

        return jsonify({
            'message': 'Import completed',
            'success_count': success_count,
            'error_count': error_count,
            'errors': errors
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to process Excel file: {str(e)}'}), 500


@bp.route('/template', methods=['GET'])
@jwt_required()
def download_template():
    """
    下载Excel导入模板
    """
    # Create workbook
    wb = Workbook()
    ws = wb.active
    ws.title = "生日信息模板"

    # Headers
    headers = [
        '姓名', '手机号', '生日类型', '性别',
        '农历月', '农历日', '农历年',
        '阳历月', '阳历日', '阳历年',
        '备注'
    ]
    ws.append(headers)

    # Example rows
    ws.append([
        '张三', '13800138000', 'lunar', 'M',
        7, 21, 1990,
        '', '', '',
        '示例：农历生日'
    ])
    ws.append([
        '李四', '13800138001', 'solar', 'F',
        '', '', '',
        10, 15, 1992,
        '示例：阳历生日'
    ])

    # Save to temp file
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.xlsx')
    wb.save(temp_file.name)
    temp_file.close()

    return send_file(
        temp_file.name,
        as_attachment=True,
        download_name='birthday_import_template.xlsx',
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )


@bp.route('/export', methods=['GET'])
@jwt_required()
@permission_required('can_export')
def export_excel():
    """
    导出生日信息为Excel
    """
    identity = get_jwt_identity()
    user_id = identity.get('user_id')
    org_id = identity.get('organization_id')

    year = request.args.get('year', type=int)

    # Create workbook
    wb = Workbook()

    if year:
        # Export yearly birthdays
        ws = wb.active
        ws.title = f"{year}年生日"

        # Headers
        headers = [
            '姓名', '手机号', '性别', '生日类型',
            f'{year}年阳历日期',
            '原始农历月日', '原始阳历月日',
            '是否调整', '备注'
        ]
        ws.append(headers)

        # Query data
        results = db.session.query(Birthday, YearlyBirthday).join(
            YearlyBirthday,
            Birthday.id == YearlyBirthday.birthday_id
        ).filter(
            Birthday.organization_id == org_id,
            YearlyBirthday.year == year
        ).order_by(
            YearlyBirthday.calculated_month,
            YearlyBirthday.calculated_day
        ).all()

        for birthday, yearly in results:
            original_lunar = f"{yearly.original_lunar_month}月{yearly.original_lunar_day}日" \
                if yearly.original_lunar_month else ''
            original_solar = f"{birthday.solar_month}月{birthday.solar_day}日" \
                if birthday.birthday_type == 'solar' else ''

            ws.append([
                birthday.name,
                birthday.phone,
                birthday.gender,
                '农历' if birthday.birthday_type == 'lunar' else '阳历',
                f"{yearly.calculated_month}月{yearly.calculated_day}日",
                original_lunar,
                original_solar,
                '是' if yearly.is_adjusted else '否',
                birthday.notes or ''
            ])

    else:
        # Export all birthdays
        ws = wb.active
        ws.title = "所有生日信息"

        # Headers
        headers = [
            '姓名', '手机号', '性别', '生日类型',
            '农历月', '农历日', '农历年',
            '阳历月', '阳历日', '阳历年',
            '备注'
        ]
        ws.append(headers)

        # Query data
        birthdays = Birthday.query.filter_by(organization_id=org_id).order_by(Birthday.name).all()

        for birthday in birthdays:
            ws.append([
                birthday.name,
                birthday.phone,
                birthday.gender,
                '农历' if birthday.birthday_type == 'lunar' else '阳历',
                birthday.lunar_month or '',
                birthday.lunar_day or '',
                birthday.lunar_year or '',
                birthday.solar_month or '',
                birthday.solar_day or '',
                birthday.solar_year or '',
                birthday.notes or ''
            ])

    # Save to temp file
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.xlsx')
    wb.save(temp_file.name)
    temp_file.close()

    log_operation(
        user_id=user_id,
        operation_type='export',
        entity_type='birthday',
        description=f'Export birthdays to Excel (year={year})'
    )

    filename = f'birthdays_{year}.xlsx' if year else 'birthdays_all.xlsx'

    return send_file(
        temp_file.name,
        as_attachment=True,
        download_name=filename,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
