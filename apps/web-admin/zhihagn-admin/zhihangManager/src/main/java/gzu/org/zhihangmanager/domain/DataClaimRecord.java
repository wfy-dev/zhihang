package gzu.org.zhihangmanager.domain;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

/**
 * 数据认领记录表
 * 对应数据库表：data_claim_record
 * 业务定位：求职者认领外部导入的就业数据，管理员审核通过后关联到系统用户
 */
@Data
@TableName("data_claim_record")
public class DataClaimRecord {
    /**
     * 主键ID
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 认领人用户ID
     */
    @TableField("user_id")
    private Long userId;

    /**
     * 数据源类型（record1:基础台账, record2:详细服务台账）
     */
    @TableField("data_source")
    private String dataSource;

    /**
     * 外部数据记录ID
     */
    @TableField("external_record_id")
    private Long externalRecordId;

    /**
     * 身份证号（用于匹配验证）
     */
    @TableField("id_card")
    private String idCard;

    /**
     * 姓名（用于匹配验证）
     */
    @TableField("name")
    private String name;

    /**
     * 认领状态（pending:待审核, approved:已通过, rejected:已拒绝, cancelled:已取消）
     */
    @TableField("status")
    private String status;

    /**
     * 审核人ID（管理员ID）
     */
    @TableField("reviewed_by")
    private Long reviewedBy;

    /**
     * 审核时间
     */
    @TableField("reviewed_at")
    private LocalDateTime reviewedAt;

    /**
     * 审核备注
     */
    @TableField("review_remark")
    private String reviewRemark;

    /**
     * 创建时间
     */
    @TableField("created_at")
    private LocalDateTime createdAt;

    /**
     * 更新时间
     */
    @TableField("updated_at")
    private LocalDateTime updatedAt;
}
