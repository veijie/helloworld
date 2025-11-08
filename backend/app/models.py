from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, Boolean, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class Tenant(Base):
    """租户模型"""
    __tablename__ = "tenants"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False, index=True)
    display_name = Column(String(200), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 关系
    users = relationship("User", back_populates="tenant")
    inventory_records = relationship("InventoryRecord", back_populates="tenant")


class User(Base):
    """用户模型"""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id"), nullable=False, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=False)
    hashed_password = Column(String(200), nullable=False)
    full_name = Column(String(100))
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # 关系
    tenant = relationship("Tenant", back_populates="users")


class InventoryRecord(Base):
    """进销调存记录模型"""
    __tablename__ = "inventory_records"

    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id"), nullable=False, index=True)

    # 基本信息
    record_date = Column(DateTime, nullable=False, index=True)
    product_code = Column(String(100), nullable=False, index=True)
    product_name = Column(String(200), nullable=False)
    category = Column(String(100), index=True)

    # 进销调存数据
    purchase_quantity = Column(Float, default=0)  # 进货量
    purchase_amount = Column(Float, default=0)    # 进货金额
    sales_quantity = Column(Float, default=0)     # 销售量
    sales_amount = Column(Float, default=0)       # 销售金额
    transfer_in = Column(Float, default=0)        # 调入量
    transfer_out = Column(Float, default=0)       # 调出量
    inventory_quantity = Column(Float, default=0)  # 库存量
    inventory_amount = Column(Float, default=0)    # 库存金额

    # 元数据
    data_source = Column(String(100))  # 数据来源（手动/导入/API）
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 关系
    tenant = relationship("Tenant", back_populates="inventory_records")
    anomalies = relationship("AnomalyAnalysis", back_populates="record")


class AnomalyAnalysis(Base):
    """异常分析模型"""
    __tablename__ = "anomaly_analyses"

    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id"), nullable=False, index=True)
    record_id = Column(Integer, ForeignKey("inventory_records.id"), nullable=False, index=True)

    # 异常信息
    anomaly_type = Column(String(100), nullable=False)  # 异常类型
    severity = Column(String(20), nullable=False)  # 严重程度: low/medium/high
    metric_name = Column(String(100), nullable=False)  # 指标名称
    metric_value = Column(Float)  # 指标值
    expected_value = Column(Float)  # 期望值
    deviation = Column(Float)  # 偏差
    z_score = Column(Float)  # Z分数

    # AI分析结果
    ai_analysis = Column(Text)  # AI分析说明
    suggestions = Column(JSON)  # 改进建议列表

    # 元数据
    detected_at = Column(DateTime, default=datetime.utcnow)
    is_confirmed = Column(Boolean, default=False)  # 是否已确认
    is_resolved = Column(Boolean, default=False)   # 是否已解决

    # 关系
    record = relationship("InventoryRecord", back_populates="anomalies")
