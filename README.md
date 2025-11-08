# 智能BI框架 - MVP版本

一个支持进销调存数据分析、AI异常检测和多租户模式的智能BI框架。

## 功能特性

### 核心功能
- ✅ **多租户支持**: 完整的租户隔离，支持多组织使用
- ✅ **用户认证**: JWT Token认证，安全可靠
- ✅ **进销调存管理**: 支持进货、销售、调拨、库存数据管理
- ✅ **数据导入**: 支持Excel和CSV文件批量导入
- ✅ **智能异常检测**:
  - 基于统计的异常检测（Z-Score）
  - 基于业务规则的异常检测
  - AI辅助分析（可选集成Claude API）
- ✅ **可视化仪表盘**: 实时展示关键指标和趋势
- ✅ **异常分析报告**: 详细的异常原因分析和改进建议

### 技术栈

**后端**
- Python 3.9+
- FastAPI (高性能异步Web框架)
- SQLAlchemy (ORM)
- SQLite/PostgreSQL (数据库)
- Pandas & NumPy (数据分析)
- Anthropic Claude API (可选，AI分析)

**前端**
- React 18
- TypeScript
- Ant Design 5 (UI组件库)
- Recharts (图表库)
- Vite (构建工具)

## 项目结构

```
helloworld/
├── backend/                # 后端代码
│   ├── app/
│   │   ├── routers/       # API路由
│   │   ├── services/      # 业务逻辑服务
│   │   ├── models.py      # 数据模型
│   │   ├── schemas.py     # Pydantic模型
│   │   ├── auth.py        # 认证相关
│   │   ├── config.py      # 配置管理
│   │   └── database.py    # 数据库连接
│   ├── main.py            # 应用入口
│   ├── init_demo_data.py  # 演示数据初始化
│   └── requirements.txt   # Python依赖
├── frontend/              # 前端代码
│   ├── src/
│   │   ├── pages/        # 页面组件
│   │   ├── components/   # 公共组件
│   │   ├── contexts/     # React Context
│   │   └── App.tsx       # 主应用
│   └── package.json      # Node依赖
└── README.md             # 项目文档
```

## 快速开始

### 环境要求
- Python 3.9+
- Node.js 18+
- pip
- npm 或 yarn

### 1. 后端设置

```bash
# 进入后端目录
cd backend

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 配置环境变量（可选）
cp .env.example .env
# 编辑 .env 文件，配置数据库和API密钥

# 初始化数据库和演示数据
python init_demo_data.py

# 启动后端服务
python main.py
```

后端服务将在 http://localhost:8000 启动

API文档: http://localhost:8000/docs

### 2. 前端设置

```bash
# 打开新终端，进入前端目录
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

前端应用将在 http://localhost:3000 启动

### 3. 登录系统

使用演示账号登录：
- 用户名: `demo`
- 密码: `demo123`

## 使用指南

### 数据导入

1. 进入"数据导入"页面
2. 下载导入模板（CSV格式）
3. 填写数据（必填：日期、产品代码、产品名称）
4. 上传文件进行导入
5. 系统自动进行异常检测和分析

### 异常检测类型

**统计异常**
- 基于历史数据的Z-Score分析
- 自动检测偏离正常范围的指标
- 计算偏差百分比和期望值

**业务规则异常**
- 负库存检测
- 销售量超过可用库存
- 异常价格检测
- 数据完整性检查

### 仪表盘指标

- 总销售额：近30天总销售金额
- 总进货额：近30天总进货金额
- 总库存额：当前总库存价值
- 未处理异常：待处理的异常数量
- 关键指标趋势：与上一周期对比分析

## API文档

启动后端服务后，访问以下地址查看完整API文档：
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### 主要API端点

```
POST   /api/v1/auth/login          # 用户登录
POST   /api/v1/auth/register       # 用户注册
GET    /api/v1/auth/me             # 获取当前用户信息

GET    /api/v1/tenants             # 获取租户列表
POST   /api/v1/tenants             # 创建租户

GET    /api/v1/inventory/records   # 获取进销调存记录
POST   /api/v1/inventory/records   # 创建记录
POST   /api/v1/inventory/import    # 批量导入数据

