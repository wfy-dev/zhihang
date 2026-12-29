package gzu.org.zhihangmanager.domain;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;
import java.util.Date;

@Data
@TableName("job_seeker_profiles")
public class JobSeekerProfile {
    @TableId(type = IdType.AUTO)
    private Long profileId;
    private Long userId;
    private String realName;
    private String gender;
    private Date birthDate;
    private String currentStatus;
    private String desiredJobTitle;
    private String desiredCity;
    private String school;
    private String education;
    private Integer salaryExpectationMin;
    private Integer salaryExpectationMax;
    private Date createdAt;
    private Date updatedAt;
}
