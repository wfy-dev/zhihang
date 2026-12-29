package gzu.org.zhihangmanager.controller.admin.vo;

import com.fasterxml.jackson.annotation.JsonFormat;
import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

import java.util.Date;

@Schema(description = "企业详情VO - 包含HR信息和审核历史")
@Data
public class CompanyDetailVO {
    
    // 企业基础信息
    @Schema(description = "企业ID")
    private Long companyId;
    
    @Schema(description = "企业名称")
    private String name;
    
    @Schema(description = "统一社会信用代码")
    private String creditCode;
    
    @Schema(description = "企业Logo URL")
    private String logoUrl;
    
    @Schema(description = "行业类型")
    private String industry;
    
    @Schema(description = "企业规模")
    private String size;
    
    @Schema(description = "所在城市")
    private String city;
    
    @Schema(description = "详细地址")
    private String address;
    
    @Schema(description = "企业简介")
    private String description;
    
    @Schema(description = "认证状态", allowableValues = {"pending", "approved", "rejected"})
    private String authStatus;
    
    @Schema(description = "企业信用分")
    private Integer creditScore;
    
    @JsonFormat(pattern = "yyyy-MM-dd HH:mm:ss", timezone = "GMT+8")
    @Schema(description = "创建时间（申请时间）")
    private Date createdAt;
    
    @JsonFormat(pattern = "yyyy-MM-dd HH:mm:ss", timezone = "GMT+8")
    @Schema(description = "更新时间")
    private Date updatedAt;
    
    // HR关联信息
    @Schema(description = "关联的HR账号列表")
    private java.util.List<HrInfoVO> hrList;
    
    // 审核历史记录
    @Schema(description = "历史审核记录（驳回原因）")
    private java.util.List<AuditRecordVO> auditRecords;
    
    /**
     * HR信息内部类
     */
    @Data
    @Schema(description = "HR账号信息")
    public static class HrInfoVO {
        
        @Schema(description = "HR档案ID")
        private Long hrId;
        
        @Schema(description = "用户ID")
        private Long userId;
        
        @Schema(description = "真实姓名")
        private String realName;
        
        @Schema(description = "手机号")
        private String phone;
        
        @Schema(description = "岗位名称")
        private String position;
        
        @Schema(description = "HR认证状态")
        private String authStatus;
        
        @Schema(description = "用户账号状态")
        private String userStatus;
    }
    
    /**
     * 审核记录内部类
     */
    @Data
    @Schema(description = "审核记录")
    public static class AuditRecordVO {
        
        @Schema(description = "审核记录ID")
        private Long auditId;
        
        @Schema(description = "审核动作", allowableValues = {"approved", "rejected"})
        private String action;
        
        @Schema(description = "驳回原因")
        private String reason;
        
        @Schema(description = "审核人ID")
        private Long auditorId;
        
        @JsonFormat(pattern = "yyyy-MM-dd HH:mm:ss", timezone = "GMT+8")
        @Schema(description = "审核时间")
        private Date createdAt;
    }
}
