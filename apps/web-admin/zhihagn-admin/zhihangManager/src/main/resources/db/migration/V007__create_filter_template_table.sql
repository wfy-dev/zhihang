-- 筛选条件模板表
CREATE TABLE IF NOT EXISTS filter_template (
    id BIGSERIAL PRIMARY KEY,
    template_name VARCHAR(100) NOT NULL COMMENT '模板名称',
    data_source VARCHAR(20) NOT NULL COMMENT '数据来源类型（record1:基础台账, record2:详细服务台账）',
    filter_conditions TEXT NOT NULL COMMENT '筛选条件JSON字符串',
    description VARCHAR(500) COMMENT '描述说明',
    created_by BIGINT NOT NULL COMMENT '创建人ID',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '更新时间',
    is_default BOOLEAN DEFAULT FALSE COMMENT '是否默认模板',
    usage_count INTEGER DEFAULT 0 COMMENT '使用次数'
);

-- 创建索引
CREATE INDEX idx_filter_template_created_by ON filter_template(created_by);
CREATE INDEX idx_filter_template_data_source ON filter_template(data_source);
CREATE INDEX idx_filter_template_is_default ON filter_template(is_default);

-- 添加注释
COMMENT ON TABLE filter_template IS '筛选条件模板表';
COMMENT ON COLUMN filter_template.template_name IS '模板名称';
COMMENT ON COLUMN filter_template.data_source IS '数据来源类型（record1:基础台账, record2:详细服务台账）';
COMMENT ON COLUMN filter_template.filter_conditions IS '筛选条件JSON字符串';
COMMENT ON COLUMN filter_template.description IS '描述说明';
COMMENT ON COLUMN filter_template.created_by IS '创建人ID';
COMMENT ON COLUMN filter_template.created_at IS '创建时间';
COMMENT ON COLUMN filter_template.updated_at IS '更新时间';
COMMENT ON COLUMN filter_template.is_default IS '是否默认模板';
COMMENT ON COLUMN filter_template.usage_count IS '使用次数';
