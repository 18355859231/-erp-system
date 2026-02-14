# PostgreSQL 数据库查看方法

## 环境信息
- 虚拟机地址：192.168.182.134
- 容器名称：erp-api-postgres
- 数据库名称：erp_api
- PostgreSQL 端口：5432
- PostgreSQL 版本：15.5

## 数据库凭据
- 超级用户：postgres / postgres
- 应用用户：api / api
- 数据库：erp_api

## 完整操作步骤

### 1. SSH 连接到虚拟机
```bash
ssh zzh@192.168.182.134
```

### 2. 检查容器状态
```bash
# 查看容器是否运行
docker ps -a | grep erp-api-postgres

# 如果容器未运行，启动容器
docker start erp-api-postgres
```

### 3. 进入容器
```bash
docker exec -it erp-api-postgres bash
```

### 4. 连接 PostgreSQL 数据库
```bash
# 使用 postgres 超级用户连接
psql -U postgres
```

### 5. 在 psql 中查看数据

#### 查看所有数据库
```sql
\l
```

输出示例：
```
   Name    |  Owner   | Encoding |  Collate   |   Ctype    
-----------+----------+----------+------------+------------
 erp_api   | api      | UTF8     | en_US.utf8 | en_US.utf8
 postgres  | postgres | UTF8     | en_US.utf8 | en_US.utf8
 template0 | postgres | UTF8     | en_US.utf8 | en_US.utf8
 template1 | postgres | UTF8     | en_US.utf8 | en_US.utf8
```

#### 连接到 erp_api 数据库
```sql
\c erp_api
```

输出：`You are now connected to database "erp_api" as user "postgres".`

#### 查看所有表
```sql
\dt
```

输出：
```
 Schema |      Name      | Type  | Owner
--------+----------------+-------+-------
 public | t_category     | table | api      (类别表)
 public | t_customer     | table | api      (客户表)
 public | t_employee     | table | api      (员工表)
 public | t_order        | table | api      (订单表)
 public | t_order_detail | table | api      (订单明细表)
 public | t_product      | table | api      (产品表)
 public | t_purchase     | table | api      (采购表)
 public | t_shipper      | table | api      (运输商表)
 public | t_supplier     | table | api      (供应商表)
```

**共 9 张表**

#### 查看表结构
```sql
-- 查看员工表结构
\d t_employee

-- 查看产品表结构
\d t_product

-- 查看订单表结构
\d t_order

-- 查看订单明细表结构
\d t_order_detail
```

#### 查看表数据

##### 查看数据条数
```sql
SELECT COUNT(*) FROM t_category;
SELECT COUNT(*) FROM t_customer;
SELECT COUNT(*) FROM t_employee;
SELECT COUNT(*) FROM t_order;
SELECT COUNT(*) FROM t_order_detail;
SELECT COUNT(*) FROM t_product;
SELECT COUNT(*) FROM t_purchase;
SELECT COUNT(*) FROM t_shipper;
SELECT COUNT(*) FROM t_supplier;
```

##### 查看具体数据
```sql
-- 查看前 10 条数据
SELECT * FROM t_employee LIMIT 10;
SELECT * FROM t_product LIMIT 10;
SELECT * FROM t_customer LIMIT 10;

-- 查看所有类别
SELECT * FROM t_category;

-- 查看所有运输商
SELECT * FROM t_shipper;

-- 查看订单及明细（关联查询）
SELECT o.*, od.* 
FROM t_order o 
JOIN t_order_detail od ON o.order_id = od.order_id 
LIMIT 10;
```

##### 查看特定字段
```sql
-- 查看员工编号和姓名
SELECT employee_id, employee_name FROM t_employee;

-- 查看产品名称和价格
SELECT product_name, unit_price FROM t_product LIMIT 20;

-- 查看客户信息
SELECT customer_id, company_name, contact_name FROM t_customer;
```

#### 查看表的详细信息
```sql
-- 查看表的列信息
\d+ t_employee

-- 查看表的索引
\di

-- 查看表的约束
\d t_order_detail
```

### 6. 退出
```sql
-- 退出 psql
\q
```

```bash
# 退出容器
exit

# 退出 SSH
exit
```

## 快速查询命令

### 一行命令直接查询（不进入容器）

```bash
# 查看所有表
docker exec -it erp-api-postgres psql -U postgres -d erp_api -c "\dt"

# 查看员工数据
docker exec -it erp-api-postgres psql -U postgres -d erp_api -c "SELECT * FROM t_employee LIMIT 5;"

# 查看数据统计
docker exec -it erp-api-postgres psql -U postgres -d erp_api -c "SELECT 't_employee' as table_name, COUNT(*) as count FROM t_employee UNION ALL SELECT 't_product', COUNT(*) FROM t_product UNION ALL SELECT 't_customer', COUNT(*) FROM t_customer;"
```

