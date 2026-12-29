package gzu.org.zhihangmanager.controller.admin.dto;

import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

/**
 * 操作日志查询 DTO
 */
@Data
@Schema(description = "操作日志查询参数")
public class OperationLogQueryDTO {

    @Schema(description = "操作人姓名")
    private String operatorName;

    @Schema(description = "操作类型/动作")
    private String action;

    @Schema(description = "所属模块")
    private String module;

    @Schema(description = "目标类型")
    private String targetType;

    @Schema(description = "执行结果：success/failure")
    private String result;

    @Schema(description = "IP地址")
    private String ipAddress;

    @Schema(description = "开始日期")
    private String startDate;

    @Schema(description = "结束日期")
    private String endDate;

    @Schema(description = "页码", example = "1")
    private Integer pageNum = 1;

    @Schema(description = "每页大小", example = "20")
    private Integer pageSize = 20;
}
