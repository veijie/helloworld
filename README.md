# 生日查询系统 - Birthday Query System

企业级生日查询系统，支持多组织、多用户管理，提供微信集成、Excel导入、按年度生日管理等功能。

## 📋 功能特性

### 核心功能
- ✅ **用户认证**
  - 密码登录（手机号+密码）
  - 微信OAuth2登录（自动注册）
  - JWT令牌认证（30天有效期）

- ✅ **组织管理**
  - 多组织支持
  - 组织级数据隔离
  - 组织统计信息

- ✅ **生日信息管理**
  - 支持农历/阳历生日
  - 农历月底智能调整
  - 年度生日自动生成（2025-2076年）
  - CRUD操作（创建、查询、更新、删除）

- ✅ **Excel导入导出**
  - 批量导入生日数据
  - 模板下载
  - 错误提示和统计
  - 年度数据导出

- ✅ **日历视图**
  - 月度日历展示
  - 今日生日高亮
  - 已过/未来生日区分
  - 点击查看详情

- ✅ **权限系统**
  - 角色管理（admin/member/guest）
  - 细粒度权限控制
  - 权限检查中间件

- ✅ **分享功能**
  - 生成分享链接
  - 设置有效期和访问次数
  - 访问统计

- ✅ **操作日志**
  - 完整的操作审计
  - 修改前后对比
  - IP地址记录

## 🏗️ 技术架构

### 后端
- **框架**: Flask 3.0
- **数据库**: MySQL 8.0
- **ORM**: SQLAlchemy 2.0
- **认证**: Flask-JWT-Extended
- **农历**: LunarCalendar
- **Excel**: openpyxl, pandas
- **服务器**: Gunicorn

### 前端
- **框架**: Vue 3 (Composition API)
- **UI库**: Element Plus
- **状态管理**: Pinia
- **路由**: Vue Router 4
- **HTTP**: Axios
- **构建**: Vite 5

### 部署
- **容器化**: Docker + Docker Compose
- **Web服务器**: Nginx
- **数据库**: MySQL 8.0 (容器化)

## 📦 项目结构

```
birthday-system/
├── backend/                  # 后端服务
│   ├── app/
│   │   ├── models/          # 数据模型
│   │   ├── routes/          # API路由
│   │   ├── middlewares/     # 中间件
│   │   └── utils/           # 工具函数
│   ├── config/              # 配置文件
│   ├── requirements.txt     # Python依赖
│   ├── run.py              # 应用入口
│   └── Dockerfile          # Docker配置
│
├── frontend/                # 前端应用
│   ├── src/
│   │   ├── views/          # 页面组件
│   │   ├── components/     # 通用组件
│   │   ├── router/         # 路由配置
│   │   ├── store/          # 状态管理
│   │   ├── api/            # API封装
│   │   └── utils/          # 工具函数
│   ├── package.json        # NPM依赖
│   ├── vite.config.js      # Vite配置
│   └── Dockerfile          # Docker配置
│
├── docker-compose.yml       # Docker Compose配置
├── .env.example            # 环境变量示例
├── README.md               # 项目文档
└── DEPLOYMENT.md           # 部署文档
```

## 🚀 快速开始

### 前提条件
- Docker 和 Docker Compose
- 或者：Python 3.11+, Node.js 18+, MySQL 8.0+

### 使用 Docker（推荐）

1. **克隆项目**
```bash
git clone <repository-url>
cd birthday-system
```

2. **配置环境变量**
```bash
cp .env.example .env
# 编辑 .env 文件，修改必要的配置（数据库密码、密钥等）
```

3. **启动服务**
```bash
docker-compose up -d
```

4. **访问应用**
- 前端: http://localhost:3000
- 后端API: http://localhost:5000
- 健康检查: http://localhost:5000/health

### 本地开发模式

#### 后端设置

1. **创建虚拟环境**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

2. **安装依赖**
```bash
pip install -r requirements.txt
```

3. **配置环境变量**
```bash
cp .env.example .env
# 编辑 .env 文件
```

4. **初始化数据库**
```bash
# 确保MySQL已启动并创建了数据库
mysql -u root -p
CREATE DATABASE birthday_system CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

5. **运行后端**
```bash
python run.py
```

#### 前端设置

1. **安装依赖**
```bash
cd frontend
npm install
```

2. **配置环境变量**
```bash
cp .env.example .env
# 编辑 .env 文件
```

3. **运行开发服务器**
```bash
npm run dev
```

## 📚 API文档

详细的API接口说明请参考 README.md 中的 API 文档部分，或访问：
- API基础路径: `/api`
- 认证接口: `/api/auth/*`
- 生日接口: `/api/birthdays/*`
- Excel接口: `/api/excel/*`
- 用户接口: `/api/users/*`
- 组织接口: `/api/organizations/*`
- 分享接口: `/api/share/*`

## 🗄️ 数据库设计

### 核心表
- `organizations` - 组织/企业
- `users` - 用户账户
- `birthdays` - 生日信息
- `yearly_birthdays` - 年度生日缓存
- `permissions` - 权限记录
- `operation_logs` - 操作日志
- `share_links` - 分享链接
- `wechat_configs` - 微信配置

详细的表结构请参考 `backend/app/models/` 目录。

## 🔒 权限系统

### 角色
- **admin**: 管理员，拥有所有权限
- **member**: 成员，拥有基本操作权限
- **guest**: 访客，仅查看权限

### 权限列表
- `can_view` - 查看权限
- `can_import` - 导入权限
- `can_edit` - 编辑权限
- `can_delete` - 删除权限
- `can_export` - 导出权限
- `can_manage_users` - 用户管理权限
- `can_share` - 分享权限

## 🌙 农历处理

系统使用 `LunarCalendar` 库进行农历和阳历之间的转换：

- **智能月底调整**: 自动检测农历月份的实际天数，如农历七月只有29天，农历7月30日会自动调整到7月29日
- **年度生成**: 自动为每个生日生成2025-2076年的阳历日期
- **缓存机制**: 生成结果存入数据库，提高查询性能

## 📝 初始化数据

部署后需要创建初始组织和管理员用户，详细步骤请参考 `DEPLOYMENT.md` 文档。

## 🔧 配置说明

### 环境变量

#### 后端环境变量
```bash
FLASK_ENV=development
SECRET_KEY=your-secret-key
JWT_SECRET_KEY=your-jwt-secret
DATABASE_URL=mysql+pymysql://user:pass@localhost:3306/birthday_system
CORS_ORIGINS=http://localhost:3000
```

#### 前端环境变量
```bash
VITE_API_BASE_URL=http://localhost:5000/api
```

## 🐛 故障排除

### 数据库连接失败
- 检查MySQL是否运行
- 确认数据库连接字符串正确
- 确保数据库已创建

### 前端无法连接后端
- 检查CORS配置
- 确认后端API地址正确
- 查看浏览器控制台错误

### 农历转换错误
- 确保安装了 `LunarCalendar` 库
- 检查日期范围（1900-2100年）
- 查看错误日志

## 📄 许可证

本项目采用 MIT 许可证。

## 👥 贡献

欢迎提交 Issue 和 Pull Request！

## 📧 联系方式

如有问题，请提交 Issue 或联系维护者。

---

**注意**: 这是一个完整的企业级应用，建议在生产环境部署前进行充分的测试和安全审计
