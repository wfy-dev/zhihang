package gzu.org.zhihangmanager.controller.admin.dto;

import com.fasterxml.jackson.annotation.JsonFormat;
import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

import java.util.Date;

@Schema(description = "求职者高级筛选条件 - 支持多条件复合检索")
@Data
public class JobSeekerQueryDTO {
    @Schema(description = "页码（点击查询时重置为1）", example = "1")
    private Integer pageNum = 1;
    
    @Schema(description = "每页条数", example = "10")
    private Integer pageSize = 10;
    
    @Schema(description = "【功能1.1】用户名/真实姓名模糊搜索（单框复合匹配）", example = "张三")
    private String username;
    
    @Schema(description = "【功能1.2】毕业高校名称模糊筛选", example = "贵州大学")
    private String school;
    
    @Schema(description = "【功能1.3】最高学历高精筛选", allowableValues = {"Bachelor", "Master", "PhD"}, example = "Master")
    private String education;
    
    @Schema(description = "【功能1.4】账户状态分类检索", allowableValues = {"active", "frozen", "banned"}, example = "active")
    private String status;
    
    @JsonFormat(pattern = "yyyy-MM-dd HH:mm:ss", timezone = "GMT+8")
    @Schema(description = "【功能1.5】注册开始时间（配合 endTime 使用）", example = "2026-01-01 00:00:00")
    private Date startTime;
    
    @JsonFormat(pattern = "yyyy-MM-dd HH:mm:ss", timezone = "GMT+8")
    @Schema(description = "【功能1.5】注册结束时间（配合 startTime 使用）", example = "2026-12-31 23:59:59")
    private Date endTime;
    
    @Schema(description = "【功能1.6】活跃度等级筛选（预定义）", allowableValues = {"low", "medium", "high"}, example = "high")
    private String activityLevel;
    
    @Schema(description = "【功能1.6】活跃度统计天数（默认14天）", example = "14")
    private Integer activityDays = 14;
    
    @Schema(description = "【功能1.6】最低行为次数阈值（降维筛选，大于等于该值）", example = "50")
    private Integer minBehaviorCount;
}
