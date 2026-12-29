package gzu.org.zhihangmanager.controller.admin.vo;

import com.fasterxml.jackson.annotation.JsonFormat;
import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;
import java.util.Date;

@Schema(description = "求职者扩展画像详情")
@Data
public class JobSeekerDetailVO {
    // 基础账号字段
    @Schema(description = "用户ID")
    private Long userId;
    
    @Schema(description = "用户名")
    private String username;
    
    @Schema(description = "手机号")
    private String phone;
    
    @Schema(description = "邮箱")
    private String email;
    
    @Schema(description = "账号状态")
    private String status;
    
    @JsonFormat(pattern = "yyyy-MM-dd HH:mm:ss", timezone = "GMT+8")
    @Schema(description = "注册时间")
    private Date createdAt;

    // 画像主体字段
    @Schema(description = "真实姓名")
    private String realName;
    
    @Schema(description = "性别")
    private String gender;
    
    @Schema(description = "学校")
    private String school;
    
    @Schema(description = "学历")
    private String education;
    
    @Schema(description = "专业")
    private String major;
    
    @Schema(description = "毕业年份")
    private Integer graduationYear;
    
    @Schema(description = "期望城市/意向城市")
    private String desiredCity;

    // 核心：结构化快照数据
    @Schema(description = "简历解析结果 (JSON对象)")
    private Object resumeParsedJson;
    
    @Schema(description = "五维能力雷达分快照 (JSON对象)")
    private Object abilityRadarJson;
}
