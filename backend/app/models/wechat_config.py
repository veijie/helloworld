from . import db
from datetime import datetime

class WechatConfig(db.Model):
    """微信配置模型"""
    __tablename__ = 'wechat_configs'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)

    # Organization
    organization_id = db.Column(db.Integer, db.ForeignKey('organizations.id'), unique=True, nullable=False, index=True)

    # WeChat App credentials
    app_id = db.Column(db.String(100), nullable=False)
    app_secret = db.Column(db.String(100), nullable=False)

    # OAuth2 settings
    redirect_uri = db.Column(db.String(500), nullable=True)

    # Is enabled
    is_enabled = db.Column(db.Boolean, default=True, nullable=False)

    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    def to_dict(self, include_secret=False):
        result = {
            'id': self.id,
            'organization_id': self.organization_id,
            'app_id': self.app_id,
            'redirect_uri': self.redirect_uri,
            'is_enabled': self.is_enabled,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

        if include_secret:
            result['app_secret'] = self.app_secret

        return result

    def __repr__(self):
        return f'<WechatConfig for Org {self.organization_id}>'
