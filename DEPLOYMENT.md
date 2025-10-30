# 部署指南

本文档详细说明如何在生产环境中部署生日查询系统。

## 📋 准备工作

### 系统要求
- Linux服务器（Ubuntu 20.04+ 或 CentOS 8+）
- 至少 2GB RAM
- 至少 20GB 磁盘空间
- Docker 和 Docker Compose
- 域名（可选）
- SSL证书（可选）

### 安装 Docker

#### Ubuntu/Debian
```bash
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER
```

#### Docker Compose
```bash
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
```

## 🚀 部署步骤

### 1. 克隆代码

```bash
git clone <repository-url> /opt/birthday-system
cd /opt/birthday-system
```

### 2. 配置环境变量

```bash
cp .env.example .env
nano .env
```

**必须修改的配置**:
```bash
# 数据库密码（请使用强密码）
DB_ROOT_PASSWORD=your-strong-root-password
DB_PASSWORD=your-strong-db-password

# 应用密钥（使用随机字符串）
SECRET_KEY=your-random-secret-key-at-least-32-chars
JWT_SECRET_KEY=your-random-jwt-secret-key-at-least-32-chars

# 生产环境
FLASK_ENV=production

# CORS（根据实际域名配置）
CORS_ORIGINS=https://yourdomain.com

# API地址（根据实际域名配置）
VITE_API_BASE_URL=https://yourdomain.com/api
```

**生成随机密钥**:
```bash
python3 -c "import secrets; print(secrets.token_urlsafe(32))"
```

### 3. 构建和启动服务

```bash
# 构建镜像
docker-compose build

# 启动服务
docker-compose up -d

# 查看日志
docker-compose logs -f
```

### 4. 初始化数据

#### 创建初始组织和管理员

```bash
# 进入后端容器
docker-compose exec backend /bin/bash

# 进入Python交互式环境
python

# 执行以下Python代码
from app import create_app
from app.models import db, Organization, User, Permission

app = create_app('production')
with app.app_context():
    # 创建组织
    org = Organization(name='Your Organization', description='描述')
    db.session.add(org)
    db.session.flush()

    # 创建管理员用户
    admin = User(
        phone='13800138000',
        nickname='管理员',
        organization_id=org.id,
        role='admin',
        is_active=True
    )
    admin.set_password('admin123')  # 请修改为强密码
    db.session.add(admin)

    # 提交
    db.session.commit()
    print(f'组织ID: {org.id}, 用户ID: {admin.id}')

# 退出Python
exit()

# 退出容器
exit
```

### 5. 配置 Nginx（可选）

如果需要使用Nginx作为反向代理：

```bash
mkdir -p nginx
nano nginx/nginx.conf
```

**Nginx配置示例**:
```nginx
upstream backend {
    server backend:5000;
}

upstream frontend {
    server frontend:80;
}

server {
    listen 80;
    server_name yourdomain.com;

    # 重定向到HTTPS（如果有SSL证书）
    # return 301 https://$server_name$request_uri;

    # API代理
    location /api {
        proxy_pass http://backend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # 前端
    location / {
        proxy_pass http://frontend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}

# HTTPS配置（如果有SSL证书）
# server {
#     listen 443 ssl http2;
#     server_name yourdomain.com;
#
#     ssl_certificate /etc/nginx/ssl/cert.pem;
#     ssl_certificate_key /etc/nginx/ssl/key.pem;
#
#     # 其他配置同上
# }
```

### 6. 配置 SSL 证书（推荐）

使用 Let's Encrypt 获取免费SSL证书：

```bash
# 安装 Certbot
sudo apt-get update
sudo apt-get install certbot

# 获取证书
sudo certbot certonly --standalone -d yourdomain.com

# 复制证书到项目目录
mkdir -p nginx/ssl
sudo cp /etc/letsencrypt/live/yourdomain.com/fullchain.pem nginx/ssl/cert.pem
sudo cp /etc/letsencrypt/live/yourdomain.com/privkey.pem nginx/ssl/key.pem
sudo chown -R $USER:$USER nginx/ssl

# 重启Nginx
docker-compose restart nginx
```

## 🔒 安全加固

### 1. 防火墙配置

```bash
# 只开放必要端口
sudo ufw allow 22/tcp    # SSH
sudo ufw allow 80/tcp    # HTTP
sudo ufw allow 443/tcp   # HTTPS
sudo ufw enable
```

### 2. 数据库安全

- 使用强密码
- 不要暴露MySQL端口到公网
- 定期备份数据库

### 3. 应用安全

- 修改默认密钥
- 启用HTTPS
- 配置CORS白名单
- 定期更新依赖

## 📊 监控和维护

### 查看服务状态

```bash
docker-compose ps
```

### 查看日志

```bash
# 所有服务
docker-compose logs -f

# 特定服务
docker-compose logs -f backend
docker-compose logs -f frontend
```

### 重启服务

```bash
# 重启所有服务
docker-compose restart

# 重启特定服务
docker-compose restart backend
```

### 更新应用

```bash
# 拉取最新代码
git pull

# 重新构建并启动
docker-compose down
docker-compose build
docker-compose up -d
```

## 💾 备份和恢复

### 备份数据库

```bash
# 导出数据库
docker-compose exec db mysqldump -u root -p birthday_system > backup_$(date +%Y%m%d).sql

# 或使用脚本自动备份
nano backup.sh
```

**backup.sh**:
```bash
#!/bin/bash
BACKUP_DIR="/opt/backups"
DATE=$(date +%Y%m%d_%H%M%S)
mkdir -p $BACKUP_DIR

docker-compose exec -T db mysqldump -u root -p$DB_ROOT_PASSWORD birthday_system > $BACKUP_DIR/backup_$DATE.sql

# 保留最近7天的备份
find $BACKUP_DIR -name "backup_*.sql" -mtime +7 -delete
```

```bash
chmod +x backup.sh

# 添加到crontab（每天凌晨2点备份）
crontab -e
# 添加：0 2 * * * /opt/birthday-system/backup.sh
```

### 恢复数据库

```bash
# 从备份恢复
docker-compose exec -T db mysql -u root -p$DB_ROOT_PASSWORD birthday_system < backup_20240101.sql
```

## 🔧 故障排除

### 容器无法启动

```bash
# 查看详细日志
docker-compose logs backend
docker-compose logs db

# 检查配置
docker-compose config
```

### 数据库连接失败

```bash
# 检查数据库是否就绪
docker-compose exec db mysql -u root -p -e "SHOW DATABASES;"

# 检查网络
docker network ls
docker network inspect birthday-system_birthday_network
```

### 前端无法访问后端

- 检查CORS配置
- 确认API地址正确
- 查看浏览器控制台

## 📈 性能优化

### 数据库优化

```sql
-- 添加索引
CREATE INDEX idx_birthdays_org_type ON birthdays(organization_id, birthday_type);
CREATE INDEX idx_yearly_year_month ON yearly_birthdays(year, calculated_month, calculated_day);
```

### 应用优化

- 增加Gunicorn worker数量
- 启用数据库连接池
- 使用Redis缓存（可选）

## 📞 支持

如遇到问题，请：
1. 查看日志文件
2. 检查配置是否正确
3. 提交Issue并附上日志

---

**注意**: 生产环境部署前请务必修改所有默认密码和密钥！
