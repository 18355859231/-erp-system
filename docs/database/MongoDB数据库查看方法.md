# MongoDB 数据库查看方法

## 环境信息
- 虚拟机地址：192.168.182.134
- 容器名称：erp-api-mongo
- 数据库名称：erp_api
- MongoDB 端口：27017

## 完整操作步骤

### 1. SSH 连接到虚拟机
```bash
ssh zzh@192.168.182.134
```

### 2. 检查容器状态
```bash
# 查看容器是否运行
docker ps -a | grep erp-api-mongo

# 如果容器未运行，启动容器
docker start erp-api-mongo
```

### 3. 进入容器
```bash
docker exec -it erp-api-mongo bash
```

### 4. 连接 MongoDB（关键步骤）
**重要：必须使用 root 用户连接 admin 数据库**

```bash
mongo admin -u root -p mongo
```

**认证信息说明：**
- 用户名：`root`（不是 docker-compose.yml 中的 mongo）
- 密码：`mongo`
- 认证数据库：`admin`（不是 erp_api）

### 5. 在 MongoDB Shell 中查看数据

#### 查看所有数据库
```javascript
show dbs
```

输出示例：
```
admin    0.000GB
config   0.000GB
erp_api  0.002GB
local    0.000GB
```

#### 切换到 erp_api 数据库
```javascript
use erp_api
```

#### 查看所有集合（表）
```javascript
show collections
```

输出：
```
category    (类别)
customer    (客户)
employee    (员工)
orders      (订单)
product     (产品)
purchase    (采购)
shipper     (运输商)
supplier    (供应商)
```

#### 查看数据条数
```javascript
db.category.count()
db.customer.count()
db.employee.count()
db.orders.count()
db.product.count()
db.purchase.count()
db.shipper.count()
db.supplier.count()
```

#### 查看具体数据
```javascript
// 查看单条数据
db.category.findOne()
db.customer.findOne()
db.employee.findOne()

// 查看前 5 条数据
db.product.find().limit(5).pretty()

// 查看所有数据
db.category.find().pretty()

// 按条件查询
db.product.find({price: {$gt: 100}}).pretty()
```

#### 查看集合结构
```javascript
// 查看某个集合的第一条数据（了解字段结构）
db.employee.findOne()

// 查看所有字段名
Object.keys(db.employee.findOne())
```

### 6. 退出
```javascript
// 退出 MongoDB Shell
exit
```

```bash
# 退出容器
exit

# 退出 SSH
exit
```

## 常见问题排查

### 问题 1：认证失败
**错误信息：** `Error: Authentication failed`

**原因：** 使用了错误的用户名或认证数据库

**解决方案：** 必须使用 `mongo admin -u root -p mongo`，而不是：
- ❌ `mongo -u api -p api --authenticationDatabase erp_api`
- ❌ `mongo admin -u mongo -p mongo`

### 问题 2：找不到 mongosh 命令
**错误信息：** `mongosh: executable file not found`

**原因：** 容器使用的是旧版 MongoDB 4.0.26

**解决方案：** 使用 `mongo` 命令，不是 `mongosh`

### 问题 3：无法列出集合
**错误信息：** `command find requires authentication`

**原因：** 未正确认证或使用了错误的数据库

**解决方案：** 确保先连接到 admin 数据库并使用 root 用户认证

## 配置文件位置

### Docker Compose 配置
```
erp-api-mongo_240202/erp-api-mongo_240202/docker-compose.yml
```

### 容器内配置文件
- MongoDB 配置：`/opt/bitnami/mongodb/conf/mongodb.conf`
- 初始化脚本：`/docker-entrypoint-initdb.d/init_db.sh`
- 数据目录：`/bitnami/mongodb/data/db/`
- 日志文件：`/opt/bitnami/mongodb/logs/mongodb.log`

## 环境变量
容器内的环境变量（可通过 `env` 命令查看）：
```bash
MONGODB_ROOT_PASSWORD=mongo
USERNAME=api
PASSWORD=api
MONGO_INITDB_ROOT_USERNAME=mongo
MONGO_INITDB_ROOT_PASSWORD=mongo
DBNAME=erp_api
```

**注意：** 虽然环境变量中定义了 `MONGO_INITDB_ROOT_USERNAME=mongo`，但实际创建的 root 用户名是 `root`，这是由初始化脚本决定的。

## 快速查询脚本

### 一键查看所有集合数据量
```javascript
db.getCollectionNames().forEach(function(c) {
  print(c + ": " + db[c].count() + " 条数据");
});
```

### 一键查看所有集合的示例数据
```javascript
db.getCollectionNames().forEach(function(c) {
  print("\n=== " + c + " ===");
  printjson(db[c].findOne());
});
```

### 导出所有集合的前 3 条数据
```javascript
db.getCollectionNames().forEach(function(c) {
  print("\n========== " + c + " ==========");
  db[c].find().limit(3).forEach(printjson);
});
```

## 从宿主机直接连接（可选）

如果虚拟机上安装了 MongoDB 客户端工具：
```bash
mongo --host 192.168.182.134 --port 27017 -u root -p mongo --authenticationDatabase admin
```

或使用 MongoDB Compass 图形界面工具：
- 连接字符串：`mongodb://root:mongo@192.168.182.134:27017/erp_api?authSource=admin`
