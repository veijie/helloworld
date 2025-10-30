from . import db
from datetime import datetime

class Permission(db.Model):
    """权限模型"""
    __tablename__ = 'permissions'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)

    # User reference
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)

    # Permission name
    # can_view, can_import, can_edit, can_delete, can_export, can_manage_users, can_share
    permission_name = db.Column(db.String(50), nullable=False)

    # Is granted
    is_granted = db.Column(db.Boolean, default=True, nullable=False)

    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Unique constraint: user_id + permission_name
    __table_args__ = (
        db.UniqueConstraint('user_id', 'permission_name', name='uix_user_permission'),
    )

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'permission_name': self.permission_name,
            'is_granted': self.is_granted,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

    def __repr__(self):
        return f'<Permission {self.permission_name} for User {self.user_id}>'
