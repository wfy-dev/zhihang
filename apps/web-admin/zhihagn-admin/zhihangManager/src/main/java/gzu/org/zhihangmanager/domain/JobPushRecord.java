package gzu.org.zhihangmanager.domain;

import com.baomidou.mybatisplus.annotation.*;
import lombok.Data;

import java.time.LocalDateTime;

/**
 * 岗位推送记录
 * 记录管理员向外部数据人员批量推送岗位的历史
 */
@Data
@TableName("job_push_record")
public class JobPushRecord {
    /**
     * 主键ID
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 接收人用户ID（关联sys_user表）
     */
    @TableField("user_id")
    private Long userId;

    /**
     * 外部数据源类型（record1:基础台账, record2:详细服务台账）
     */
    @TableField("data_source")
    private String dataSource;

    /**
     * 外部数据记录ID
     */
    @TableField("external_record_id")
    private Long externalRecordId;

    /**
     * 推送的岗位ID
     */
    @TableField("job_id")
    private Long jobId;

    /**
     * 岗位标题（冗余字段，方便查询）
     */
    @TableField("job_title")
    private String jobTitle;

    /**
     * 推送方式（manual:手动推送, auto:自动匹配推送）
     */
    @TableField("push_type")
    private String pushType;

    /**
     * 推送状态（pending:待查看, viewed:已查看, applied:已投递, ignored:已忽略）
     */
    @TableField("status")
    private String status;

    /**
     * 推送人ID（管理员ID）
     */
    @TableField("pushed_by")
    private Long pushedBy;

    /**
     * 推送时间
     */
    @TableField(value = "pushed_at", fill = FieldFill.INSERT)
    private LocalDateTime pushedAt;

    /**
     * 查看时间
     */
    @TableField("viewed_at")
    private LocalDateTime viewedAt;

    /**
     * 备注说明
     */
    @TableField("remark")
    private String remark;
}
