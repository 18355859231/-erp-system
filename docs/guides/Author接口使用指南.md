# Author接口使用指南

## 1. 数据库准备

### 1.1 PostgreSQL数据库

首先需要在PostgreSQL中创建t_author表：

```bash
# 连接到PostgreSQL
docker exec -it erp-api-postgres psql -U postgres -d erp_api

# 执行建表SQL
\i 创建author表.sql

# 或者直接执行SQL语句
CREATE TABLE IF NOT EXISTS t_author (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    nickname VARCHAR(100) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_author_username ON t_author(username);
CREATE INDEX idx_author_email ON t_author(email);

# 验证表创建成功
\d t_author
```

### 1.2 MongoDB数据库

MongoDB的author集合会在第一次插入数据时自动创建，无需手动创建。

## 2. 用户注册

### 2.1 通过API注册（推荐）

使用POST /api/authors接口注册用户，密码会自动加密：

```bash
# 注册用户1 - 周志豪
curl -X POST http://localhost:5000/api/authors \
  -H "Content-Type: application/json" \
  -d '{
    "username": "zhouzh",
    "password": "password123",
    "email": "zhouzh@example.com",
    "nickname": "周志豪"
  }'

# 注册用户2 - 刘欣怡
curl -X POST http://localhost:5000/api/authors \
  -H "Content-Type: application/json" \
  -d '{
    "username": "liuxy",
    "password": "password123",
    "email": "liuxy@example.com",
    "nickname": "刘欣怡"
  }'

# 注册用户3 - 马欣月
curl -X POST http://localhost:5000/api/authors \
  -H "Content-Type: application/json" \
  -d '{
    "username": "maxy",
    "password": "password123",
    "email": "maxy@example.com",
    "nickname": "马欣月"
  }'
```

### 2.2 预期响应

注册成功后会返回：

```json
{
  "code": 201,
  "message": "用户注册成功",
  "data": {
    "id": 1
  }
}
```

注册失败的情况：

```json
// 用户名已存在
{
  "code": 400,
  "message": "用户名已存在"
}

// 邮箱已被注册
{
  "code": 400,
  "message": "邮箱已被注册"
}

// 缺少必填字段
{
  "code": 400,
  "message": "缺少必填字段: username"
}
```

## 3. 查询用户

### 3.1 查询用户列表

```bash
# 从PostgreSQL查询（默认）
curl http://localhost:5000/api/authors?limit=50

# 从MongoDB查询
curl http://localhost:5000/api/authors?limit=50&source=mongodb

# 限制返回10条
curl http://localhost:5000/api/authors?limit=10
```

### 3.2 查询单个用户

```bash
# 从PostgreSQL查询用户ID为1的用户
curl http://localhost:5000/api/authors/1

# 从MongoDB查询
curl http://localhost:5000/api/authors/1?source=mongodb
```

### 3.3 预期响应

查询列表成功：

```json
{
  "code": 200,
  "message": "获取用户列表成功",
  "data": [
    {
      "id": 1,
      "username": "zhouzh",
      "email": "zhouzh@example.com",
      "nickname": "周志豪"
    },
    {
      "id": 2,
      "username": "liuxy",
      "email": "liuxy@example.com",
      "nickname": "刘欣怡"
    }
  ]
}
```

查询单个用户成功：

```json
{
  "code": 200,
  "message": "获取用户信息成功",
  "data": {
    "id": 1,
    "username": "zhouzh",
    "email": "zhouzh@example.com",
    "nickname": "周志豪"
  }
}
```

用户不存在：

```json
{
  "code": 404,
  "message": "用户不存在"
}
```

## 4. 数据验证

### 4.1 PostgreSQL验证

```sql
-- 连接数据库
docker exec -it erp-api-postgres psql -U postgres -d erp_api

-- 查询所有用户（不显示密码）
SELECT id, username, email, nickname, created_at FROM t_author ORDER BY id;

-- 查询用户数量
SELECT COUNT(*) FROM t_author;

-- 验证用户名唯一性
SELECT username, COUNT(*) FROM t_author GROUP BY username HAVING COUNT(*) > 1;

-- 验证邮箱唯一性
SELECT email, COUNT(*) FROM t_author GROUP BY email HAVING COUNT(*) > 1;
```

### 4.2 MongoDB验证

```javascript
// 连接MongoDB
docker exec -it erp-api-mongo mongosh

// 切换到erp数据库
use erp

// 查询所有用户（不显示密码）
db.author.find({}, {password: 0}).pretty()

// 查询用户数量
db.author.countDocuments()

// 查询特定用户
db.author.findOne({_id: 1}, {password: 0})
```

## 5. 双写机制说明

### 5.1 工作原理

- 用户注册时，数据会同时写入PostgreSQL和MongoDB
- PostgreSQL作为主数据源，生成用户ID
- MongoDB使用相同的ID作为_id字段
- 如果MongoDB写入失败，不影响PostgreSQL的数据

### 5.2 数据一致性

- 用户ID在两个数据库中保持一致
- 密码加密后的哈希值在两个数据库中相同
- 查询时可以通过source参数选择数据源

### 5.3 查询优先级

- 默认从PostgreSQL查询（source=postgres）
- 可以通过source=mongodb参数切换到MongoDB
- 两个数据源返回的数据格式完全一致

## 6. 安全特性

### 6.1 密码加密

- 使用werkzeug.security的generate_password_hash加密
- 加密算法：pbkdf2:sha256
- 密码不会以明文形式存储

### 6.2 唯一性约束

- 用户名必须唯一（数据库层面约束）
- 邮箱必须唯一（数据库层面约束）
- 注册前会先检查是否已存在

### 6.3 查询保护

- 查询接口不返回password字段
- 防止密码泄露

### 6.4 SQL注入防护

- 使用参数化查询
- 所有用户输入都经过转义处理

## 7. 常见问题

### 7.1 表不存在错误

```
ERROR: relation "t_author" does not exist
```

解决方法：执行创建author表.sql文件创建表

### 7.2 用户名已存在

```
用户名已存在
```

解决方法：更换一个未使用的用户名

### 7.3 邮箱已被注册

```
邮箱已被注册
```

解决方法：更换一个未使用的邮箱地址

### 7.4 MongoDB连接失败

如果MongoDB写入失败，不会影响PostgreSQL的注册，但会在日志中打印错误信息。

## 8. 测试建议

### 8.1 功能测试

1. 测试正常注册流程
2. 测试用户名重复注册
3. 测试邮箱重复注册
4. 测试缺少必填字段
5. 测试查询用户列表
6. 测试查询单个用户
7. 测试查询不存在的用户
8. 测试PostgreSQL和MongoDB数据一致性

### 8.2 性能测试

1. 测试批量注册用户
2. 测试大量用户查询
3. 测试并发注册

### 8.3 安全测试

1. 验证密码是否加密存储
2. 验证查询接口不返回密码
3. 测试SQL注入攻击
4. 测试XSS攻击
