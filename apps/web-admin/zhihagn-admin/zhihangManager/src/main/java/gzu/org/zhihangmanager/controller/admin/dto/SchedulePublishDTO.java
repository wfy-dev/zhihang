package gzu.org.zhihangmanager.controller.admin.dto;

import io.swagger.v3.oas.annotations.media.Schema;
import jakarta.validation.constraints.Future;
import jakarta.validation.constraints.NotBlank;
import lombok.Data;

/**
 * 定时发布 DTO
 */
@Data
@Schema(description = "定时发布参数")
public class SchedulePublishDTO {

    @NotBlank(message = "发布时间不能为空")
    @Future(message = "发布时间必须是未来时间")
    @Schema(description = "发布时间", required = true, example = "2026-05-26 10:00:00")
    private String publishTime;
}
