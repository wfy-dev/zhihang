package gzu.org.zhihangmanager.domain;

import com.baomidou.mybatisplus.annotation.*;
import com.fasterxml.jackson.annotation.JsonFormat;
import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

import java.io.Serializable;
import java.time.LocalDateTime;

/**
 * 操作日志实体
 */
@Data
@TableName("operation_logs")
@Schema(description = "操作日志")
public class OperationLog implements Serializable {

    private static final long serialVersionUID = 1L;

    @Schema(description = "日志ID")
    @TableId(value = "log_id", type = IdType.AUTO)
    private Long logId;

    @Schema(description = "操作人ID")
    @TableField("operator_id")
    private Long operatorId;

    @Schema(description = "操作人类型：admin-管理员, hr-企业HR, system-系统")
    @TableField("operator_type")
    private String operatorType;

    @Schema(description = "操作人姓名（关联查询）")
    @TableField(exist = false)
    private String operatorName;

    @Schema(description = "操作动作/类型")
    @TableField("action")
    private String action;

    @Schema(description = "目标类型：company/user/job/experience等")
    @TableField("target_type")
    private String targetType;

    @Schema(description = "目标ID")
    @TableField("target_id")
    private Long targetId;

    @Schema(description = "操作详情（JSON格式）")
    @TableField("details")
    private String details;

    @Schema(description = "IP地址")
    @TableField("ip_address")
    private String ipAddress;

    @Schema(description = "所属模块")
    @TableField("module")
    private String module;

    @Schema(description = "执行结果：success/failure")
    @TableField("result")
    private String result;

    @Schema(description = "错误信息")
    @TableField("error_msg")
    private String errorMsg;

    @Schema(description = "请求参数（JSON格式）")
    @TableField("request_params")
    private String requestParams;

    @Schema(description = "响应数据（JSON格式）")
    @TableField("response_data")
    private String responseData;

    @Schema(description = "User-Agent")
    @TableField("user_agent")
    private String userAgent;

    @Schema(description = "创建时间")
    @TableField(value = "created_at", fill = FieldFill.INSERT)
    @JsonFormat(pattern = "yyyy-MM-dd HH:mm:ss", timezone = "GMT+8")
    private LocalDateTime createdAt;
}