GET    /api/v1/inventory/anomalies # 获取异常列表
GET    /api/v1/inventory/dashboard # 获取仪表盘数据
```

## 配置说明

### 后端配置 (.env)

```bash
# API配置
API_HOST=0.0.0.0
API_PORT=8000

# 安全配置
SECRET_KEY=your-secret-key-change-this-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440

# 数据库配置
DATABASE_URL=sqlite:///./bi_framework.db
# 生产环境建议使用PostgreSQL:
# DATABASE_URL=postgresql://user:password@localhost/dbname

# Anthropic API配置（可选，用于高级AI分析）
ANTHROPIC_API_KEY=your-api-key

# 异常检测阈值
ANOMALY_Z_SCORE_THRESHOLD=2.5
ANOMALY_MIN_DATA_POINTS=5
```

### 数据库迁移到PostgreSQL

```bash
# 安装PostgreSQL驱动
pip install psycopg2-binary

# 修改 .env 中的 DATABASE_URL
DATABASE_URL=postgresql://username:password@localhost:5432/bi_framework

# 重新初始化数据库
python init_demo_data.py
```

## 异常检测算法说明

### Z-Score统计检测

系统使用Z-Score算法检测数值异常：

```
Z = (X - μ) / σ

其中：
- X: 当前值
- μ: 历史平均值
- σ: 标准差
```

当 |Z| > 2.5 时，判定为异常。

严重程度分级：
- 低 (low): 2.5 < |Z| ≤ 3
- 中 (medium): 3 < |Z| ≤ 4
- 高 (high): |Z| > 4

### 业务规则检测

- **负库存**: inventory_quantity < 0
- **销售超库存**: sales_quantity > (inventory + purchase + transfer_in) * 1.1
- **异常价格**: unit_price < 0.01
- **数据不完整**: purchase_quantity > 0 但 purchase_amount = 0

## 部署建议

### 生产环境部署

**后端部署**
```bash
# 使用 gunicorn + uvicorn workers
pip install gunicorn
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000
```

**前端部署**
```bash
# 构建生产版本
npm run build

# 使用 nginx 或其他静态文件服务器部署 dist 目录
```

**数据库**
- 生产环境建议使用 PostgreSQL
- 配置数据库备份策略
- 启用连接池优化性能

**安全建议**
- 修改默认的 SECRET_KEY
- 配置 CORS 白名单
- 启用 HTTPS
- 定期更新依赖包
- 实施访问限流

## 未来迭代方向

### 计划功能
- [ ] 预测分析：基于历史数据预测未来趋势
- [ ] 自定义报表：用户自定义BI报表
- [ ] 告警推送：异常告警邮件/短信通知
- [ ] 数据导出：支持PDF、Excel报表导出
- [ ] 移动端适配：响应式设计优化
- [ ] 权限管理：细粒度的角色权限控制
- [ ] 数据API：开放数据接口供第三方调用
- [ ] 实时数据：WebSocket实时数据更新

### 扩展方向
- 集成更多AI模型（如时间序列预测）
- 支持更多数据源（ERP、CRM系统对接）
- 多维度数据分析（客户、区域、渠道）
- 行业模板（零售、制造、物流等）

## 常见问题

### Q: 如何创建新租户和用户？

A: 可以通过API或直接修改 `init_demo_data.py` 脚本添加新租户和用户。

### Q: 如何调整异常检测的灵敏度？

A: 修改 `.env` 中的 `ANOMALY_Z_SCORE_THRESHOLD` 值，值越小越敏感。

### Q: 支持哪些数据格式？

A: 当前支持 Excel (.xlsx, .xls) 和 CSV (.csv) 格式。

### Q: 如何启用Claude AI分析？

A: 在 `.env` 中配置 `ANTHROPIC_API_KEY`，系统将自动调用Claude进行深度分析。

## 技术支持

如有问题或建议，请提交 Issue 或联系开发团队。

## 许可证

MIT License

---

**开发团队**: BI Framework Team
**版本**: 1.0.0 MVP
**更新日期**: 2024-01
