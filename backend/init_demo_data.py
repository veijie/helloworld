"""
初始化演示数据脚本
"""
from datetime import datetime, timedelta
from app.database import SessionLocal, init_db
from app.models import Tenant, User, InventoryRecord
from app.auth import get_password_hash
import random

def init_demo_data():
    """初始化演示数据"""
    db = SessionLocal()

    try:
        # 检查是否已有数据
        existing_tenant = db.query(Tenant).first()
        if existing_tenant:
            print("数据库已有数据，跳过初始化")
            return

        # 创建租户
        tenant = Tenant(
            name="demo",
            display_name="演示公司",
            is_active=True
        )
        db.add(tenant)
        db.flush()

        # 创建用户
        user = User(
            tenant_id=tenant.id,
            username="demo",
            email="demo@example.com",
            hashed_password=get_password_hash("demo123"),
            full_name="演示用户",
            is_active=True,
            is_admin=True
        )
        db.add(user)
        db.flush()

        # 创建示例产品
        products = [
            {"code": "P001", "name": "iPhone 15 Pro", "category": "电子产品"},
            {"code": "P002", "name": "MacBook Pro", "category": "电子产品"},
            {"code": "P003", "name": "AirPods Pro", "category": "电子产品"},
            {"code": "P004", "name": "保温杯", "category": "日用品"},
            {"code": "P005", "name": "笔记本", "category": "办公用品"},
        ]

        # 生成最近30天的数据
        base_date = datetime.now() - timedelta(days=30)

        for day in range(30):
            current_date = base_date + timedelta(days=day)

            for product in products:
                # 生成基础数据（带一定随机性）
                base_purchase = random.randint(50, 200)
                base_sales = random.randint(40, 180)

                # 随机注入一些异常
                is_anomaly = random.random() < 0.1  # 10%概率出现异常

                if is_anomaly:
                    # 创建异常数据
                    if random.random() < 0.5:
                        # 销量异常高
                        sales_qty = base_sales * random.uniform(2.5, 4)
                    else:
                        # 销量异常低
                        sales_qty = base_sales * random.uniform(0.1, 0.3)
                else:
                    sales_qty = base_sales + random.randint(-10, 10)

                purchase_qty = base_purchase + random.randint(-20, 20)
                inventory_qty = max(0, random.randint(50, 300))

                # 单价
                if product["category"] == "电子产品":
                    unit_price = random.uniform(800, 1200)
                elif product["category"] == "日用品":
                    unit_price = random.uniform(20, 50)
                else:
                    unit_price = random.uniform(5, 15)

                record = InventoryRecord(
                    tenant_id=tenant.id,
                    record_date=current_date,
                    product_code=product["code"],
                    product_name=product["name"],
                    category=product["category"],
                    purchase_quantity=purchase_qty,
                    purchase_amount=purchase_qty * unit_price * 0.7,  # 进货价
                    sales_quantity=sales_qty,
                    sales_amount=sales_qty * unit_price,
                    transfer_in=0,
                    transfer_out=0,
                    inventory_quantity=inventory_qty,
                    inventory_amount=inventory_qty * unit_price * 0.7,
                    data_source="系统初始化"
                )
                db.add(record)

        db.commit()
        print("演示数据初始化成功！")
        print("\n登录信息：")
        print("用户名: demo")
        print("密码: demo123")

    except Exception as e:
        db.rollback()
        print(f"初始化失败: {str(e)}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    print("初始化数据库...")
    init_db()
    print("初始化演示数据...")
    init_demo_data()
