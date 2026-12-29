package gzu.org.zhihangmanager.domain;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import com.fasterxml.jackson.annotation.JsonFormat;
import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

import java.util.Date;

/**
 * 数据灾备记录实体
 * 管理冷热备份策略和恢复操作
 */
@Data
@TableName("data_backups")
@Schema(description = "数据灾备记录")
public class DataBackup {
    
    @TableId(type = IdType.AUTO)
    @Schema(description = "备份ID")
    private Long backupId;
    
    @Schema(description = "备份名称")
    private String backupName;
    
    @Schema(description = "备份类型 (full:全量/incremental:增量)")
    private String backupType;
    
    @Schema(description = "存储类型 (hot:热备/cold:冷备)")
    private String storageType;
    
    @Schema(description = "备份范围 (database:数据库/file:文件/config:配置)")
    private String backupScope;
    
    @Schema(description = "备份文件大小 (MB)")
    private Double fileSize;
    
    @Schema(description = "备份文件路径")
    private String filePath;
    
    @Schema(description = "压缩格式 (zip/tar.gz/raw)")
    private String compressionFormat;
    
    @Schema(description = "备份状态 (pending:待执行/running:执行中/success:成功/failed:失败)")
    private String status;
    
    @Schema(description = "开始时间")
    @JsonFormat(pattern = "yyyy-MM-dd HH:mm:ss", timezone = "GMT+8")
    private Date startTime;
    
    @Schema(description = "完成时间")
    @JsonFormat(pattern = "yyyy-MM-dd HH:mm:ss", timezone = "GMT+8")
    private Date endTime;
    
    @Schema(description = "保留天数")
    private Integer retentionDays;
    
    @Schema(description = "过期时间")
    @JsonFormat(pattern = "yyyy-MM-dd HH:mm:ss", timezone = "GMT+8")
    private Date expireAt;
    
    @Schema(description = "执行人ID")
    private Long operatorId;
    
    @Schema(description = "执行人姓名")
    private String operatorName;
    
    @Schema(description = "备注说明")
    private String remark;
    
    @Schema(description = "创建时间")
    @JsonFormat(pattern = "yyyy-MM-dd HH:mm:ss", timezone = "GMT+8")
    private Date createdAt;
}
