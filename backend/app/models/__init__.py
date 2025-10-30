from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

# Import all models
from .organization import Organization
from .user import User
from .birthday import Birthday
from .yearly_birthday import YearlyBirthday
from .permission import Permission
from .operation_log import OperationLog
from .share_link import ShareLink
from .wechat_config import WechatConfig

__all__ = [
    'db',
    'Organization',
    'User',
    'Birthday',
    'YearlyBirthday',
    'Permission',
    'OperationLog',
    'ShareLink',
    'WechatConfig'
]
