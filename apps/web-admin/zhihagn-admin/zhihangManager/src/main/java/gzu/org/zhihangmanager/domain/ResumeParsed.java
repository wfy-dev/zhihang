package gzu.org.zhihangmanager.domain;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;
import java.util.Date;

@Data
@TableName("resume_parsed")
public class ResumeParsed {
    @TableId(type = IdType.AUTO)
    private Long parsedId;
    private Long resumeId;
    private String name;
    private String phone;
    private String email;
    private Object education;
    private Object workExperience;
    private Object skills;
    private Object projects;
    private Object certifications;
    private Date parseTime;
    private String city;
    private String targetRole;
    private String targetSalary;
    private String sourceFileName;
    private String rawText;
    private Date updatedAt;
}