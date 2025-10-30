from . import db
from datetime import datetime
import json

class OperationLog(db.Model):
    """操作日志模型"""
    __tablename__ = 'operation_logs'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)

    # User who performed the operation
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)

    # Operation type: import, create, update, delete, export, login, etc.
    operation_type = db.Column(db.String(50), nullable=False, index=True)

    # Entity type: birthday, user, organization, etc.
    entity_type = db.Column(db.String(50), nullable=False, index=True)

    # Entity ID (if applicable)
    entity_id = db.Column(db.Integer, nullable=True, index=True)

    # Description
    description = db.Column(db.Text, nullable=True)

    # Before/After values (JSON)
    before_value = db.Column(db.Text, nullable=True)
    after_value = db.Column(db.Text, nullable=True)

    # IP Address
    ip_address = db.Column(db.String(50), nullable=True)

    # Timestamp
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False, index=True)

    def set_before_value(self, value):
        """设置操作前的值"""
        self.before_value = json.dumps(value, ensure_ascii=False) if value else None

    def set_after_value(self, value):
        """设置操作后的值"""
        self.after_value = json.dumps(value, ensure_ascii=False) if value else None

    def get_before_value(self):
        """获取操作前的值"""
        return json.loads(self.before_value) if self.before_value else None

    def get_after_value(self):
        """获取操作后的值"""
        return json.loads(self.after_value) if self.after_value else None

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'operation_type': self.operation_type,
            'entity_type': self.entity_type,
            'entity_id': self.entity_id,
            'description': self.description,
            'before_value': self.get_before_value(),
            'after_value': self.get_after_value(),
            'ip_address': self.ip_address,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

    def __repr__(self):
        return f'<OperationLog {self.operation_type} on {self.entity_type}>'
