package gzu.org.zhihangmanager.controller.admin.vo;

import com.fasterxml.jackson.annotation.JsonFormat;
import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

import java.time.LocalDateTime;
import java.util.Map;

/**
 * 模型版本展示VO
 */
@Data
@Schema(description = "模型版本展示对象")
public class ModelVersionVO {
    
    @Schema(description = "模型ID")
    private Integer modelId;
    
    @Schema(description = "模型名称")
    private String modelName;
    
    @Schema(description = "版本号")
    private String version;
    
    @Schema(description = "模型文件URL")
    private String fileUrl;
    
    @Schema(description = "状态（dev/test/gray/production/rollback）")
    private String status;
    
    @Schema(description = "灰度流量比例（0-100）")
    private Integer grayRatio;
    
    @Schema(description = "核心指标快照（反序列化后的Map）")
    private Map<String, Object> metrics;
    
    @JsonFormat(pattern = "yyyy-MM-dd HH:mm:ss", timezone = "GMT+8")
    @Schema(description = "创建时间")
    private LocalDateTime createdAt;
    
    @JsonFormat(pattern = "yyyy-MM-dd HH:mm:ss", timezone = "GMT+8")
    @Schema(description = "更新时间")
    private LocalDateTime updatedAt;
}
