package gzu.org.zhihangmanager.domain;

import com.baomidou.mybatisplus.annotation.*;
import lombok.Data;

import java.time.LocalDateTime;

/**
 * 筛选条件模板
 * 用于保存常用的筛选条件组合，方便快速筛选外部导入的就业数据
 */
@Data
@TableName("filter_template")
public class FilterTemplate {
    /**
     * 主键ID
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 模板名称
     */
    @TableField("template_name")
    private String templateName;

    /**
     * 数据来源类型（record1:基础台账, record2:详细服务台账）
     */
    @TableField("data_source")
    private String dataSource;

    /**
     * 筛选条件JSON字符串
     * 存储完整的筛选条件配置
     */
    @TableField("filter_conditions")
    private String filterConditions;

    /**
     * 描述说明
     */
    @TableField("description")
    private String description;

    /**
     * 创建人ID
     */
    @TableField("created_by")
    private Long createdBy;

    /**
     * 创建时间
     */
    @TableField(value = "created_at", fill = FieldFill.INSERT)
    private LocalDateTime createdAt;

    /**
     * 更新时间
     */
    @TableField(value = "updated_at", fill = FieldFill.INSERT_UPDATE)
    private LocalDateTime updatedAt;

    /**
     * 是否默认模板
     */
    @TableField("is_default")
    private Boolean isDefault;

    /**
     * 使用次数
     */
    @TableField("usage_count")
    private Integer usageCount;
}
