-- 岗位推送记录表
CREATE TABLE IF NOT EXISTS job_push_record (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT COMMENT '接收人用户ID（关联sys_user表）',
    data_source VARCHAR(20) COMMENT '外部数据源类型（record1:基础台账, record2:详细服务台账）',
    external_record_id BIGINT COMMENT '外部数据记录ID',
    job_id BIGINT NOT NULL COMMENT '推送的岗位ID',
    job_title VARCHAR(255) COMMENT '岗位标题（冗余字段，方便查询）',
    push_type VARCHAR(20) DEFAULT 'manual' COMMENT '推送方式（manual:手动推送, auto:自动匹配推送）',
    status VARCHAR(20) DEFAULT 'pending' COMMENT '推送状态（pending:待查看, viewed:已查看, applied:已投递, ignored:已忽略）',
    pushed_by BIGINT NOT NULL COMMENT '推送人ID（管理员ID）',
    pushed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '推送时间',
    viewed_at TIMESTAMP COMMENT '查看时间',
    remark VARCHAR(500) COMMENT '备注说明'
);

-- 创建索引
CREATE INDEX idx_job_push_user_id ON job_push_record(user_id);
CREATE INDEX idx_job_push_external_record ON job_push_record(data_source, external_record_id);
CREATE INDEX idx_job_push_job_id ON job_push_record(job_id);
CREATE INDEX idx_job_push_status ON job_push_record(status);
CREATE INDEX idx_job_push_pushed_at ON job_push_record(pushed_at DESC);

-- 添加注释
COMMENT ON TABLE job_push_record IS '岗位推送记录表';
COMMENT ON COLUMN job_push_record.user_id IS '接收人用户ID（关联sys_user表）';
COMMENT ON COLUMN job_push_record.data_source IS '外部数据源类型（record1:基础台账, record2:详细服务台账）';
COMMENT ON COLUMN job_push_record.external_record_id IS '外部数据记录ID';
COMMENT ON COLUMN job_push_record.job_id IS '推送的岗位ID';
COMMENT ON COLUMN job_push_record.job_title IS '岗位标题（冗余字段，方便查询）';
COMMENT ON COLUMN job_push_record.push_type IS '推送方式（manual:手动推送, auto:自动匹配推送）';
COMMENT ON COLUMN job_push_record.status IS '推送状态（pending:待查看, viewed:已查看, applied:已投递, ignored:已忽略）';
COMMENT ON COLUMN job_push_record.pushed_by IS '推送人ID（管理员ID）';
COMMENT ON COLUMN job_push_record.pushed_at IS '推送时间';
COMMENT ON COLUMN job_push_record.viewed_at IS '查看时间';
COMMENT ON COLUMN job_push_record.remark IS '备注说明';
