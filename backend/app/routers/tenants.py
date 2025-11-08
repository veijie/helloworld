from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app import models, schemas
from app.database import get_db
from app.auth import get_current_active_user

router = APIRouter(prefix="/tenants", tags=["租户管理"])


@router.post("/", response_model=schemas.Tenant, status_code=201)
def create_tenant(tenant: schemas.TenantCreate, db: Session = Depends(get_db)):
    """创建租户"""
    # 检查租户名是否已存在
    db_tenant = db.query(models.Tenant).filter(models.Tenant.name == tenant.name).first()
    if db_tenant:
        raise HTTPException(status_code=400, detail="租户名已存在")

    db_tenant = models.Tenant(**tenant.model_dump())
    db.add(db_tenant)
    db.commit()
    db.refresh(db_tenant)
    return db_tenant


@router.get("/", response_model=List[schemas.Tenant])
def list_tenants(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_active_user)
):
    """获取租户列表"""
    if not current_user.is_admin:
        # 非管理员只能看到自己的租户
        tenant = db.query(models.Tenant).filter(
            models.Tenant.id == current_user.tenant_id
        ).first()
        return [tenant] if tenant else []

    tenants = db.query(models.Tenant).offset(skip).limit(limit).all()
    return tenants


@router.get("/{tenant_id}", response_model=schemas.Tenant)
def get_tenant(
    tenant_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_active_user)
):
    """获取租户详情"""
    tenant = db.query(models.Tenant).filter(models.Tenant.id == tenant_id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="租户不存在")

    # 权限检查
    if not current_user.is_admin and current_user.tenant_id != tenant_id:
        raise HTTPException(status_code=403, detail="无权访问此租户")

    return tenant
