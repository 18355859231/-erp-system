# Design Document: 集成老师提供的数据源

## Overview

本设计文档描述了如何将老师提供的三个预置数据源（erp-api-postgres、erp-api-mongo、erp-api-photo）集成到现有 ERP 系统中。集成方案采用 Docker Compose 统一编排所有服务，修改应用配置以连接到老师提供的数据库，并在前端页面中集成照片显示功能。

核心设计原则：
1. **最小侵入性**：尽量减少对现有代码的修改
2. **向后兼容**：保持现有功能正常运行
3. **配置驱动**：通过配置文件切换数据源
4. **容错处理**：照片加载失败时显示占位图

## Architecture

### 系统架构图

```
┌─────────────────────────────────────────────────────────────┐
│                     Docker Compose 编排                      │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌──────────────┐      ┌──────────────────────────────┐    │
│  │  ERP Flask   │─────▶│  erp-api-postgres (老师提供)  │    │
│  │  Application │      │  - Port: 5432                 │    │
│  │  Port: 5000  │      │  - DB: erp_api                │    │
│  └──────┬───────┘      │  - User: api/api              │    │
│         │              └──────────────────────────────┘    │
│         │                                                    │
│         │              ┌──────────────────────────────┐    │
│         ├─────────────▶│  erp-api-mongo (老师提供)     │    │
│         │              │  - Port: 27017                │    │
│         │              │  - DB: erp_api                │    │
│         │              │  - User: api/api              │    │
│         │              └──────────────────────────────┘    │
│         │                                                    │
│         │              ┌──────────────────────────────┐    │
│         ├─────────────▶│  erp-api-photo (老师提供)     │    │
│         │              │  - Port: 9999                 │    │
│         │              │  - 员工照片: /photo/employee/ │    │
│         │              │  - 产品照片: /photo/product/  │    │
│         │              └──────────────────────────────┘    │
│         │                                                    │
│         │              ┌──────────────────────────────┐    │
│         ├─────────────▶│  Neo4j (保持不变)             │    │
│         │              │  - Port: 7474, 7687           │    │
│         │              └──────────────────────────────┘    │
│         │                                                    │
│         │              ┌──────────────────────────────┐    │
│         └─────────────▶│  Redis (保持不变)             │    │
│                        │  - Port: 6379                 │    │
│                        └──────────────────────────────┘    │
│                                                               │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  Frontend (HTML/JS)                                   │  │
│  │  - 通过 Flask API 获取数据                            │  │
│  │  - 直接从 Photo Service 加载图片                      │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

### 数据流

1. **应用启动流程**：
   ```
   docker-compose up
   ├─> 启动 erp-api-postgres (老师数据源)
   ├─> 启动 erp-api-mongo (老师数据源)
   ├─> 启动 erp-api-photo (老师数据源)
   ├─> 启动 Neo4j
   ├─> 启动 Redis
   └─> 启动 Flask App (依赖以上所有服务)
   ```

2. **数据查询流程**：
   ```
   用户请求
   └─> Flask API
       ├─> 检查 Redis 缓存
       ├─> 查询 PostgreSQL (erp_api 数据库)
       ├─> 查询 MongoDB (erp_api 数据库)
       └─> 返回 JSON 响应
   ```

3. **照片加载流程**：
   ```
   前端页面
   └─> 构建照片 URL
       ├─> 员工照片: http://localhost:9999/photo/employee/{员工编号}.jpg
       ├─> 产品照片: http://localhost:9999/photo/product/{产品编号}.jpg
       └─> 加载失败时显示占位图
   ```

## Components and Interfaces

### Component 1: Docker Compose 配置

**职责**：统一编排所有服务容器，包括老师提供的数据源和现有服务。

**接口**：
- 输入：docker-compose.yml 配置文件
- 输出：运行中的容器集群

**关键配置**：
```yaml
services:
  # Flask 应用
  app:
    depends_on:
      - erp-postgres-api
      - erp-mongo-api
      - erp-photo-api
      - neo4j
      - redis
    environment:
      - POSTGRES_HOST=erp-postgres-api
      - POSTGRES_DB=erp_api
      - POSTGRES_USER=api
      - POSTGRES_PASSWORD=api
      - MONGO_HOST=erp-mongo-api
      - MONGO_DB=erp_api
      - MONGO_USER=api
      - MONGO_PASSWORD=api
      - PHOTO_SERVICE_URL=http://erp-photo-api:80

  # 老师提供的 PostgreSQL 数据源
  erp-postgres-api:
    image: registry.cn-hangzhou.aliyuncs.com/majianle/erp-api-postgres:v1
    container_name: erp-postgres-api
    ports:
      - "5432:5432"
    environment:
      - POSTGRES_PASSWORD=postgres
      - USERNAME=api
      - PASSWORD=api
      - DBNAME=erp_api

  # 老师提供的 MongoDB 数据源
  erp-mongo-api:
    image: registry.cn-hangzhou.aliyuncs.com/majianle/erp-api-mongo:v1
    container_name: erp-mongo-api
    ports:
      - "27017:27017"
    environment:
      - MONGO_INITDB_ROOT_USERNAME=mongo
      - MONGO_INITDB_ROOT_PASSWORD=mongo
      - USERNAME=api
      - PASSWORD=api
      - DBNAME=erp_api

  # 老师提供的照片服务
  erp-photo-api:
    image: registry.cn-hangzhou.aliyuncs.com/majianle/erp-api-photo:v1
    container_name: erp-photo-api
    ports:
      - "9999:80"
