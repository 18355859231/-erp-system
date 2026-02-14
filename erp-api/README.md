# ERP API 项目

百货公司进销存管理系统后端API

## 技术栈

- **后端框架**: Flask 3.0
- **认证**: JWT (Flask-JWT-Extended)
- **数据库**: 
  - PostgreSQL (关系型数据库)
  - MongoDB (文档数据库)
  - Neo4j (图数据库)
  - Redis (缓存数据库)

## 项目结构

```
erp-api/
├── app/
│   ├── __init__.py          # Flask应用初始化
│   ├── config.py            # 配置文件
│   ├── routes/              # 路由模块
│   │   ├── auth.py          # 认证接口
│   │   ├── products.py      # 产品接口
│   │   └── orders.py        # 订单接口
│   ├── utils/               # 工具模块
│   │   ├── db_utils.py      # 数据库工具
│   │   ├── response.py      # 响应工具
│   │   ├── auth_service.py  # 认证服务
│   │   └── cache_service.py # 缓存服务
│   └── models/              # 数据模型
├── screenshots/             # 截图文件夹
├── requirements.txt         # Python依赖
├── .env.example            # 环境变量示例
├── postman_collection.json # Postman测试集合
├── 数据库连接说明.md        # 数据库连接指南（重要！）
├── run.py                  # 启动文件
└── README.md               # 项目说明

```

## 重要文档

- **数据库连接说明.md** - 详细的数据库连接指南，包含Docker容器使用说明
- **截图指南.md** - 完整的截图任务清单
- **项目说明.md** - 详细的项目实现说明

## 安装步骤

### 1. 确认Docker容器已启动

**重要：本项目使用老师提供的Docker容器中的数据库，无需创建新数据库！**

检查Docker容器状态：

```bash
# 查看PostgreSQL容器
docker ps | findstr erp-api-postgres

# 查看MongoDB容器
docker ps | findstr erp-api-mongo

# 如果容器未启动，启动它们
docker start erp-api-postgres
docker start erp-api-mongo
```

### 2. 安装Python依赖

```bash
cd erp-api
pip install -r requirements.txt
```

### 3. 配置环境变量

复制 `.env.example` 为 `.env`：

```bash
copy .env.example .env
```

**注意：默认配置已经设置好连接老师提供的数据库，通常无需修改！**

- PostgreSQL数据库名：`erp_api`
- PostgreSQL用户名：`api`
- MongoDB数据库名：`erp_api`

### 4. 启动Redis（本地缓存服务）

```bash
# Windows (如果已安装Redis)
redis-server

# 或使用Docker
docker run -d -p 6379:6379 redis
```

### 5. 启动Flask应用

```bash
# 方式1：使用启动脚本（推荐）
start.bat

# 方式2：直接运行
python run.py
```

服务将在 http://localhost:5000 启动

## API接口

### 认证接口

- `POST /api/auth/login` - 用户登录
- `POST /api/auth/logout` - 用户登出
- `POST /api/auth/refresh` - 刷新Token

### 产品接口

- `POST /api/products` - 创建产品 (需要认证)
- `GET /api/products/<id>` - 获取产品详情
- `GET /api/products` - 获取产品列表

### 订单接口

- `POST /api/orders` - 创建订单 (需要认证)
- `GET /api/orders/<id>` - 获取订单详情

## 测试

### 使用Postman测试

1. **登录获取Token**

```
POST http://localhost:5000/api/auth/login
Content-Type: application/json

{
    "username": "admin",
    "password": "admin123"
}
```

2. **创建产品**

```
POST http://localhost:5000/api/products
Authorization: Bearer <your_token>
Content-Type: application/json

{
    "brand": "维达",
    "name": "厨房清洁卫生湿巾",
    "category_id": "040106",
    "bar_code": "04010367",
    "quantity_per_unit": "26片",
    "unit_price": 18.90,
    "units_in_stock": 232,
    "units_sell": 18,
    "units_total": 250
}
```

3. **查询产品**

```
GET http://localhost:5000/api/products/1
```

## 截图说明

所有截图保存在 `screenshots/` 文件夹中，包括：

- 代码截图
- 数据库操作截图
- Postman测试截图
- 运行日志截图

## 数据库说明

### PostgreSQL（老师提供的Docker容器）

- **容器名称**: erp-api-postgres
- **数据库名**: erp_api
- **用户名**: api
- **端口**: 5432
- **数据**: 已包含完整的测试数据（产品、订单、客户等）

### MongoDB（老师提供的Docker容器）

- **容器名称**: erp-api-mongo
- **数据库名**: erp_api
- **端口**: 27017
- **数据**: 已包含完整的测试数据（分类、作者等）

### Redis（本地服务）

- **用途**: Token存储和数据缓存
- **端口**: 6379
- **需要自行启动**

## 注意事项

1. **重要**：使用老师提供的Docker容器数据库，不要创建新数据库！
2. 确保Docker容器已启动（erp-api-postgres、erp-api-mongo）
3. 确保Redis服务已启动（用于缓存和Token存储）
4. 默认登录账号: admin/admin123
5. Token有效期为1小时

## 开发者

- 姓名: [你的姓名]
- 学号: [你的学号]
- 项目: 软件开发与网络实践综合设计
