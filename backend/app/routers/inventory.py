from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
import pandas as pd
import io
from app import models, schemas
from app.database import get_db
from app.auth import get_current_active_user
from app.services.anomaly_detector import AnomalyDetector
from app.config import get_settings

settings = get_settings()
router = APIRouter(prefix="/inventory", tags=["进销调存"])


@router.post("/records", response_model=schemas.InventoryRecord, status_code=201)
def create_record(
    record: schemas.InventoryRecordCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_active_user)
):
    """创建进销调存记录"""
    db_record = models.InventoryRecord(
        **record.model_dump(),
        tenant_id=current_user.tenant_id,
        data_source="手动录入"
    )
    db.add(db_record)
    db.commit()
    db.refresh(db_record)

    # 异常检测
    detector = AnomalyDetector(db, current_user.tenant_id)
    anomalies = detector.detect_anomalies(db_record)

    # 保存异常
    for anomaly_data in anomalies:
        anomaly = models.AnomalyAnalysis(
            tenant_id=current_user.tenant_id,
            record_id=db_record.id,
            **anomaly_data
        )
        db.add(anomaly)

    db.commit()
    return db_record


@router.get("/records", response_model=List[schemas.InventoryRecord])
def list_records(
    skip: int = 0,
    limit: int = 100,
    product_code: Optional[str] = None,
    category: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_active_user)
):
    """获取进销调存记录列表"""
    query = db.query(models.InventoryRecord).filter(
        models.InventoryRecord.tenant_id == current_user.tenant_id
    )

    if product_code:
        query = query.filter(models.InventoryRecord.product_code == product_code)
    if category:
        query = query.filter(models.InventoryRecord.category == category)
    if start_date:
        query = query.filter(models.InventoryRecord.record_date >= start_date)
    if end_date:
        query = query.filter(models.InventoryRecord.record_date <= end_date)

    records = query.order_by(models.InventoryRecord.record_date.desc()).offset(skip).limit(limit).all()
    return records


@router.post("/import", response_model=schemas.ImportStats)
async def import_records(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_active_user)
):
    """从Excel/CSV导入数据"""
    if not file.filename.endswith(('.xlsx', '.xls', '.csv')):
        raise HTTPException(status_code=400, detail="仅支持Excel或CSV文件")

    try:
        # 读取文件
        contents = await file.read()
        if file.filename.endswith('.csv'):
            df = pd.read_csv(io.BytesIO(contents))
        else:
            df = pd.read_excel(io.BytesIO(contents))

        # 数据验证和转换
        required_columns = ['record_date', 'product_code', 'product_name']
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            raise HTTPException(
                status_code=400,
                detail=f"缺少必需的列: {', '.join(missing_columns)}"
            )

        total = len(df)
        successful = 0
        failed = 0
        anomalies_detected = 0

        detector = AnomalyDetector(db, current_user.tenant_id)

        # 批量导入
        for _, row in df.iterrows():
            try:
                # 创建记录
                record_data = {
                    'record_date': pd.to_datetime(row['record_date']),
                    'product_code': str(row['product_code']),
                    'product_name': str(row['product_name']),
                    'category': str(row.get('category', '')),
                    'purchase_quantity': float(row.get('purchase_quantity', 0)),
                    'purchase_amount': float(row.get('purchase_amount', 0)),
                    'sales_quantity': float(row.get('sales_quantity', 0)),
                    'sales_amount': float(row.get('sales_amount', 0)),
                    'transfer_in': float(row.get('transfer_in', 0)),
                    'transfer_out': float(row.get('transfer_out', 0)),
                    'inventory_quantity': float(row.get('inventory_quantity', 0)),
                    'inventory_amount': float(row.get('inventory_amount', 0)),
                    'notes': str(row.get('notes', '')),
                }

                db_record = models.InventoryRecord(
                    **record_data,
                    tenant_id=current_user.tenant_id,
                    data_source="Excel导入"
                )
                db.add(db_record)
                db.flush()

                # 异常检测
                anomalies = detector.detect_anomalies(db_record)
                anomalies_detected += len(anomalies)

                for anomaly_data in anomalies:
                    anomaly = models.AnomalyAnalysis(
                        tenant_id=current_user.tenant_id,
                        record_id=db_record.id,
                        **anomaly_data
                    )
                    db.add(anomaly)

                successful += 1

            except Exception as e:
                print(f"导入记录失败: {str(e)}")
                failed += 1

        db.commit()

        return schemas.ImportStats(
            total_records=total,
            successful=successful,
            failed=failed,
            anomalies_detected=anomalies_detected
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"导入失败: {str(e)}")