```

### Component 2: 配置管理器

**职责**：管理应用配置，支持通过环境变量切换数据源。

**修改点**：
- `app/config.py`：更新默认数据库名称和认证信息
- `.env.example`：提供新的环境变量模板

**关键修改**：
```python
# PostgreSQL 配置 - 连接到老师提供的数据源
POSTGRES_CONFIG = {
    'host': os.getenv('POSTGRES_HOST', 'localhost'),
    'port': int(os.getenv('POSTGRES_PORT', 5432)),
    'database': os.getenv('POSTGRES_DB', 'erp_api'),  # 改为 erp_api
    'user': os.getenv('POSTGRES_USER', 'api'),        # 改为 api
    'password': os.getenv('POSTGRES_PASSWORD', 'api')  # 改为 api
}

# MongoDB 配置 - 连接到老师提供的数据源
MONGO_CONFIG = {
    'host': os.getenv('MONGO_HOST', 'localhost'),
    'port': int(os.getenv('MONGO_PORT', 27017)),
    'database': os.getenv('MONGO_DB', 'erp_api'),     # 改为 erp_api
    'username': os.getenv('MONGO_USER', 'api'),       # 改为 api
    'password': os.getenv('MONGO_PASSWORD', 'api')    # 改为 api
}

# 照片服务配置 - 新增
PHOTO_SERVICE_URL = os.getenv('PHOTO_SERVICE_URL', 'http://localhost:9999')
```

### Component 3: 照片服务集成

**职责**：在前端页面中集成照片显示功能，支持员工照片和产品照片。

**接口**：
- 员工照片 URL：`{PHOTO_SERVICE_URL}/photo/employee/{员工编号}.jpg`
- 产品照片 URL：`{PHOTO_SERVICE_URL}/photo/product/{产品编号}.jpg`

**实现方式**：
1. 在前端 JavaScript 中添加照片 URL 构建函数
2. 使用 `<img>` 标签的 `onerror` 事件处理加载失败
3. 提供默认占位图片

**关键代码**：
```javascript
// 构建员工照片 URL
function getEmployeePhotoUrl(employeeNumber) {
    return `http://localhost:9999/photo/employee/${employeeNumber}.jpg`;
}

// 构建产品照片 URL
function getProductPhotoUrl(productId) {
    return `http://localhost:9999/photo/product/${productId}.jpg`;
}

