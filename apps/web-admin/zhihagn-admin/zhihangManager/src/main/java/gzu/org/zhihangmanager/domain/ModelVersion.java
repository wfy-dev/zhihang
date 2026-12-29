package gzu.org.zhihangmanager.domain;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

import java.time.LocalDateTime;

/**
 * 模型版本实体
 */
@Data
@TableName("model_versions")
@Schema(description = "模型版本")
public class ModelVersion {
    
    @TableId(type = IdType.AUTO)
    @Schema(description = "模型ID")
    private Integer modelId;
    
    @Schema(description = "模型名称（岗位推荐/AI面试官/简历解析）")
    private String modelName;
    
    @Schema(description = "版本号")
    private String version;
    
    @Schema(description = "模型文件URL")
    private String fileUrl;
    
    @Schema(description = "状态（dev/test/gray/production/rollback）")
    private String status;
    
    @Schema(description = "灰度流量比例（0-100）")
    private Integer grayRatio;
    
    @Schema(description = "核心指标快照（JSONB格式）")
    private String metrics;
    
    @Schema(description = "创建时间")
    private LocalDateTime createdAt;
    
    @Schema(description = "更新时间")
    private LocalDateTime updatedAt;
}
