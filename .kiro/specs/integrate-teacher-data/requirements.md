# Requirements Document: 集成老师提供的数据源

## Introduction

本需求文档描述了将老师提供的三个预置数据源（erp-api-mongo、erp-api-postgres、erp-api-photo）集成到现有 ERP 系统中的需求。这是大作业的必要要求，系统必须使用老师提供的数据而不是自建的空数据库。

## Glossary

- **ERP_System**: 当前开发的进销存管理系统
- **Teacher_Data_Sources**: 老师提供的三个预置数据源容器
- **PostgreSQL_API**: 老师提供的 PostgreSQL 数据库容器，包含 erp_api 数据库
- **MongoDB_API**: 老师提供的 MongoDB 数据库容器，包含 erp_api 数据库
- **Photo_Service**: 老师提供的照片服务容器，提供员工和产品照片
- **Docker_Compose**: 容器编排工具，用于管理多个容器
- **Database_Connection**: 数据库连接配置

## Requirements

### Requirement 1: 集成 PostgreSQL 数据源

**User Story:** 作为开发者，我想要使用老师提供的 PostgreSQL 数据源，以便系统能够访问预置的关系型数据。

#### Acceptance Criteria

1. WHEN THE ERP_System 启动时 THEN THE System SHALL 连接到 erp-api-postgres 容器的 erp_api 数据库
2. WHEN 查询产品、订单、员工等数据时 THEN THE System SHALL 从 erp_api 数据库获取数据而不是 erp_db
3. WHEN THE PostgreSQL_API 容器未运行时 THEN THE System SHALL 返回明确的错误信息
4. THE Docker_Compose SHALL 包含 erp-api-postgres 服务配置
5. THE Database_Connection 配置 SHALL 使用正确的认证信息（USERNAME=api, PASSWORD=api, DBNAME=erp_api）

### Requirement 2: 集成 MongoDB 数据源

**User Story:** 作为开发者，我想要使用老师提供的 MongoDB 数据源，以便系统能够访问预置的文档型数据。

#### Acceptance Criteria

1. WHEN THE ERP_System 启动时 THEN THE System SHALL 连接到 erp-api-mongo 容器的 erp_api 数据库
2. WHEN 查询 MongoDB 中的产品、订单等数据时 THEN THE System SHALL 从 erp_api 数据库获取数据
3. WHEN THE MongoDB_API 容器未运行时 THEN THE System SHALL 返回明确的错误信息
4. THE Docker_Compose SHALL 包含 erp-api-mongo 服务配置
5. THE Database_Connection 配置 SHALL 使用正确的认证信息（USERNAME=api, PASSWORD=api, DBNAME=erp_api）

### Requirement 3: 集成照片服务

**User Story:** 作为用户，我想要在产品和员工页面看到照片，以便更直观地识别产品和员工信息。

#### Acceptance Criteria

1. WHEN 显示员工信息时 THEN THE System SHALL 从 Photo_Service 加载员工照片（格式：http://localhost:9999/photo/employee/员工编号.jpg）
2. WHEN 显示产品信息时 THEN THE System SHALL 从 Photo_Service 加载产品照片（格式：http://localhost:9999/photo/product/产品编号.jpg）
3. WHEN 照片加载失败时 THEN THE System SHALL 显示默认占位图片
4. THE Docker_Compose SHALL 包含 erp-api-photo 服务配置
5. THE Photo_Service SHALL 在端口 9999 上提供 HTTP 服务

### Requirement 4: 更新 Docker Compose 配置

**User Story:** 作为开发者，我想要通过 Docker Compose 统一管理所有服务，以便简化部署和运行流程。

#### Acceptance Criteria

1. THE Docker_Compose 文件 SHALL 包含所有老师提供的数据源服务
2. THE Docker_Compose 文件 SHALL 配置正确的网络连接，使 ERP_System 能访问所有数据源
3. WHEN 执行 docker-compose up 时 THEN 所有服务 SHALL 按正确的依赖顺序启动
4. THE Docker_Compose 文件 SHALL 配置正确的端口映射
5. THE Docker_Compose 文件 SHALL 移除或注释掉自建的空数据库服务

### Requirement 5: 更新数据库连接配置

**User Story:** 作为开发者，我想要更新应用的数据库连接配置，以便连接到老师提供的数据源而不是自建数据库。

#### Acceptance Criteria

1. THE config.py 文件 SHALL 更新 PostgreSQL 连接参数指向 erp-api-postgres
2. THE config.py 文件 SHALL 更新 MongoDB 连接参数指向 erp-api-mongo
3. THE 环境变量配置 SHALL 使用正确的数据库名称（erp_api）
4. THE 环境变量配置 SHALL 使用正确的认证信息（api/api）
5. WHEN 应用启动时 THEN THE System SHALL 成功连接到所有数据源

### Requirement 6: 更新前端页面显示照片

**User Story:** 作为用户，我想要在前端页面看到产品和员工的照片，以便获得更好的视觉体验。

#### Acceptance Criteria

1. WHEN 显示产品列表时 THEN 每个产品 SHALL 显示对应的产品照片
2. WHEN 显示产品详情时 THEN THE System SHALL 显示大尺寸的产品照片
3. WHEN 显示员工信息时 THEN THE System SHALL 显示员工照片
4. WHEN 照片 URL 无效或加载失败时 THEN THE System SHALL 显示默认占位图片
5. THE 照片显示 SHALL 使用响应式设计，适配不同屏幕尺寸

### Requirement 7: 验证数据访问

**User Story:** 作为开发者，我想要验证系统能正确访问老师提供的数据，以便确保集成成功。

#### Acceptance Criteria

1. WHEN 调用产品查询接口时 THEN THE System SHALL 返回 erp_api 数据库中的产品数据
2. WHEN 调用订单查询接口时 THEN THE System SHALL 返回 erp_api 数据库中的订单数据
3. WHEN 调用员工查询接口时 THEN THE System SHALL 返回 erp_api 数据库中的员工数据
4. THE System SHALL 能够同时从 PostgreSQL 和 MongoDB 获取相同实体的数据
5. THE 测试脚本 SHALL 验证所有数据源连接正常

### Requirement 8: 更新文档

**User Story:** 作为开发者，我想要更新项目文档，以便准确反映使用老师提供数据源的配置。

#### Acceptance Criteria

1. THE README.md SHALL 说明如何启动老师提供的数据源容器
2. THE 部署文档 SHALL 包含完整的 docker-compose 启动步骤
3. THE 配置文档 SHALL 说明数据库连接参数的含义
4. THE 文档 SHALL 包含照片服务的使用说明
5. THE 文档 SHALL 包含数据源的端口映射说明
