from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Optional, List


# 租户schemas
class TenantBase(BaseModel):
    name: str
    display_name: str


class TenantCreate(TenantBase):
    pass


class Tenant(TenantBase):
    id: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


# 用户schemas
class UserBase(BaseModel):
    username: str
    email: EmailStr
    full_name: Optional[str] = None


class UserCreate(UserBase):
    password: str
    tenant_id: int


class UserLogin(BaseModel):
    username: str
    password: str


class User(UserBase):
    id: int
    tenant_id: int
    is_active: bool
    is_admin: bool
    created_at: datetime

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    username: Optional[str] = None
    tenant_id: Optional[int] = None


# 进销调存记录schemas
class InventoryRecordBase(BaseModel):
    record_date: datetime
    product_code: str
    product_name: str
    category: Optional[str] = None
    purchase_quantity: float = 0
    purchase_amount: float = 0
    sales_quantity: float = 0
    sales_amount: float = 0
    transfer_in: float = 0
    transfer_out: float = 0
    inventory_quantity: float = 0
    inventory_amount: float = 0
    notes: Optional[str] = None


class InventoryRecordCreate(InventoryRecordBase):
    pass


class InventoryRecord(InventoryRecordBase):
    id: int
    tenant_id: int
    data_source: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


# 异常分析schemas
class AnomalyAnalysisBase(BaseModel):
    anomaly_type: str
    severity: str
    metric_name: str
    metric_value: Optional[float] = None
    expected_value: Optional[float] = None
    deviation: Optional[float] = None
    z_score: Optional[float] = None
    ai_analysis: Optional[str] = None
    suggestions: Optional[List[str]] = None


class AnomalyAnalysis(AnomalyAnalysisBase):
    id: int
    tenant_id: int
    record_id: int
    detected_at: datetime
    is_confirmed: bool
    is_resolved: bool

    class Config:
        from_attributes = True


# 数据导入schemas
class ImportStats(BaseModel):
    total_records: int
    successful: int
    failed: int
    anomalies_detected: int


# 统计分析schemas
class MetricStats(BaseModel):
    metric_name: str
    current_value: float
    previous_value: Optional[float] = None
    change_rate: Optional[float] = None
    trend: str  # up/down/stable


class DashboardStats(BaseModel):
    total_sales: float
    total_purchase: float
    total_inventory: float
    anomaly_count: int
    recent_anomalies: List[AnomalyAnalysis]
    metrics: List[MetricStats]
