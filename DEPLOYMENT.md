# 快速部署指南（5步完成）

## 第1步：上传到 GitHub（10分钟）

### 使用 GitHub Desktop（最简单）

1. 下载 GitHub Desktop: https://desktop.github.com/
2. 安装并登录你的 GitHub 账号
3. 点击 "File" → "Add Local Repository"
4. 选择你的项目文件夹
5. 点击 "Publish repository"
6. 完成！

### 或使用命令行

```bash
cd 你的项目路径
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/你的用户名/erp-api.git
git push -u origin main
```

---

## 第2步：注册 Render（3分钟）

1. 访问: https://render.com
2. 点击 "Get Started"
3. 选择 "Sign up with GitHub"
4. 授权访问
5. 验证邮箱

---

## 第3步：创建数据库（5分钟）

1. 登录 Render Dashboard
2. 点击 "New +" → "PostgreSQL"
3. 填写信息：
   - Name: `erp-postgres`
   - Database: `erp_api`
   - Region: `Singapore`
   - Plan: `Free`
4. 点击 "Create Database"
5. 等待创建完成
6. **重要**：记下这些信息（稍后要用）：
   - Internal Database URL
   - Username
   - Password

---

## 第4步：部署应用（10分钟）

1. 回到 Dashboard，点击 "New +" → "Web Service"
2. 选择 "Build and deploy from a Git repository"
3. 找到你的仓库，点击 "Connect"
4. 填写配置：
   - Name: `erp-api`
   - Region: `Singapore`
   - Branch: `main`
   - Root Directory: `erp-api`（如果代码在子目录）
   - Runtime: `Python 3`
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `gunicorn run:app --bind 0.0.0.0:$PORT`
   - Plan: `Free`

5. 点击 "Advanced"，添加环境变量：

   **必须添加的变量：**
   ```
   FLASK_ENV = production
   JWT_SECRET_KEY = my-secret-key-12345
   POSTGRES_HOST = （从数据库页面复制 Internal Host）
   POSTGRES_PORT = 5432
   POSTGRES_DB = erp_api
   POSTGRES_USER = （从数据库页面复制）
   POSTGRES_PASSWORD = （从数据库页面复制）
   ```

6. 点击 "Create Web Service"
7. 等待部署完成（5-10分钟）

---

## 第5步：测试和截图（5分钟）

1. **获取访问地址**
   - 在 Web Service 页面顶部看到：`https://erp-api-xxxx.onrender.com`

2. **测试接口**
   - 打开 Postman
   - 测试：`https://你的地址/api/products`
   - 应该能看到返回数据

3. **截图**（用于报告加分）
   - Render Dashboard 截图
   - Web Service 状态显示 "Live"
   - Postman 测试成功截图
   - 数据库信息截图

---

## 完成！

现在你的项目已经部署到云端了！

把访问地址和截图放到报告里，就能拿到加分。

---

## 常见问题

**Q: 部署失败怎么办？**
A: 点击 "Logs" 查看错误信息，通常是：
- 依赖包版本问题 → 检查 requirements.txt
- 环境变量错误 → 检查是否都填写正确
- 代码错误 → 检查代码是否有语法错误

**Q: 访问很慢？**
A: 免费版15分钟不活跃会休眠，第一次访问需要30秒唤醒，这是正常的。

**Q: 需要部署 MongoDB 吗？**
A: 不是必须的，只部署 PostgreSQL 就够拿加分了。

---

## 时间估算

- 上传 GitHub: 10分钟
- 注册 Render: 3分钟
- 创建数据库: 5分钟
- 部署应用: 10分钟
- 测试截图: 5分钟

**总计: 约30-40分钟**

---

## 报告中需要写的内容

在报告中添加"项目部署"章节，包括：

1. **部署平台**: Render.com（免费云平台）
2. **部署架构**: 
   - Web服务器: Render Web Service
   - 数据库: Render PostgreSQL
   - 访问地址: https://你的地址
3. **部署过程**: 简述上述5个步骤
4. **截图**: 插入所有截图
5. **测试结果**: 说明接口测试成功

这样就能拿到部署加分了！