@router.get("/anomalies", response_model=List[schemas.AnomalyAnalysis])
def list_anomalies(
    skip: int = 0,
    limit: int = 100,
    severity: Optional[str] = None,
    is_resolved: Optional[bool] = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_active_user)
):
    """获取异常列表"""
    query = db.query(models.AnomalyAnalysis).filter(
        models.AnomalyAnalysis.tenant_id == current_user.tenant_id
    )

    if severity:
        query = query.filter(models.AnomalyAnalysis.severity == severity)
    if is_resolved is not None:
        query = query.filter(models.AnomalyAnalysis.is_resolved == is_resolved)

    anomalies = query.order_by(models.AnomalyAnalysis.detected_at.desc()).offset(skip).limit(limit).all()
    return anomalies


@router.get("/dashboard", response_model=schemas.DashboardStats)
def get_dashboard_stats(
    days: int = 30,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_active_user)
):
    """获取仪表盘统计数据"""
    from datetime import timedelta
    from sqlalchemy import func

    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)

    # 总计统计
    stats = db.query(
        func.sum(models.InventoryRecord.sales_amount).label('total_sales'),
        func.sum(models.InventoryRecord.purchase_amount).label('total_purchase'),
        func.sum(models.InventoryRecord.inventory_amount).label('total_inventory'),
    ).filter(
        models.InventoryRecord.tenant_id == current_user.tenant_id,
        models.InventoryRecord.record_date >= start_date
    ).first()

    # 异常数量
    anomaly_count = db.query(func.count(models.AnomalyAnalysis.id)).filter(
        models.AnomalyAnalysis.tenant_id == current_user.tenant_id,
        models.AnomalyAnalysis.detected_at >= start_date,
        models.AnomalyAnalysis.is_resolved == False
    ).scalar()

    # 最近异常
    recent_anomalies = db.query(models.AnomalyAnalysis).filter(
        models.AnomalyAnalysis.tenant_id == current_user.tenant_id,
        models.AnomalyAnalysis.is_resolved == False
    ).order_by(models.AnomalyAnalysis.detected_at.desc()).limit(5).all()

    # 指标趋势
    metrics = []
    for metric_name, field in [
        ('销售额', 'sales_amount'),
        ('进货额', 'purchase_amount'),
        ('库存额', 'inventory_amount')
    ]:
        # 当前周期
        current = db.query(func.sum(getattr(models.InventoryRecord, field))).filter(
            models.InventoryRecord.tenant_id == current_user.tenant_id,
            models.InventoryRecord.record_date >= start_date
        ).scalar() or 0

        # 上一周期
        previous_start = start_date - timedelta(days=days)
        previous = db.query(func.sum(getattr(models.InventoryRecord, field))).filter(
            models.InventoryRecord.tenant_id == current_user.tenant_id,
            models.InventoryRecord.record_date >= previous_start,
            models.InventoryRecord.record_date < start_date
        ).scalar() or 0

        # 计算变化率
        change_rate = ((current - previous) / previous * 100) if previous > 0 else 0
        trend = 'up' if change_rate > 5 else ('down' if change_rate < -5 else 'stable')

        metrics.append(schemas.MetricStats(
            metric_name=metric_name,
            current_value=current,
            previous_value=previous,
            change_rate=change_rate,
            trend=trend
        ))

    return schemas.DashboardStats(
        total_sales=stats.total_sales or 0,
        total_purchase=stats.total_purchase or 0,
        total_inventory=stats.total_inventory or 0,
        anomaly_count=anomaly_count or 0,
        recent_anomalies=recent_anomalies,
        metrics=metrics
    )
