# MongoDB Author数据清理指南

## 问题说明

MongoDB的author集合中存在旧的学术作者数据（ID 1-5），数据结构为：
- name（姓名）
- affiliation（单位）
- email（邮箱）
- researchInterests（研究兴趣）
- publications（发表数量）
- hIndex（H指数）
- phone（电话）
- title（职称）
- department（部门）

新的用户注册系统需要不同的数据结构：
- username（用户名）
- password（密码，加密）
- email（邮箱）
- nickname（昵称）

**必须先清理旧数据，才能插入新的用户注册数据！**

---

## 快速清理步骤

### 步骤1：连接到MongoDB

```bash
# SSH连接到虚拟机
ssh zzh@192.168.182.134

# 进入MongoDB容器
docker exec -it erp-api-mongo mongosh

# 切换到erp数据库
use erp
```

### 步骤2：查看当前author集合数据

```javascript
// 查看数据数量
db.author.countDocuments()

// 查看前几条数据（确认是旧数据）
db.author.find().limit(3).pretty()
```

**预期输出**：应该看到5条旧的学术作者数据，包含name、affiliation等字段。

### 步骤3：清空author集合

```javascript
// 删除所有旧数据
db.author.deleteMany({})
```

**预期输出**：
```
{ acknowledged: true, deletedCount: 5 }
```

### 步骤4：验证清理成功

```javascript
// 确认集合已清空
db.author.countDocuments()
```

**预期输出**：
```
0
```

### 步骤5：插入新的用户注册数据

```javascript
// 插入测试用户数据
db.author.insertMany([
  {
    _id: 1,
    username: "zhouzh",
    password: "pbkdf2:sha256:600000$test$hashedpassword",
    email: "zhouzh@example.com",
    nickname: "周志豪"
  },
  {
    _id: 2,
    username: "liuxy",
    password: "pbkdf2:sha256:600000$test$hashedpassword",
    email: "liuxy@example.com",
    nickname: "刘欣怡"
  },
  {
    _id: 3,
    username: "maxy",
    password: "pbkdf2:sha256:600000$test$hashedpassword",
    email: "maxy@example.com",
    nickname: "马欣月"
  }
])
```

**预期输出**：
```
{
  acknowledged: true,
  insertedIds: { '0': 1, '1': 2, '2': 3 }
}
```

### 步骤6：验证新数据

```javascript
// 查询所有用户（不显示密码）
db.author.find({}, {password: 0}).pretty()

// 查询用户数量
db.author.countDocuments()

// 查询单个用户
db.author.findOne({_id: 1}, {password: 0})
```

---

## 完整命令脚本（复制粘贴执行）

```javascript
// 1. 切换数据库
use erp

// 2. 查看当前数据
db.author.countDocuments()
db.author.find().limit(2).pretty()

// 3. 清空旧数据
db.author.deleteMany({})

// 4. 验证清空成功
db.author.countDocuments()

// 5. 插入新用户数据
db.author.insertMany([
  {
    _id: 1,
    username: "zhouzh",
    password: "pbkdf2:sha256:600000$test$hashedpassword",
    email: "zhouzh@example.com",
    nickname: "周志豪"
  },
  {
    _id: 2,
    username: "liuxy",
    password: "pbkdf2:sha256:600000$test$hashedpassword",
    email: "liuxy@example.com",
    nickname: "刘欣怡"
  },
  {
    _id: 3,
    username: "maxy",
    password: "pbkdf2:sha256:600000$test$hashedpassword",
    email: "maxy@example.com",
    nickname: "马欣月"
  }
])

// 6. 验证新数据
db.author.find({}, {password: 0}).pretty()
db.author.countDocuments()
```

---

## 注意事项

1. **数据备份**：如果需要保留旧数据，请先备份：
   ```javascript
   // 备份到另一个集合
   db.author.aggregate([{ $out: "author_backup_old" }])
   ```

2. **ID冲突**：新用户数据的_id必须与PostgreSQL的id保持一致（双写机制）

3. **密码格式**：密码必须是加密后的哈希值，以`pbkdf2:sha256:`开头

4. **唯一性**：username和email在MongoDB中也应该是唯一的

---

## 错误排查

### 错误1：E11000 duplicate key error

**原因**：尝试插入的_id已存在

**解决**：
```javascript
// 删除冲突的文档
db.author.deleteOne({_id: 1})

// 或者清空整个集合
db.author.deleteMany({})
```

### 错误2：数据结构不匹配

**原因**：旧数据结构与新接口不兼容

**解决**：必须先清空旧数据，再插入新数据

---

## 下一步

完成MongoDB数据清理后：

1. ✅ 按照《准备Author接口截图数据.md》继续准备PostgreSQL数据
2. ✅ 验证PostgreSQL和MongoDB数据一致性
3. ✅ 按照《第四章完整截图指南.md》进行截图
4. ✅ 测试Author API接口功能

---

## 快速测试API

清理完数据后，可以测试API接口：

```bash
# 测试查询用户列表（MongoDB）
curl http://localhost:5000/api/authors?source=mongodb

# 测试查询单个用户（MongoDB）
curl http://localhost:5000/api/authors/1?source=mongodb

# 测试用户注册（会同时写入PostgreSQL和MongoDB）
curl -X POST http://localhost:5000/api/authors \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "test123",
    "email": "test@example.com",
    "nickname": "测试用户"
  }'
```
