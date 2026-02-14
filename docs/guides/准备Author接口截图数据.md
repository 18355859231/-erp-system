# 准备Author接口截图数据

## 快速执行指南

按照以下步骤准备Author接口的截图数据。

---

## 步骤1：创建PostgreSQL表

```bash
# 1. SSH连接到虚拟机
ssh zzh@192.168.182.134

# 2. 进入PostgreSQL容器
docker exec -it erp-api-postgres psql -U postgres -d erp_api

# 3. 执行建表SQL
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

# 4. 验证表创建成功
\d t_author

# 5. 查看表结构（用于截图）
\d+ t_author
```

---

## 步骤2：PostgreSQL插入测试数据

```sql
-- 插入用户1（用于截图）
INSERT INTO t_author (username, password, email, nickname)
VALUES ('zhouzh', 'pbkdf2:sha256:600000$test$hashedpassword', 
        'zhouzh@example.com', '周志豪')
RETURNING id, username, email, nickname, created_at;

-- 插入用户2
INSERT INTO t_author (username, password, email, nickname)
VALUES ('liuxy', 'pbkdf2:sha256:600000$test$hashedpassword', 
        'liuxy@example.com', '刘欣怡')
RETURNING id, username, email, nickname, created_at;

-- 插入用户3
INSERT INTO t_author (username, password, email, nickname)
VALUES ('maxy', 'pbkdf2:sha256:600000$test$hashedpassword', 
        'maxy@example.com', '马欣月')
RETURNING id, username, email, nickname, created_at;

-- 查询所有用户（不显示密码）- 用于截图
SELECT id, username, email, nickname, created_at
FROM t_author
ORDER BY id;

-- 查询单个用户 - 用于截图
SELECT id, username, email, nickname, created_at
FROM t_author
WHERE id = 1;

-- 验证唯一性约束（应该报错）- 用于截图
INSERT INTO t_author (username, password, email, nickname)
VALUES ('zhouzh', 'test', 'another@example.com', '测试');
-- 预期错误：ERROR:  duplicate key value violates unique constraint "t_author_username_key"

-- 验证邮箱唯一性（应该报错）- 用于截图
INSERT INTO t_author (username, password, email, nickname)
VALUES ('test', 'test', 'zhouzh@example.com', '测试');
-- 预期错误：ERROR:  duplicate key value violates unique constraint "t_author_email_key"

-- 查询用户数量
SELECT COUNT(*) as total_users FROM t_author;
```

---

## 步骤3：MongoDB插入测试数据

```bash
# 1. 进入MongoDB容器
docker exec -it erp-api-mongo mongosh

# 2. 切换到erp数据库
use erp

# 3. 清空现有数据（如果有）
db.author.deleteMany({})
```

```javascript
// 4. 插入测试用户（用于截图）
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

// 5. 查询所有用户（不显示密码）- 用于截图
db.author.find({}, {password: 0}).pretty()

// 6. 查询单个用户（不显示密码）- 用于截图
db.author.findOne({_id: 1}, {password: 0})

// 7. 查询用户数量 - 用于截图
db.author.countDocuments()

// 8. 查询特定用户名 - 用于截图
db.author.findOne({username: "zhouzh"}, {password: 0})

// 9. 查询特定邮箱 - 用于截图
db.author.findOne({email: "liuxy@example.com"}, {password: 0})
```

---

## 步骤4：验证双写一致性

### PostgreSQL验证

```sql
-- 查询所有用户ID和用户名
SELECT id, username, email, nickname
FROM t_author
ORDER BY id;
```

### MongoDB验证

```javascript
// 查询所有用户ID和用户名
db.author.find({}, {_id: 1, username: 1, email: 1, nickname: 1, password: 0}).sort({_id: 1})
```

### 对比结果

确保两个数据库中的数据一致：
- ID相同（PostgreSQL的id = MongoDB的_id）
- 用户名相同
- 邮箱相同
- 昵称相同
- 密码哈希相同

---

## 步骤5：准备代码截图

### PostgreSQL代码截图

打开文件：`erp-api/app/routes/authors.py`

需要截图的函数：
1. `create_author()` - 用户注册函数
   - 包含密码加密
   - 包含唯一性检查
   - 包含PostgreSQL INSERT
   - 包含MongoDB双写

### MongoDB代码截图

打开文件：`erp-api/app/routes/authors.py`

需要截图的函数：
1. `get_authors()` - 查询用户列表
   - 包含source参数处理
   - 包含MongoDB查询
   - 包含密码过滤
   - 包含字段转换

2. `get_author(author_id)` - 查询单个用户
   - 包含MongoDB findOne
   - 包含密码过滤

---

## 截图检查清单

### PostgreSQL截图（2张）

- [ ] **代码截图**：
  - [ ] create_author()函数完整显示
  - [ ] 密码加密代码清晰
  - [ ] 唯一性检查代码清晰
  - [ ] PostgreSQL INSERT语句清晰
  - [ ] MongoDB双写代码清晰
  - [ ] 代码语法高亮正常

- [ ] **执行结果截图**：
  - [ ] 建表SQL语句显示
  - [ ] 插入用户SQL和返回ID显示
  - [ ] 查询用户结果显示（不含密码）
  - [ ] 唯一性约束错误信息显示
  - [ ] 终端提示符清晰可见

### MongoDB截图（2张）

- [ ] **代码截图**：
  - [ ] get_authors()函数完整显示
  - [ ] get_author()函数完整显示
  - [ ] source参数处理清晰
  - [ ] 密码过滤代码清晰
  - [ ] 字段转换代码清晰
  - [ ] 代码语法高亮正常

- [ ] **执行结果截图**：
  - [ ] insertMany命令显示
  - [ ] 插入结果显示
  - [ ] 查询用户列表显示（不含password）
  - [ ] 查询单个用户显示
  - [ ] 用户数量统计显示
  - [ ] 终端提示符清晰可见

---

## 常见问题

### Q1: 表已存在怎么办？

```sql
-- 删除表重新创建
DROP TABLE IF EXISTS t_author CASCADE;

-- 然后重新执行建表SQL
```

### Q2: MongoDB数据已存在怎么办？

```javascript
// 清空集合
db.author.deleteMany({})

// 然后重新插入数据
```

### Q3: 密码哈希值太长怎么办？

这是正常的，密码加密后会生成很长的哈希值。截图时确保：
- 使用等宽字体
- 适当调整终端宽度
- 或者使用 `\x` 命令切换到扩展显示模式（PostgreSQL）

### Q4: 如何验证密码加密？

```sql
-- PostgreSQL查看密码字段
SELECT id, username, LEFT(password, 30) as password_preview
FROM t_author;
```

```javascript
// MongoDB查看密码字段
db.author.find({}, {username: 1, password: 1}).limit(1)
```

密码应该以 `pbkdf2:sha256:` 开头。

---

## 下一步

完成数据准备后：
1. 按照《第四章完整截图指南.md》进行截图
2. 确保所有截图清晰可读
3. 保存截图到 `erp-api/screenshots/` 目录
4. 将截图插入到 `4_数据接口实现.md` 文档中
