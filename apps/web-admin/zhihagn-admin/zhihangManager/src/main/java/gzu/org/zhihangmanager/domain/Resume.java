package gzu.org.zhihangmanager.domain;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;
import java.util.Date;

@Data
@TableName("resumes")
public class Resume {
    @TableId(type = IdType.AUTO)
    private Long resumeId;
    private Long userId;
    private Integer version;
    private String fileUrl;
    private String fileName;
    private Boolean isDefault;
    // 注意：数据库中是 parsed_data (JSON类型)，MyBatis-Plus 会自动处理为 Object 或 String
    private Object parsedData; 
    private Date createdAt;
    private Date updatedAt;
}
