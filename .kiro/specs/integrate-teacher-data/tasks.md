# Implementation Plan: 集成老师提供的数据源

## Overview

本实施计划将老师提供的三个预置数据源（erp-api-postgres、erp-api-mongo、erp-api-photo）集成到现有 ERP 系统中。实施策略采用渐进式集成，先配置 Docker Compose，再修改应用配置，最后集成前端照片显示功能。

## Tasks

- [x] 1. 备份现有配置文件
  - 备份 docker-compose.yml
  - 备份 app/config.py
  - 备份 .env.example
  - 创建备份目录 backup/
  - _Requirements: 所有需求的前置条件_

- [x] 2. 更新 Docker Compose 配置
  - [x] 2.1 添加 erp-api-postgres 服务配置
    - 使用镜像 registry.cn-hangzhou.aliyuncs.com/majianle/erp-api-postgres:v1
    - 配置端口映射 5432:5432
    - 设置环境变量（USERNAME=api, PASSWORD=api, DBNAME=erp_api）
    - _Requirements: 1.4_
  
  - [x] 2.2 添加 erp-api-mongo 服务配置
    - 使用镜像 registry.cn-hangzhou.aliyuncs.com/majianle/erp-api-mongo:v1
    - 配置端口映射 27017:27017
    - 设置环境变量（USERNAME=api, PASSWORD=api, DBNAME=erp_api）
    - _Requirements: 2.4_
  
  - [x] 2.3 添加 erp-api-photo 服务配置
    - 使用镜像 registry.cn-hangzhou.aliyuncs.com/majianle/erp-api-photo:v1
    - 配置端口映射 9999:80
    - _Requirements: 3.4_
  
  - [x] 2.4 更新 Flask 应用服务配置
    - 添加对三个数据源服务的依赖（depends_on）
    - 更新环境变量指向新的数据源
    - 配置网络连接
    - _Requirements: 4.2, 4.3_
  
  - [x] 2.5 注释或移除自建数据库服务
    - 注释掉原有的 postgres 服务
    - 注释掉原有的 mongodb 服务
    - 保留 Neo4j 和 Redis 服务
    - _Requirements: 4.5_

- [x] 3. 更新应用配置文件
  - [x] 3.1 修改 app/config.py
    - 更新 POSTGRES_CONFIG 默认值（database='erp_api', user='api', password='api'）
    - 更新 MONGO_CONFIG 默认值（database='erp_api', username='api', password='api'）
    - 添加 PHOTO_SERVICE_URL 配置项
    - _Requirements: 5.1, 5.2, 5.3_
  
  - [x] 3.2 更新 .env.example 文件
    - 更新 PostgreSQL 环境变量示例
    - 更新 MongoDB 环境变量示例
    - 添加 PHOTO_SERVICE_URL 环境变量
    - 添加配置说明注释
    - _Requirements: 5.4_
  
  - [x] 3.3 创建 .env 文件（如果不存在）
    - 复制 .env.example 为 .env
    - 设置正确的环境变量值
    - _Requirements: 5.5_

- [x] 4. 添加数据库连接验证功能
  - [x] 4.1 在 db_utils.py 中添加连接验证方法
    - 实现 verify_postgres_connection() 方法
    - 实现 verify_mongodb_connection() 方法
    - 实现 verify_all_connections() 方法
    - 验证连接到正确的数据库名称（erp_api）
    - _Requirements: 1.1, 1.3, 2.1, 2.3, 7.5_
  
  - [x] 4.2 在应用启动时执行连接验证
    - 修改 run.py 或 app/__init__.py
    - 启动时调用连接验证方法
    - 连接失败时记录错误日志
    - _Requirements: 1.3, 2.3_

- [x] 5. 创建照片服务工具函数
  - [x] 5.1 创建 app/utils/photo_utils.py
    - 实现 get_employee_photo_url(employee_number) 函数
    - 实现 get_product_photo_url(product_id) 函数
    - 从配置中读取 PHOTO_SERVICE_URL
    - _Requirements: 3.1, 3.2_
  
  - [x] 5.2 添加照片 URL 到 API 响应
    - 修改产品查询接口，添加 photo_url 字段
    - 修改员工查询接口，添加 photo_url 字段
    - _Requirements: 3.1, 3.2_

