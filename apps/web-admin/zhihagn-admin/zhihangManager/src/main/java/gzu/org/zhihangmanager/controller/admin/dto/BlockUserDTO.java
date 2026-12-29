package gzu.org.zhihangmanager.controller.admin.dto;

import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

import java.util.List;

/**
 * 一键断流请求 DTO
 */
@Data
@Schema(description = "一键断流封杀请求参数")
public class BlockUserDTO {

    @Schema(description = "涉事用户ID列表", required = true, example = "[101, 102, 103]")
    private List<Long> userIds;

    @Schema(description = "涉事IP地址列表（可选）", example = "[\"192.168.1.100\", \"10.0.0.55\"]")
    private List<String> ips;

    @Schema(description = "关联的预警ID列表（用于状态闭环）", example = "[1, 2, 3]")
    private List<Long> alertIds;

    @Schema(description = "封杀原因", required = true, example = "恶意刷屏发布传销岗位，触发P0限流告警")
    private String reason;
}