# Author接口更新总结

## 更新概览

Author接口已从"项目组成员管理"更新为"用户注册和登录系统"，并实现了PostgreSQL和MongoDB双数据库支持。

---

## 1. 功能定位

### 原来（已废弃）
- 项目组成员信息管理
- 只有MongoDB实现
- 字段：姓名、学号、班级、角色

### 现在（最新）
- 用户注册和登录系统
- PostgreSQL + MongoDB双数据库
- 字段：用户名、密码、邮箱、昵称

---

## 2. 接口列表

| 接口 | 方法 | 路径 | 功能 | 认证 |
|------|------|------|------|------|
| 用户注册 | POST | /api/authors | 创建新用户账号 | 否（公开） |
| 查询用户列表 | GET | /api/authors | 获取用户列表 | 否 |
| 查询单个用户 | GET | /api/authors/{id} | 获取用户详情 | 否 |

---

## 3. 数据结构

### PostgreSQL表结构

```sql
CREATE TABLE t_author (
    id SERIAL PRIMARY KEY,                    -- 用户ID（自增）
    username VARCHAR(50) NOT NULL UNIQUE,     -- 用户名（唯一）
    password VARCHAR(255) NOT NULL,           -- 密码（加密）
    email VARCHAR(100) NOT NULL UNIQUE,       -- 邮箱（唯一）
    nickname VARCHAR(100) NOT NULL,           -- 昵称
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### MongoDB文档结构

```javascript
{
  _id: 1,                                     // 用户ID（与PostgreSQL一致）
  username: "zhouzh",                         // 用户名
  password: "pbkdf2:sha256:...",             // 密码（加密）
  email: "zhouzh@example.com",               // 邮箱
  nickname: "周志豪"                          // 昵称
}
```

---

## 4. 更新的文件

### 代码文件

| 文件 | 更新内容 |
|------|---------|
| `erp-api/app/routes/authors.py` | 完全重写，支持PostgreSQL和MongoDB双数据库 |

### 文档文件

| 文件 | 更新内容 |
|------|---------|
| `3_数据接口设计_最终版.md` | 更新3.1.10和3.1.11章节，添加source参数说明 |
| `4_数据接口实现.md` | 添加4.10.1 PostgreSQL实现章节 |
| `第四章完整截图指南.md` | 更新4.10章节，添加用户注册和查询的截图指南 |

### 新增文件

| 文件 | 说明 |
|------|------|
| `创建author表.sql` | PostgreSQL建表SQL脚本 |
| `Author接口使用指南.md` | 完整的使用指南和示例 |
| `插入项目组成员数据.md` | 更新为插入用户数据指南 |
| `准备Author接口截图数据.md` | 截图数据准备脚本 |
| `Author接口更新总结.md` | 本文档 |

---

## 5. 核心特性

### 5.1 双写机制

- 用户注册时，数据同时写入PostgreSQL和MongoDB
- PostgreSQL作为主数据源，生成用户ID
- MongoDB使用相同的ID作为_id字段
- 保证数据一致性

### 5.2 数据源切换

```bash
# 从PostgreSQL查询（默认）
GET /api/authors?limit=50

# 从MongoDB查询
GET /api/authors?limit=50&source=mongodb
```

### 5.3 安全特性

| 特性 | 实现方式 |
|------|---------|
| 密码加密 | werkzeug.security.generate_password_hash |
| 密码保护 | 查询接口不返回password字段 |
| 用户名唯一 | 数据库UNIQUE约束 + 代码检查 |
| 邮箱唯一 | 数据库UNIQUE约束 + 代码检查 |
| SQL注入防护 | 参数化查询 |

---

## 6. 使用示例

### 6.1 用户注册

```bash
curl -X POST http://localhost:5000/api/authors \
  -H "Content-Type: application/json" \
  -d '{
    "username": "zhouzh",
    "password": "password123",
    "email": "zhouzh@example.com",
    "nickname": "周志豪"
  }'
```

响应：
```json
{
  "code": 201,
  "message": "用户注册成功",
  "data": {
    "id": 1
  }
}
```

### 6.2 查询用户列表

```bash
# 从PostgreSQL查询
curl http://localhost:5000/api/authors?limit=10

# 从MongoDB查询
curl http://localhost:5000/api/authors?limit=10&source=mongodb
```

响应：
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
    }
  ]
}
```

### 6.3 查询单个用户

```bash
curl http://localhost:5000/api/authors/1
```

响应：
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

---

## 7. 数据库操作

### 7.1 PostgreSQL

