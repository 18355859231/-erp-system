-- 创建t_author表（用户表）
-- 用于存储用户注册和登录信息

CREATE TABLE IF NOT EXISTS t_author (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    nickname VARCHAR(100) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 创建索引
CREATE INDEX idx_author_username ON t_author(username);
CREATE INDEX idx_author_email ON t_author(email);

-- 添加注释
COMMENT ON TABLE t_author IS '用户表';
COMMENT ON COLUMN t_author.id IS '用户ID（自增）';
COMMENT ON COLUMN t_author.username IS '用户名（唯一）';
COMMENT ON COLUMN t_author.password IS '密码（加密存储）';
COMMENT ON COLUMN t_author.email IS '邮箱（唯一）';
COMMENT ON COLUMN t_author.nickname IS '昵称';
COMMENT ON COLUMN t_author.created_at IS '创建时间';
COMMENT ON COLUMN t_author.updated_at IS '更新时间';

-- 插入示例数据（可选）
-- 注意：密码需要通过API接口注册，这里只是示例
-- INSERT INTO t_author (username, password, email, nickname) VALUES
-- ('zhouzh', 'hashed_password_here', 'zhouzh@example.com', '周志豪'),
-- ('liuxy', 'hashed_password_here', 'liuxy@example.com', '刘欣怡'),
-- ('maxy', 'hashed_password_here', 'maxy@example.com', '马欣月');
