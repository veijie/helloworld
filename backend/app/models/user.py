from . import db
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

class User(db.Model):
    """用户模型"""
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    phone = db.Column(db.String(20), nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=True)
    nickname = db.Column(db.String(100), nullable=True)
    avatar_url = db.Column(db.String(500), nullable=True)

    # WeChat info
    wechat_openid = db.Column(db.String(100), unique=True, nullable=True, index=True)
    wechat_unionid = db.Column(db.String(100), unique=True, nullable=True, index=True)

    # Organization
    organization_id = db.Column(db.Integer, db.ForeignKey('organizations.id'), nullable=False, index=True)

    # Role: admin, member, guest
    role = db.Column(db.String(20), default='member', nullable=False)

    # Status
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    last_login = db.Column(db.DateTime, nullable=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Unique constraint: phone + organization_id
    __table_args__ = (
        db.UniqueConstraint('phone', 'organization_id', name='uix_phone_org'),
    )

    # Relationships
    permissions = db.relationship('Permission', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    imported_birthdays = db.relationship('Birthday', foreign_keys='Birthday.imported_by', backref='importer', lazy='dynamic')
    modified_birthdays = db.relationship('Birthday', foreign_keys='Birthday.last_modified_by', backref='modifier', lazy='dynamic')
    operation_logs = db.relationship('OperationLog', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    share_links = db.relationship('ShareLink', backref='creator', lazy='dynamic', cascade='all, delete-orphan')

    def set_password(self, password):
        """设置密码"""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """检查密码"""
        if not self.password_hash:
            return False
        return check_password_hash(self.password_hash, password)

    def has_permission(self, permission_name):
        """检查用户是否有指定权限"""
        if self.role == 'admin':
            return True

        perm = self.permissions.filter_by(permission_name=permission_name).first()
        return perm is not None and perm.is_granted

    def to_dict(self, include_permissions=False):
        result = {
            'id': self.id,
            'phone': self.phone,
            'nickname': self.nickname,
            'avatar_url': self.avatar_url,
            'organization_id': self.organization_id,
            'role': self.role,
            'is_active': self.is_active,
            'last_login': self.last_login.isoformat() if self.last_login else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

        if include_permissions:
            result['permissions'] = [p.to_dict() for p in self.permissions]

        return result

    def __repr__(self):
        return f'<User {self.phone}>'
