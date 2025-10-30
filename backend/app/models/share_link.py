from . import db
from datetime import datetime
import secrets

class ShareLink(db.Model):
    """分享链接模型"""
    __tablename__ = 'share_links'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)

    # Share code (random string)
    share_code = db.Column(db.String(50), unique=True, nullable=False, index=True)

    # Organization
    organization_id = db.Column(db.Integer, db.ForeignKey('organizations.id'), nullable=False, index=True)

    # Creator
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)

    # Share type: view_only, can_edit, calendar
    share_type = db.Column(db.String(20), default='view_only', nullable=False)

    # Expiration
    expires_at = db.Column(db.DateTime, nullable=True)

    # Access limit
    max_access_count = db.Column(db.Integer, nullable=True)
    access_count = db.Column(db.Integer, default=0, nullable=False)

    # Status
    is_active = db.Column(db.Boolean, default=True, nullable=False)

    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    @staticmethod
    def generate_share_code():
        """生成随机分享码"""
        return secrets.token_urlsafe(16)

    def is_expired(self):
        """检查是否过期"""
        if self.expires_at and datetime.utcnow() > self.expires_at:
            return True
        if self.max_access_count and self.access_count >= self.max_access_count:
            return True
        return False

    def increment_access(self):
        """增加访问次数"""
        self.access_count += 1
        db.session.commit()

    def to_dict(self):
        return {
            'id': self.id,
            'share_code': self.share_code,
            'organization_id': self.organization_id,
            'created_by': self.created_by,
            'share_type': self.share_type,
            'expires_at': self.expires_at.isoformat() if self.expires_at else None,
            'max_access_count': self.max_access_count,
            'access_count': self.access_count,
            'is_active': self.is_active,
            'is_expired': self.is_expired(),
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

    def __repr__(self):
        return f'<ShareLink {self.share_code}>'
