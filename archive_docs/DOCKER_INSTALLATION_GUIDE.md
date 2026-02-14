# Docker Desktop 安装指南（Windows）

## 第一步：下载Docker Desktop

浏览器应该已经打开了Docker官网。如果没有，请访问：
https://www.docker.com/products/docker-desktop

1. 点击页面上的 **"Download for Windows"** 按钮
2. 下载文件名类似：`Docker Desktop Installer.exe`
3. 文件大小约500MB，请耐心等待下载完成

## 第二步：安装Docker Desktop

### ⚠️ 重要说明：安装位置问题

**Docker Desktop默认只能安装在C盘**，安装程序不提供选择安装位置的选项。

但是，**Docker镜像和容器数据可以移动到其他盘**！有以下解决方案：

#### 方案A：先安装到C盘，后续移动数据（推荐）

1. 先正常安装到C盘（程序文件约500MB）
2. 安装完成后，将Docker数据目录移动到其他盘（数据可能很大）
3. 详细步骤见下文"第七步：移动Docker数据到其他盘"

#### 方案B：使用符号链接安装到其他盘（高级）

需要在安装前创建符号链接，较复杂，不推荐新手使用。

#### 方案C：检查C盘空间是否足够

```powershell
# 检查C盘剩余空间
Get-PSDrive C
```

**建议**：
- Docker程序本身：约500MB-1GB
- 镜像和容器数据：建议预留10-20GB
- 如果C盘空间充足（>20GB），可以先安装，后续再移动数据

### 2.1 运行安装程序

1. 双击下载的 `Docker Desktop Installer.exe`
2. 如果出现用户账户控制(UAC)提示，点击"是"

### 2.2 安装配置

安装程序会显示配置选项：

✅ **推荐勾选**：
- `Use WSL 2 instead of Hyper-V` (使用WSL 2而不是Hyper-V)
- `Add shortcut to desktop` (添加桌面快捷方式)

⚠️ **注意**：安装程序不会让您选择安装位置，会自动安装到：
- 程序文件：`C:\Program Files\Docker\Docker`
- 数据文件：`C:\Users\您的用户名\AppData\Local\Docker`

点击 **"Ok"** 开始安装

### 2.3 等待安装

- 安装过程需要5-10分钟
- 会显示进度条
- 请勿关闭安装程序

### 2.4 完成安装

安装完成后：
1. 点击 **"Close and restart"**（关闭并重启）
2. **重要**：必须重启计算机才能完成安装

## 第三步：首次启动Docker Desktop

### 3.1 重启后启动

1. 重启计算机后，Docker Desktop应该会自动启动
2. 如果没有自动启动，双击桌面上的"Docker Desktop"图标
3. 或者从开始菜单搜索"Docker Desktop"

### 3.2 接受服务条款

首次启动时会显示服务条款：
1. 阅读服务条款
2. 勾选 `I accept the terms`
3. 点击 **"Accept"**

### 3.3 可选：跳过登录

Docker会询问是否登录：
- 如果有Docker账号，可以登录
- **推荐**：点击 **"Skip"** 跳过登录（不影响使用）

### 3.4 等待Docker启动

- 窗口底部会显示 "Docker Desktop is starting..."
- 等待状态变为 "Docker Desktop is running"
- 左下角图标变为绿色表示运行正常
- 首次启动可能需要2-3分钟

## 第四步：验证安装

### 4.1 打开PowerShell

1. 按 `Win + X`
2. 选择"Windows PowerShell"或"终端"

### 4.2 运行验证命令

```powershell
docker --version
```

**预期输出**：
```
Docker version 24.x.x, build xxxxxxx
```

```powershell
docker ps
```

**预期输出**：
```
CONTAINER ID   IMAGE     COMMAND   CREATED   STATUS    PORTS     NAMES
```
（空列表是正常的，表示当前没有运行的容器）

## 第五步：启动老师的数据库容器

### 5.1 启动PostgreSQL容器

```powershell
cd "C:\Users\zzh\Desktop\软件开发&网络实践\大作业\erp-api-postgres\erp-api-postgres"
docker-compose up -d
```

**预期输出**：
```
Creating network "erp-api-postgres_default" with the default driver
Pulling erp-api-postgres (registry.cn-hangzhou.aliyuncs.com/majianle/erp-api-postgres:v1)...
...
Creating erp-api-postgres ... done
```

### 5.2 启动MongoDB容器

```powershell
cd "C:\Users\zzh\Desktop\软件开发&网络实践\大作业\erp-api-mongo_240202\erp-api-mongo_240202"
docker-compose up -d
```

**预期输出**：
```
Creating erp-api-mongo ... done
```

### 5.3 启动照片服务容器

```powershell
cd "C:\Users\zzh\Desktop\软件开发&网络实践\大作业\erp-api-photo\erp-api-photo"
docker-compose up -d
```

**预期输出**：
```
Creating erp-api-photo ... done
```

### 5.4 验证容器运行状态

```powershell
docker ps
```

**预期输出**：应该看到3个容器在运行
```
CONTAINER ID   IMAGE                                                              STATUS    PORTS                    NAMES
xxxxxxxxxx     registry.cn-hangzhou.aliyuncs.com/majianle/erp-api-postgres:v1   Up        0.0.0.0:5432->5432/tcp   erp-api-postgres
xxxxxxxxxx     registry.cn-hangzhou.aliyuncs.com/majianle/erp-api-mongo:v1      Up        0.0.0.0:27017->27017/tcp erp-api-mongo
xxxxxxxxxx     registry.cn-hangzhou.aliyuncs.com/majianle/erp-api-photo:v1      Up        0.0.0.0:9999->80/tcp     erp-api-photo
```

