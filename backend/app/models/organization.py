from . import db
from datetime import datetime

class Organization(db.Model):
    """组织/企业模型"""
    __tablename__ = 'organizations'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), unique=True, nullable=False, index=True)
    description = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    users = db.relationship('User', backref='organization', lazy='dynamic', cascade='all, delete-orphan')
    birthdays = db.relationship('Birthday', backref='organization', lazy='dynamic', cascade='all, delete-orphan')
    share_links = db.relationship('ShareLink', backref='organization', lazy='dynamic', cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'user_count': self.users.count(),
            'birthday_count': self.birthdays.count()
        }

    def __repr__(self):
        return f'<Organization {self.name}>'
