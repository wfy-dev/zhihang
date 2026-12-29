package gzu.org.zhihangmanager.domain;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;
import java.util.Date;

@Data
@TableName("jobs")
public class Job {
    @TableId(type = IdType.AUTO)
    private Long jobId;
    private Long companyId;
    private String title;
    private String category;
    private String description;
    private String requirements;
    private String salaryType;
    private Integer salaryMin;
    private Integer salaryMax;
    private String city;
    private String experienceRequired;
    private String educationRequired;
    private String status;
    private Date publishTime;
    private Date closeTime;
    private Long createdBy;
    private Date deletedAt;
    private Date createdAt;
    private Date updatedAt;
}