// 处理图片加载失败
function handleImageError(img) {
    img.src = '/static/images/placeholder.png';  // 占位图
    img.onerror = null;  // 防止无限循环
}
```

### Component 4: 数据库连接管理器

**职责**：管理数据库连接，确保连接到正确的数据源。

**修改点**：
- `app/utils/db_utils.py`：无需修改，通过配置文件自动适配

**验证逻辑**：
```python
@classmethod
def verify_connections(cls):
    """验证所有数据库连接"""
    results = {
        'postgres': False,
        'mongodb': False,
        'neo4j': False,
        'redis': False
    }
    
    try:
        conn = cls.get_postgres_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT current_database()")
        db_name = cursor.fetchone()[0]
        print(f"PostgreSQL 连接成功，当前数据库: {db_name}")
        results['postgres'] = (db_name == 'erp_api')
        cursor.close()
        cls.return_postgres_connection(conn)
    except Exception as e:
        print(f"PostgreSQL 连接失败: {e}")
    
    try:
        db = cls.get_mongo_client()
        print(f"MongoDB 连接成功，当前数据库: {db.name}")
        results['mongodb'] = (db.name == 'erp_api')
    except Exception as e:
        print(f"MongoDB 连接失败: {e}")
    
    return results
```

## Data Models

### PostgreSQL 数据模型（老师提供的 erp_api 数据库）

老师提供的 PostgreSQL 数据库应该包含以下表结构（根据大作业要求推测）：

```sql
-- 产品表
CREATE TABLE products (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    category VARCHAR(100),
    price DECIMAL(10, 2),
    stock INTEGER DEFAULT 0,
    supplier_id INTEGER,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 订单表
CREATE TABLE orders (
    id SERIAL PRIMARY KEY,
    order_number VARCHAR(50) UNIQUE NOT NULL,
    customer_id INTEGER,
    employee_id INTEGER,
    order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    total_amount DECIMAL(10, 2),
    status VARCHAR(50) DEFAULT 'pending'
);

-- 订单明细表
CREATE TABLE order_items (
    id SERIAL PRIMARY KEY,
    order_id INTEGER REFERENCES orders(id),
    product_id INTEGER,
    quantity INTEGER,
    unit_price DECIMAL(10, 2),
    subtotal DECIMAL(10, 2)
);

-- 员工表
CREATE TABLE employees (
    id SERIAL PRIMARY KEY,
    employee_number VARCHAR(50) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    position VARCHAR(100),
    department VARCHAR(100),
    phone VARCHAR(20),
    email VARCHAR(100),
    hire_date DATE
);

-- 客户表
CREATE TABLE customers (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    contact_person VARCHAR(100),
    phone VARCHAR(20),
    email VARCHAR(100),
    address TEXT
);

-- 供应商表
CREATE TABLE suppliers (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    contact_person VARCHAR(100),
    phone VARCHAR(20),
    email VARCHAR(100),
    address TEXT
);

-- 发货人表
CREATE TABLE shippers (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    phone VARCHAR(20),
    company VARCHAR(100)
);

-- 产品分类表
CREATE TABLE categories (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    level INTEGER,
    parent_id INTEGER
);
```

### MongoDB 数据模型（老师提供的 erp_api 数据库）

MongoDB 中应该包含以下集合：

```javascript
// products 集合
{
    "_id": ObjectId("..."),
    "product_id": 1001,
    "name": "产品名称",
    "category": "分类",
    "price": 99.99,
    "stock": 100,
    "supplier_id": 1,
    "description": "产品描述",
    "specifications": {
        "color": "黑色",
        "size": "14寸",
        "weight": "1.2kg"
    },
    "images": ["url1", "url2"],
    "created_at": ISODate("2025-01-01T00:00:00Z")
}

// orders 集合
{
    "_id": ObjectId("..."),
    "order_number": "ORD20250001",
    "customer_id": 101,
    "employee_id": 5,
    "order_date": ISODate("2025-01-01T00:00:00Z"),
    "items": [
        {
            "product_id": 1001,
            "quantity": 2,
            "unit_price": 99.99,
            "subtotal": 199.98
        }
    ],
    "total_amount": 199.98,
    "status": "pending",
    "shipping_address": {
        "province": "浙江省",
        "city": "杭州市",
        "detail": "详细地址"
    }
}

// employees 集合
{
    "_id": ObjectId("..."),
    "employee_number": "2019007",
    "name": "张三",
    "position": "销售经理",
    "department": "销售部",
    "phone": "13800138000",
    "email": "zhangsan@example.com",
    "hire_date": ISODate("2019-01-01T00:00:00Z")
}
```

### 照片服务数据模型

照片服务通过 HTTP 接口提供图片文件：

- **员工照片**：
  - URL 格式：`http://localhost:9999/photo/employee/{员工编号}.jpg`
  - 示例：`http://localhost:9999/photo/employee/2019007.jpg`
  - 图片尺寸：150px × 200px

- **产品照片**：
  - URL 格式：`http://localhost:9999/photo/product/{产品编号}.jpg`
  - 示例：`http://localhost:9999/photo/product/245370.jpg`
  - 图片尺寸：800px × 800px（建议显示时不超过 200px × 200px）

## Correctness Properties

*属性是一个特征或行为，应该在系统的所有有效执行中保持为真——本质上是关于系统应该做什么的正式陈述。属性作为人类可读规范和机器可验证正确性保证之间的桥梁。*

### Property 1: 数据库连接正确性

*For any* 应用启动实例，系统应该成功连接到 erp_api 数据库（PostgreSQL 和 MongoDB），而不是 erp_db 数据库。

**Validates: Requirements 1.1, 2.1**

### Property 2: 照片 URL 构建正确性

*For any* 员工编号或产品编号，构建的照片 URL 应该符合老师提供的格式规范（/photo/employee/{编号}.jpg 或 /photo/product/{编号}.jpg）。

**Validates: Requirements 3.1, 3.2**

### Property 3: 配置一致性

*For any* 环境变量配置，PostgreSQL 和 MongoDB 的数据库名称应该都是 erp_api，用户名和密码应该都是 api/api。

**Validates: Requirements 5.1, 5.2, 5.3, 5.4**

### Property 4: 服务依赖正确性

*For any* Docker Compose 启动过程，Flask 应用应该在所有数据源服务（PostgreSQL、MongoDB、照片服务）启动后才启动。

**Validates: Requirements 4.3**

### Property 5: 照片加载容错性

*For any* 照片加载失败的情况，前端应该显示默认占位图片而不是破损的图片图标。

**Validates: Requirements 3.3, 6.4**

### Property 6: 数据查询一致性

*For any* 产品 ID，从 PostgreSQL 和 MongoDB 查询到的产品基本信息（名称、价格、分类）应该一致。

**Validates: Requirements 7.4**

## Error Handling

### 1. 数据库连接失败

**场景**：老师提供的数据源容器未启动或网络不通。

**处理策略**：
- 应用启动时检查数据库连接
- 连接失败时记录详细错误日志
- 返回 503 Service Unavailable 错误
- 提供重试机制

**实现**：
```python
def check_database_connections():
    """检查数据库连接"""
    try:
        # 检查 PostgreSQL
        conn = DatabaseManager.get_postgres_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT 1")
        cursor.close()
        DatabaseManager.return_postgres_connection(conn)
        
        # 检查 MongoDB
        db = DatabaseManager.get_mongo_client()
        db.command('ping')
        
        return True, "所有数据库连接正常"
    except Exception as e:
        return False, f"数据库连接失败: {str(e)}"
```

### 2. 照片加载失败

**场景**：照片服务未启动、照片文件不存在、网络错误。

**处理策略**：
- 使用 `<img>` 标签的 `onerror` 事件
- 加载失败时显示占位图片
- 防止无限重试循环

**实现**：
```javascript
function loadImage(imgElement, photoUrl) {
    imgElement.src = photoUrl;
    imgElement.onerror = function() {
        this.src = '/static/images/placeholder.png';
        this.onerror = null;  // 防止占位图也加载失败导致无限循环
    };
}
```

### 3. 数据不存在

**场景**：查询的产品、订单、员工在数据库中不存在。

**处理策略**：
- 返回 404 Not Found 错误
- 提供清晰的错误消息
- 前端显示友好的提示信息

**实现**：
```python
@bp.route('/<int:product_id>', methods=['GET'])
def get_product(product_id):
    try:
        # 查询产品
        product = query_product_by_id(product_id)
        
        if not product:
            return error_response(f'产品 ID {product_id} 不存在', 404)
        
        return success_response(product, '获取产品信息成功')
    except Exception as e:
        return error_response(f'查询失败: {str(e)}', 500)
```

### 4. 数据格式不兼容

**场景**：老师提供的数据库结构与预期不符。

**处理策略**：
- 使用动态字段映射
- 提供数据转换函数
- 记录不兼容的字段

**实现**：
```python
def convert_postgres_row_to_dict(row, columns):
    """将 PostgreSQL 查询结果转换为字典"""
    result = {}
    for i, col in enumerate(columns):
        value = row[i]
        # 处理特殊类型
        if isinstance(value, Decimal):
            result[col] = float(value)
        elif isinstance(value, datetime):
            result[col] = value.isoformat()
        else:
            result[col] = value
    return result
```

## Testing Strategy

### 单元测试

**测试目标**：验证各个组件的独立功能。

**测试用例**：

1. **配置测试**：
   - 测试配置文件正确加载环境变量
   - 测试数据库连接参数正确设置
   - 测试照片服务 URL 正确配置

2. **URL 构建测试**：
   - 测试员工照片 URL 构建函数
   - 测试产品照片 URL 构建函数
   - 测试边界情况（空值、特殊字符）

3. **数据转换测试**：
   - 测试 PostgreSQL 结果转换为 JSON
   - 测试 MongoDB 文档转换为 JSON
   - 测试日期时间格式转换

**示例测试代码**：
```python
def test_photo_url_construction():
    """测试照片 URL 构建"""
    # 测试员工照片 URL
    employee_number = "2019007"
    expected_url = "http://localhost:9999/photo/employee/2019007.jpg"
    actual_url = get_employee_photo_url(employee_number)
    assert actual_url == expected_url
    
    # 测试产品照片 URL
    product_id = "245370"
    expected_url = "http://localhost:9999/photo/product/245370.jpg"
    actual_url = get_product_photo_url(product_id)
    assert actual_url == expected_url
```

### 集成测试

**测试目标**：验证系统与老师提供的数据源的集成。

**测试用例**：

1. **数据库连接测试**：
   - 测试 PostgreSQL 连接到 erp_api 数据库
   - 测试 MongoDB 连接到 erp_api 数据库
   - 测试连接失败时的错误处理

2. **数据查询测试**：
   - 测试从 PostgreSQL 查询产品数据
   - 测试从 MongoDB 查询产品数据
   - 测试查询结果的数据格式

3. **照片服务测试**：
   - 测试照片服务 HTTP 请求
   - 测试照片文件存在性
   - 测试照片加载失败处理

**示例测试代码**：
```python
def test_postgres_connection():
    """测试 PostgreSQL 连接"""
    conn = DatabaseManager.get_postgres_connection()
    cursor = conn.cursor()
    
    # 验证连接到正确的数据库
    cursor.execute("SELECT current_database()")
    db_name = cursor.fetchone()[0]
    assert db_name == 'erp_api', f"期望连接到 erp_api，实际连接到 {db_name}"
    
    # 验证可以查询数据
    cursor.execute("SELECT COUNT(*) FROM products")
    count = cursor.fetchone()[0]
    assert count > 0, "products 表应该包含数据"
    
    cursor.close()
    DatabaseManager.return_postgres_connection(conn)
```

### 端到端测试

**测试目标**：验证完整的用户场景。

**测试场景**：

1. **产品查询场景**：
   - 用户访问产品列表页面
   - 系统从 PostgreSQL 查询产品数据
   - 前端显示产品列表和产品照片
   - 验证照片正确加载

2. **订单创建场景**：
   - 用户创建新订单
   - 系统将订单数据写入 PostgreSQL 和 MongoDB
   - 验证数据一致性

3. **员工信息查询场景**：
   - 用户查询员工信息
   - 系统从数据库获取员工数据
   - 前端显示员工信息和照片
   - 验证照片正确加载

### 手动测试清单

**部署验证**：
- [ ] 执行 `docker-compose up` 成功启动所有服务
- [ ] 检查所有容器状态为 running
- [ ] 访问 http://localhost:5000 应用正常运行
- [ ] 访问 http://localhost:9999/photo/employee/2019007.jpg 照片正常显示

**功能验证**：
- [ ] 产品列表页面显示产品数据
- [ ] 产品照片正确加载
- [ ] 员工信息页面显示员工数据
- [ ] 员工照片正确加载
- [ ] 订单创建功能正常
- [ ] 数据缓存功能正常

**错误处理验证**：
- [ ] 停止照片服务，验证占位图显示
- [ ] 查询不存在的产品，验证 404 错误
- [ ] 停止数据库服务，验证错误提示
