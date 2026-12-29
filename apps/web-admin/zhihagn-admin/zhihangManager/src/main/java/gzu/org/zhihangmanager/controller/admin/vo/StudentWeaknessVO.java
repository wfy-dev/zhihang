package gzu.org.zhihangmanager.controller.admin.vo;

import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

import java.util.List;

/**
 * 学生能力软肋 VO
 */
@Data
@Schema(description = "学生群体能力软肋分析")
public class StudentWeaknessVO {

    @Schema(description = "群体ID")
    private Long id;

    @Schema(description = "高校名称")
    private String universityName;

    @Schema(description = "院系/专业")
    private String department;

    @Schema(description = "学生人数")
    private Integer studentCount;

    @Schema(description = "能力软肋列表")
    private List<WeaknessItem> weaknesses;

    @Schema(description = "上报时间")
    private String reportTime;

    /**
     * 软肋项
     */
    @Data
    @Schema(description = "能力软肋项")
    public static class WeaknessItem {
        @Schema(description = "技能名称")
        private String skill;

        @Schema(description = "薄弱度百分比")
        private Double weaknessScore;
    }
}