### 统计所有表的数据量
```sql
SELECT 
    schemaname,
    tablename,
    n_live_tup AS row_count
FROM pg_stat_user_tables
ORDER BY n_live_tup DESC;
```

### 查看数据库大小
```sql
SELECT 
    pg_database.datname,
    pg_size_pretty(pg_database_size(pg_database.datname)) AS size
FROM pg_database
WHERE datname = 'erp_api';
```

## 常用 psql 命令速查

| 命令 | 说明 |
|------|------|
| `\l` | 列出所有数据库 |
| `\c 数据库名` | 连接到指定数据库 |
| `\dt` | 列出当前数据库的所有表 |
| `\d 表名` | 查看表结构 |
| `\d+ 表名` | 查看表的详细信息 |
| `\di` | 列出所有索引 |
| `\dv` | 列出所有视图 |
| `\du` | 列出所有用户 |
| `\dn` | 列出所有模式（schema） |
| `\df` | 列出所有函数 |
| `\x` | 切换扩展显示模式（适合宽表） |
| `\q` | 退出 psql |
| `\?` | 查看所有 psql 命令帮助 |
| `\h SQL命令` | 查看 SQL 命令帮助 |

## 数据库表说明

### 核心业务表
1. **t_employee** - 员工表
   - 存储员工基本信息
   - 员工编号格式：2017001, 2019007 等

2. **t_product** - 产品表
   - 存储产品信息
   - 包含产品编号、名称、价格等

3. **t_customer** - 客户表
   - 存储客户信息
   - 包含公司名称、联系人等

4. **t_order** - 订单表
   - 存储订单主表信息
   - 包含订单编号、客户、日期等

5. **t_order_detail** - 订单明细表
   - 存储订单详细信息
   - 关联订单表和产品表

6. **t_category** - 类别表
   - 产品分类信息

7. **t_supplier** - 供应商表
   - 供应商信息

8. **t_purchase** - 采购表
   - 采购记录

9. **t_shipper** - 运输商表
   - 物流运输商信息

## 常见问题排查

### 问题 1：连接被拒绝
**错误信息：** `could not connect to server`

**解决方案：**
1. 检查容器是否运行：`docker ps | grep erp-api-postgres`
2. 检查端口映射：应该显示 `0.0.0.0:5432->5432/tcp`
3. 重启容器：`docker restart erp-api-postgres`

### 问题 2：认证失败
**错误信息：** `password authentication failed`

**解决方案：**
- 使用正确的用户名和密码
- 超级用户：`psql -U postgres`（密码：postgres）
- 应用用户：`psql -U api -d erp_api`（密码：api）

### 问题 3：找不到表
**错误信息：** `relation "表名" does not exist`

**原因：** 
1. 表名大小写敏感（PostgreSQL 默认转为小写）
2. 未连接到正确的数据库

**解决方案：**
1. 确认已连接到 erp_api 数据库：`\c erp_api`
2. 使用 `\dt` 查看实际的表名
3. 表名使用小写：`t_employee` 而不是 `T_EMPLOYEE`

### 问题 4：中文显示乱码
**解决方案：**
```sql
-- 设置客户端编码
SET client_encoding = 'UTF8';

-- 或在连接时指定
psql -U postgres -d erp_api --set=client_encoding=UTF8
```

## 从宿主机直接连接（可选）

### 使用 psql 客户端
如果虚拟机或 Windows 上安装了 PostgreSQL 客户端：

```bash
# 从虚拟机连接
psql -h 192.168.182.134 -p 5432 -U postgres -d erp_api

# 从 Windows 连接（需要安装 PostgreSQL 客户端）
psql -h 192.168.182.134 -p 5432 -U postgres -d erp_api
```

### 使用图形化工具
推荐使用以下工具：
- **pgAdmin** - PostgreSQL 官方图形化管理工具
- **DBeaver** - 通用数据库管理工具
- **DataGrip** - JetBrains 出品的数据库 IDE

**连接信息：**
- 主机：192.168.182.134
- 端口：5432
- 数据库：erp_api
- 用户名：postgres
- 密码：postgres

## 配置文件位置

### Docker Compose 配置
```
erp-api-postgres/erp-api-postgres/docker-compose.yml
```

### 容器内配置
- PostgreSQL 配置文件：`/var/lib/postgresql/data/postgresql.conf`
- 数据目录：`/var/lib/postgresql/data/`
- 日志目录：`/var/lib/postgresql/data/log/`

## 与其他服务的关系

PostgreSQL 数据库与其他服务的关系：
- **MongoDB (erp-api-mongo)**：存储非结构化数据（可能是历史数据或备份）
- **PostgreSQL (erp-api-postgres)**：存储核心业务数据（订单、员工、产品等）
- **图片服务器 (erp-api-photo)**：存储员工和产品的图片文件

**数据关联：**
- t_employee 表中的 employee_id 对应图片服务器中的员工照片文件名
- t_product 表中的 product_id 对应图片服务器中的产品照片文件名
