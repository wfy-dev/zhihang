package gzu.org.zhihangmanager.controller.admin.vo;

import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

/**
 * 人机评分偏差统计VO
 */
@Data
@Schema(description = "人机评分偏差统计")
public class DeviationStatsVO {
    
    @Schema(description = "今日AI面试场次")
    private Integer todaySessionCount;
    
    @Schema(description = "人机评分平均偏差率（%）")
    private Double avgDeviationRate;
    
    @Schema(description = "最大偏差值")
    private Double maxDeviation;
    
    @Schema(description = "最小偏差值")
    private Double minDeviation;
    
    @Schema(description = "待标注任务数")
    private Integer pendingAnnotationCount;
    
    @Schema(description = "已完成标注数")
    private Integer completedAnnotationCount;
}