- [ ] 6. 更新前端页面显示照片
  - [ ] 6.1 创建前端照片工具函数
    - 在 frontend/js/ 中创建 photo.js
    - 实现 buildEmployeePhotoUrl(employeeNumber) 函数
    - 实现 buildProductPhotoUrl(productId) 函数
    - 实现 handleImageError(imgElement) 函数
    - _Requirements: 6.1, 6.2, 6.3, 6.4_
  
  - [ ] 6.2 添加默认占位图片
    - 在 frontend/images/ 中添加 placeholder.png
    - 或使用在线占位图服务
    - _Requirements: 6.4_
  
  - [ ] 6.3 更新产品列表页面
    - 修改 products.html 显示产品照片
    - 使用 <img> 标签加载照片
    - 添加 onerror 事件处理
    - 使用响应式设计（Bootstrap 类）
    - _Requirements: 6.1, 6.5_
  
  - [ ] 6.4 更新产品详情页面
    - 显示大尺寸产品照片
    - 添加照片加载失败处理
    - _Requirements: 6.2, 6.4_
  
  - [ ] 6.5 更新员工信息页面（如果存在）
    - 显示员工照片
    - 添加照片加载失败处理
    - _Requirements: 6.3, 6.4_

- [x] 7. 测试数据访问
  - [ ] 7.1 创建数据访问测试脚本
    - 创建 tests/test_teacher_data_integration.py
    - 测试 PostgreSQL 连接到 erp_api 数据库
    - 测试 MongoDB 连接到 erp_api 数据库
    - 测试从 PostgreSQL 查询产品数据
    - 测试从 MongoDB 查询产品数据
    - _Requirements: 7.1, 7.2, 7.3, 7.5_
  
  - [ ] 7.2 测试照片服务访问
    - 测试员工照片 URL 访问
    - 测试产品照片 URL 访问
    - 验证照片文件存在
    - _Requirements: 3.1, 3.2_
  
  - [ ] 7.3 验证数据一致性
    - 对比 PostgreSQL 和 MongoDB 中的相同产品数据
    - 验证基本字段（名称、价格、分类）一致
    - _Requirements: 7.4_

- [ ] 8. 更新项目文档
  - [ ] 8.1 更新 README.md
    - 添加老师数据源的说明
    - 更新启动步骤（docker-compose up）
    - 说明如何访问照片服务
    - _Requirements: 8.1_
  
  - [ ] 8.2 更新 DEPLOYMENT.md
    - 更新部署步骤
    - 添加数据源容器的配置说明
    - 添加端口映射说明
    - _Requirements: 8.2, 8.5_
  
  - [ ] 8.3 创建配置文档
    - 创建 CONFIGURATION.md
    - 说明所有环境变量的含义
    - 说明数据库连接参数
    - 说明照片服务配置
    - _Requirements: 8.3, 8.4_

- [ ] 9. 端到端测试
  - [ ] 9.1 启动所有服务
    - 执行 docker-compose up
    - 验证所有容器启动成功
    - 检查容器日志无错误
    - _Requirements: 4.3_
  
  - [ ] 9.2 测试产品功能
    - 访问产品列表页面
    - 验证产品数据正确显示
    - 验证产品照片正确加载
    - _Requirements: 6.1, 7.1_
  
  - [ ] 9.3 测试员工功能
    - 访问员工信息页面
    - 验证员工数据正确显示
    - 验证员工照片正确加载
    - _Requirements: 6.3, 7.3_
  
  - [ ] 9.4 测试错误处理
    - 停止照片服务，验证占位图显示
    - 查询不存在的数据，验证错误提示
    - _Requirements: 3.3, 6.4_

- [ ] 10. 最终检查和清理
  - 检查所有配置文件格式正确
  - 移除调试代码和注释
  - 验证所有文档更新完整
  - 提交代码到版本控制系统
  - _Requirements: 所有需求_

## Notes

- 任务按照依赖顺序排列，建议按顺序执行
- 每个任务完成后应该进行基本验证
- 遇到问题时参考设计文档的错误处理部分
- 保持与现有代码风格一致
- 所有修改都应该向后兼容
