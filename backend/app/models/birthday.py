from . import db
from datetime import datetime

class Birthday(db.Model):
    """生日信息模型"""
    __tablename__ = 'birthdays'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)

    # Basic info
    name = db.Column(db.String(100), nullable=False, index=True)
    phone = db.Column(db.String(20), nullable=False, index=True)
    gender = db.Column(db.String(1), default='U', nullable=False)  # M/F/U

    # Organization
    organization_id = db.Column(db.Integer, db.ForeignKey('organizations.id'), nullable=False, index=True)

    # Birthday type: lunar or solar
    birthday_type = db.Column(db.String(10), nullable=False)  # lunar/solar

    # Lunar birthday
    lunar_month = db.Column(db.Integer, nullable=True)  # 1-12
    lunar_day = db.Column(db.Integer, nullable=True)    # 1-30
    lunar_year = db.Column(db.Integer, nullable=True)   # Optional

    # Solar birthday
    solar_month = db.Column(db.Integer, nullable=True)  # 1-12
    solar_day = db.Column(db.Integer, nullable=True)    # 1-31
    solar_year = db.Column(db.Integer, nullable=True)   # Optional

    # Metadata
    notes = db.Column(db.Text, nullable=True)
    imported_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    last_modified_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True, index=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Unique constraint: phone + organization_id
    __table_args__ = (
        db.UniqueConstraint('phone', 'organization_id', name='uix_birthday_phone_org'),
    )

    # Relationships
    yearly_birthdays = db.relationship('YearlyBirthday', backref='birthday', lazy='dynamic', cascade='all, delete-orphan')

    def to_dict(self, include_yearly=False):
        result = {
            'id': self.id,
            'name': self.name,
            'phone': self.phone,
            'gender': self.gender,
            'organization_id': self.organization_id,
            'birthday_type': self.birthday_type,
            'lunar_month': self.lunar_month,
            'lunar_day': self.lunar_day,
            'lunar_year': self.lunar_year,
            'solar_month': self.solar_month,
            'solar_day': self.solar_day,
            'solar_year': self.solar_year,
            'notes': self.notes,
            'imported_by': self.imported_by,
            'last_modified_by': self.last_modified_by,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

        if include_yearly:
            result['yearly_birthdays'] = [yb.to_dict() for yb in self.yearly_birthdays]

        return result

    def __repr__(self):
        return f'<Birthday {self.name} ({self.phone})>'
