-- Complete admin workbench, market monitor, and ops audit compatibility.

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

ALTER TABLE alerts
    ALTER COLUMN evidence TYPE TEXT USING evidence::text;

ALTER TABLE operation_logs
    ADD COLUMN IF NOT EXISTS module VARCHAR(50),
    ADD COLUMN IF NOT EXISTS result VARCHAR(20),
    ADD COLUMN IF NOT EXISTS error_msg TEXT,
    ADD COLUMN IF NOT EXISTS request_params JSONB,
    ADD COLUMN IF NOT EXISTS response_data JSONB,
    ADD COLUMN IF NOT EXISTS user_agent TEXT;

CREATE INDEX IF NOT EXISTS idx_alerts_status_level_created_at ON alerts(status, level, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_alerts_market_source ON alerts(source, status, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_alerts_target_user ON alerts(target_user_id);
CREATE INDEX IF NOT EXISTS idx_operation_logs_module_created_at ON operation_logs(module, created_at DESC);

INSERT INTO permissions (perm_name, perm_code, parent_id, type, sort_order)
VALUES
    ('工作台数据查看', 'sys:dashboard:view', 10, 'button', 1),
    ('实时监管大盘', 'sys:market:monitor', 20, 'menu', 1),
    ('操作审计', 'sys:ops:audit', 30, 'menu', 1),
    ('备份恢复', 'sys:ops:backup', 30, 'menu', 3)
ON CONFLICT (perm_code) DO UPDATE
SET perm_name = EXCLUDED.perm_name,
    parent_id = EXCLUDED.parent_id,
    type = EXCLUDED.type,
    sort_order = EXCLUDED.sort_order;

INSERT INTO role_permissions (role_id, perm_id)
SELECT 1, p.perm_id
FROM permissions p
WHERE p.perm_code IN (
    'sys:dashboard:view',
    'sys:market:monitor',
    'sys:ops:audit',
    'sys:ops:backup'
)
ON CONFLICT (role_id, perm_id) DO NOTHING;

INSERT INTO users (username, password, email, role_type, status)
VALUES (
    'risk_hr_demo',
    '$2a$10$7JB720yubVSZvUI0rEqK/.VqGOZTH.ulu33dHOiBE8ByOhJIrdAu2',
    'risk_hr_demo@zhihang.local',
    'hr',
    'active'
)
ON CONFLICT (username) DO UPDATE
SET status = 'active',
    role_type = 'hr',
    frozen_expire = NULL;

INSERT INTO user_roles (user_id, role_id)
SELECT u.user_id, 3
FROM users u
WHERE u.username = 'risk_hr_demo'
ON CONFLICT (user_id, role_id) DO NOTHING;

INSERT INTO alerts (
    level, source, message, status, service_name, target_user_id, target_ip,
    target_type, rule_name, evidence, created_at
)
SELECT
    'P0',
    'SpamEngine',
    '风险账号 risk_hr_demo 在 60 秒内重复发布 38 个高度相似岗位，疑似招聘广场灌水',
    'active',
    'job-service',
    u.user_id,
    '10.21.8.34',
    'hr',
    '高频重复岗位发布',
    '{"signals":["duplicate_title","burst_publish","low_credit_company"],"window":"60s","count":38}',
    NOW() - INTERVAL '6 minutes'
FROM users u
WHERE u.username = 'risk_hr_demo'
  AND NOT EXISTS (
      SELECT 1 FROM alerts a
      WHERE a.source = 'SpamEngine'
        AND a.message LIKE '风险账号 risk_hr_demo%'
        AND a.status = 'active'
  );

INSERT INTO alerts (
    level, source, message, status, service_name, target_ip,
    target_type, rule_name, evidence, created_at
)
SELECT
    'P1',
    'CrawlerDetector',
    'IP 172.16.9.88 在 30 秒内拉取简历详情 420 次，已触发简历爬取风险',
    'active',
    'resume-service',
    '172.16.9.88',
    'ip',
    '简历批量抓取',
    '{"signals":["resume_detail_spike","no_apply_intent"],"window":"30s","count":420}',
    NOW() - INTERVAL '18 minutes'
WHERE NOT EXISTS (
    SELECT 1 FROM alerts a
    WHERE a.source = 'CrawlerDetector'
      AND a.message LIKE 'IP 172.16.9.88%'
      AND a.status = 'active'
);

INSERT INTO alerts (
    level, source, message, status, service_name, target_type, rule_name,
    evidence, created_at
)
SELECT
    'P2',
    'RateLimiter',
    '企业认证接口出现异常高频提交，系统已临时限流等待人工核查',
    'acknowledged',
    'company-service',
    'company',
    '企业认证高频提交',
    '{"signals":["cert_submit_spike","same_credit_code_retry"],"window":"5m","count":19}',
    NOW() - INTERVAL '1 hour'
WHERE NOT EXISTS (
    SELECT 1 FROM alerts a
    WHERE a.source = 'RateLimiter'
      AND a.message LIKE '企业认证接口出现异常高频提交%'
);

INSERT INTO operation_logs (
    operator_id, operator_type, action, target_type, target_id, details,
    ip_address, module, result, created_at
)
SELECT
    1,
    'admin',
    'seed_market_monitor',
    'system',
    0,
    '{"reason":"初始化招聘广场监管演示数据"}'::jsonb,
    '127.0.0.1',
    'market_monitor',
    'success',
    NOW()
WHERE NOT EXISTS (
    SELECT 1 FROM operation_logs
    WHERE action = 'seed_market_monitor'
      AND module = 'market_monitor'
);
