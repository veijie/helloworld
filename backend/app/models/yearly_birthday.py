from . import db
from datetime import datetime

class YearlyBirthday(db.Model):
    """年度生日缓存模型"""
    __tablename__ = 'yearly_birthdays'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)

    # Reference to birthday
    birthday_id = db.Column(db.Integer, db.ForeignKey('birthdays.id'), nullable=False, index=True)

    # Year
    year = db.Column(db.Integer, nullable=False, index=True)

    # Calculated solar date for this year
    calculated_month = db.Column(db.Integer, nullable=False)  # 1-12
    calculated_day = db.Column(db.Integer, nullable=False)    # 1-31

    # Original lunar info (if applicable)
    original_lunar_month = db.Column(db.Integer, nullable=True)
    original_lunar_day = db.Column(db.Integer, nullable=True)

    # Adjustment info
    is_adjusted = db.Column(db.Boolean, default=False, nullable=False)
    adjustment_note = db.Column(db.String(255), nullable=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    # Unique constraint: birthday_id + year
    __table_args__ = (
        db.UniqueConstraint('birthday_id', 'year', name='uix_birthday_year'),
        db.Index('idx_year_month_day', 'year', 'calculated_month', 'calculated_day'),
    )

    def to_dict(self):
        return {
            'id': self.id,
            'birthday_id': self.birthday_id,
            'year': self.year,
            'calculated_month': self.calculated_month,
            'calculated_day': self.calculated_day,
            'original_lunar_month': self.original_lunar_month,
            'original_lunar_day': self.original_lunar_day,
            'is_adjusted': self.is_adjusted,
            'adjustment_note': self.adjustment_note,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

    def __repr__(self):
        return f'<YearlyBirthday {self.year}-{self.calculated_month:02d}-{self.calculated_day:02d}>'