## 第六步：检查数据库结构

容器启动后，请运行以下命令并将输出发送给我：

### 6.1 PostgreSQL结构检查

```powershell
# 查看所有表
docker exec -it erp-api-postgres psql -U api -d erp_api -c "\dt"

# 查看products表结构
docker exec -it erp-api-postgres psql -U api -d erp_api -c "\d products"

# 查看orders表结构
docker exec -it erp-api-postgres psql -U api -d erp_api -c "\d orders"

# 查看order_details表结构
docker exec -it erp-api-postgres psql -U api -d erp_api -c "\d order_details"

# 查看employees表结构
docker exec -it erp-api-postgres psql -U api -d erp_api -c "\d employees"

# 查看customers表结构
docker exec -it erp-api-postgres psql -U api -d erp_api -c "\d customers"

# 查看实际数据示例
docker exec -it erp-api-postgres psql -U api -d erp_api -c "SELECT * FROM products LIMIT 1;"
docker exec -it erp-api-postgres psql -U api -d erp_api -c "SELECT * FROM orders LIMIT 1;"
docker exec -it erp-api-postgres psql -U api -d erp_api -c "SELECT * FROM employees LIMIT 1;"
```

### 6.2 MongoDB结构检查

```powershell
# 查看所有集合
docker exec -it erp-api-mongo mongosh -u api -p api --authenticationDatabase admin erp_api --eval "db.getCollectionNames()"

# 查看products文档
docker exec -it erp-api-mongo mongosh -u api -p api --authenticationDatabase admin erp_api --eval "db.products.findOne()"

# 查看orders文档
docker exec -it erp-api-mongo mongosh -u api -p api --authenticationDatabase admin erp_api --eval "db.orders.findOne()"
```

## 常见问题

### Q1: 提示"WSL 2 installation is incomplete"

**解决方案**：
1. 访问：https://aka.ms/wsl2kernel
2. 下载并安装WSL 2 Linux内核更新包
3. 重启Docker Desktop

### Q2: 提示"Hardware assisted virtualization and data execution protection must be enabled"

**解决方案**：
1. 重启计算机
2. 进入BIOS设置（通常按F2、F10或Del键）
3. 找到"Virtualization Technology"或"Intel VT-x"
4. 设置为"Enabled"
5. 保存并退出BIOS

### Q3: Docker Desktop启动很慢或卡住

**解决方案**：
1. 关闭Docker Desktop
2. 打开任务管理器，结束所有Docker相关进程
3. 重新启动Docker Desktop
4. 如果还是不行，重启计算机

### Q4: 容器启动失败，提示端口被占用

**解决方案**：
```powershell
# 检查端口占用
netstat -ano | findstr :5432
netstat -ano | findstr :27017
netstat -ano | findstr :9999

# 如果有进程占用，可以修改docker-compose.yml中的端口映射
# 例如将 5432:5432 改为 5433:5432
```

### Q5: 无法连接到数据库

**解决方案**：
1. 确认容器正在运行：`docker ps`
2. 查看容器日志：`docker logs erp-api-postgres`
3. 等待30秒让数据库完全启动
4. 检查防火墙设置

## 第七步：移动Docker数据到其他盘（可选）

如果C盘空间不足，可以将Docker数据移动到其他盘：

### 7.1 停止Docker Desktop

1. 右键点击任务栏的Docker图标
2. 选择"Quit Docker Desktop"
3. 等待Docker完全关闭

### 7.2 打开Docker设置文件

```powershell
# 打开Docker配置文件所在目录
explorer "$env:APPDATA\Docker"
```

### 7.3 修改数据存储位置

1. 打开Docker Desktop
2. 点击右上角的设置图标（齿轮）
3. 选择"Resources" → "Advanced"
4. 找到"Disk image location"
5. 点击"Browse"选择新位置（如D:\Docker）
6. 点击"Apply & Restart"

### 7.4 使用WSL移动数据（推荐方法）

如果使用WSL 2后端，可以移动WSL数据：

```powershell
# 1. 停止Docker Desktop和WSL
wsl --shutdown

# 2. 导出WSL发行版
wsl --export docker-desktop-data D:\docker-desktop-data.tar

# 3. 注销原WSL发行版
wsl --unregister docker-desktop-data

# 4. 导入到新位置
wsl --import docker-desktop-data D:\DockerData D:\docker-desktop-data.tar --version 2

# 5. 删除临时文件
del D:\docker-desktop-data.tar

# 6. 重启Docker Desktop
```

### 7.5 验证新位置

```powershell
# 检查WSL发行版位置
wsl --list -v
```

## 下一步

安装完成并成功启动容器后：

1. ✅ 运行上面的数据库结构检查命令
2. ✅ 将所有输出复制并发送给我
3. ✅ 我将根据真实结构更新整个报告
4. ✅ 确保报告与实际数据库完全一致

## 需要帮助？

如果遇到任何问题：
1. 将错误信息截图或复制给我
2. 告诉我在哪一步遇到问题
3. 我会帮您解决

---

**预计总时间**：
- 下载：10-20分钟（取决于网速）
- 安装：5-10分钟
- 重启：2-3分钟
- 首次启动：2-3分钟
- 拉取镜像：5-10分钟（首次运行容器时）

**总计**：约30-45分钟