```sql
-- 创建表
\i 创建author表.sql

-- 查询用户（不显示密码）
SELECT id, username, email, nickname FROM t_author;

-- 验证唯一性
SELECT username, COUNT(*) FROM t_author GROUP BY username HAVING COUNT(*) > 1;
```

### 7.2 MongoDB

```javascript
// 查询用户（不显示密码）
db.author.find({}, {password: 0}).pretty()

// 查询单个用户
db.author.findOne({_id: 1}, {password: 0})

// 统计用户数量
db.author.countDocuments()
```

---

## 8. 截图要求

### 总计：4张截图

| 序号 | 类型 | 内容 | 文件名 |
|------|------|------|--------|
| 37 | PostgreSQL代码 | create_author()函数 | 用户注册_PostgreSQL代码.png |
| 38 | PostgreSQL结果 | 建表、插入、查询、验证唯一性 | 用户注册_PostgreSQL执行结果.png |
| 39 | MongoDB代码 | get_authors()和get_author()函数 | 用户查询_MongoDB代码.png |
| 40 | MongoDB结果 | 插入、查询列表、查询单个 | 用户查询_MongoDB执行结果.png |

---

## 9. 测试建议

### 9.1 功能测试

- [ ] 测试正常注册流程
- [ ] 测试用户名重复注册（应该失败）
- [ ] 测试邮箱重复注册（应该失败）
- [ ] 测试缺少必填字段（应该失败）
- [ ] 测试查询用户列表
- [ ] 测试查询单个用户
- [ ] 测试查询不存在的用户（应该返回404）
- [ ] 测试PostgreSQL和MongoDB数据一致性
- [ ] 测试source参数切换数据源

### 9.2 安全测试

- [ ] 验证密码是否加密存储
- [ ] 验证查询接口不返回密码
- [ ] 测试SQL注入攻击
- [ ] 测试XSS攻击
- [ ] 验证用户名唯一性约束
- [ ] 验证邮箱唯一性约束

### 9.3 性能测试

- [ ] 测试批量注册用户
- [ ] 测试大量用户查询
- [ ] 测试并发注册
- [ ] 对比PostgreSQL和MongoDB查询性能

---

## 10. 常见问题

### Q1: 为什么需要双写？

- 满足课程要求（需要展示PostgreSQL和MongoDB实现）
- 提供数据冗余和备份
- 支持不同数据源的查询需求

### Q2: 如何保证数据一致性？

- PostgreSQL作为主数据源，生成ID
- MongoDB使用相同的ID
- 如果MongoDB写入失败，不影响PostgreSQL
- 可以通过脚本定期同步数据

### Q3: 密码如何加密？

使用werkzeug.security的generate_password_hash：
- 算法：pbkdf2:sha256
- 迭代次数：600000
- 自动生成salt

### Q4: 如何验证密码？

使用werkzeug.security的check_password_hash：
```python
from werkzeug.security import check_password_hash

# 验证密码
is_valid = check_password_hash(stored_password, input_password)
```

### Q5: 表不存在怎么办？

```bash
# 执行建表脚本
docker exec -it erp-api-postgres psql -U postgres -d erp_api -f 创建author表.sql
```

---

## 11. 下一步工作

### 11.1 立即执行

1. [ ] 在PostgreSQL中创建t_author表
2. [ ] 注册测试用户
3. [ ] 验证数据一致性
4. [ ] 准备截图数据

### 11.2 截图任务

1. [ ] 截取PostgreSQL代码（create_author函数）
2. [ ] 截取PostgreSQL执行结果
3. [ ] 截取MongoDB代码（get_authors和get_author函数）
4. [ ] 截取MongoDB执行结果

### 11.3 文档完善

1. [ ] 将截图插入到4_数据接口实现.md
2. [ ] 检查所有文档格式
3. [ ] 验证所有链接和引用

---

## 12. 参考文档

| 文档 | 说明 |
|------|------|
| `Author接口使用指南.md` | 完整的使用指南和API示例 |
| `第四章完整截图指南.md` | 详细的截图步骤说明 |
| `准备Author接口截图数据.md` | 快速准备截图数据的脚本 |
| `创建author表.sql` | PostgreSQL建表脚本 |
| `插入项目组成员数据.md` | MongoDB数据插入指南 |

---

## 13. 联系方式

如有问题，请参考以下资源：
- 查看代码：`erp-api/app/routes/authors.py`
- 查看文档：`3_数据接口设计_最终版.md` 和 `4_数据接口实现.md`
- 查看指南：`Author接口使用指南.md`

---

**更新完成时间：** 2026-01-30
**更新人员：** Kiro AI Assistant
**版本：** v2.0（用户注册和登录系统）
