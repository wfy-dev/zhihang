-- 数据认领记录表
CREATE TABLE IF NOT EXISTS data_claim_record (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL,
    data_source VARCHAR(20) NOT NULL,
    external_record_id BIGINT NOT NULL,
    id_card VARCHAR(18) NOT NULL,
    name VARCHAR(50) NOT NULL,
    status VARCHAR(20) DEFAULT 'pending',
    reviewed_by BIGINT,
    reviewed_at TIMESTAMP,
    review_remark VARCHAR(500),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 创建索引
CREATE INDEX IF NOT EXISTS idx_data_claim_user_id ON data_claim_record(user_id);
CREATE INDEX IF NOT EXISTS idx_data_claim_external_record ON data_claim_record(data_source, external_record_id);
CREATE INDEX IF NOT EXISTS idx_data_claim_status ON data_claim_record(status);
CREATE INDEX IF NOT EXISTS idx_data_claim_created_at ON data_claim_record(created_at DESC);

-- 添加表和字段注释
COMMENT ON TABLE data_claim_record IS '数据认领记录表';
COMMENT ON COLUMN data_claim_record.user_id IS '认领人用户ID';
COMMENT ON COLUMN data_claim_record.data_source IS '数据源类型（record1:基础台账, record2:详细服务台账）';
COMMENT ON COLUMN data_claim_record.external_record_id IS '外部数据记录ID';
COMMENT ON COLUMN data_claim_record.id_card IS '身份证号（用于匹配验证）';
COMMENT ON COLUMN data_claim_record.name IS '姓名（用于匹配验证）';
COMMENT ON COLUMN data_claim_record.status IS '认领状态（pending:待审核, approved:已通过, rejected:已拒绝, cancelled:已取消）';
COMMENT ON COLUMN data_claim_record.reviewed_by IS '审核人ID（管理员ID）';
COMMENT ON COLUMN data_claim_record.reviewed_at IS '审核时间';
COMMENT ON COLUMN data_claim_record.review_remark IS '审核备注';
COMMENT ON COLUMN data_claim_record.created_at IS '创建时间';
COMMENT ON COLUMN data_claim_record.updated_at IS '更新时间';
