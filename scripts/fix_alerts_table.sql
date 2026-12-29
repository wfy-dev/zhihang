-- 修复 alerts 表结构，添加缺失的列
-- 此脚本用于解决 "column target_user_id does not exist" 错误

-- 连接到 zhihang 数据库后执行以下命令：
-- psql -h localhost -U postgres -d zhihang -f fix_alerts_table.sql

BEGIN;

-- 1. 添加缺失的列到 alerts 表
ALTER TABLE alerts
    ADD COLUMN IF NOT EXISTS service_name VARCHAR(100),
    ADD COLUMN IF NOT EXISTS handler_name VARCHAR(100),
    ADD COLUMN IF NOT EXISTS assigned_at TIMESTAMP,
    ADD COLUMN IF NOT EXISTS resolve_note TEXT,
    ADD COLUMN IF NOT EXISTS target_user_id BIGINT,
    ADD COLUMN IF NOT EXISTS target_ip VARCHAR(45),
    ADD COLUMN IF NOT EXISTS target_type VARCHAR(40),
    ADD COLUMN IF NOT EXISTS rule_name VARCHAR(120),
    ADD COLUMN IF NOT EXISTS evidence TEXT;

-- 2. 修改 evidence 字段类型为 TEXT（如果还不是）
DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM information_schema.columns 
        WHERE table_name = 'alerts' AND column_name = 'evidence' AND data_type != 'text'
    ) THEN
        ALTER TABLE alerts ALTER COLUMN evidence TYPE TEXT USING evidence::text;
    END IF;
END $$;

-- 3. 创建索引以提高查询性能
CREATE INDEX IF NOT EXISTS idx_alerts_status_level_created_at ON alerts(status, level, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_alerts_market_source ON alerts(source, status, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_alerts_target_user ON alerts(target_user_id);

COMMIT;

-- 验证表结构
\d alerts
