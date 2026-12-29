package gzu.org.zhihangmanager.domain;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDate;

/**
 * 就业人员详细服务台账（外部导入）
 * 对应数据库表：employment_record_2
 * 业务定位：微观就业跟踪与精细化服务台账，侧重教育背景、帮扶状态和求职意向
 */
@Data
@TableName("employment_record_2")
public class EmploymentRecord2 {
    /**
     * 主键ID（自增序列，因原始CSV缺少主键）
     */
    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /**
     * 关联系统用户ID（融合后填充）
     */
    @TableField("user_id")
    private Long userId;

    /**
     * 姓名
     */
    @TableField("name")
    private String name;

    /**
     * 证件类型（1:身份证；2:护照等）
     */
    @TableField("certificate_type")
    private Integer certificateType;

    /**
     * 身份证号
     */
    @TableField("id_card")
    private String idCard;

    /**
     * 性别（1:男；2:女）
     */
    @TableField("gender")
    private Integer gender;

    /**
     * 联系电话
     */
    @TableField("phone")
    private String phone;

    /**
     * 最高学历
     */
    @TableField("edu_degree")
    private String eduDegree;

    /**
     * 毕业院校
     */
    @TableField("edu_school")
    private String eduSchool;

    /**
     * 所学专业
     */
    @TableField("edu_subject")
    private String eduSubject;

    /**
     * 毕业时间
     */
    @TableField("graduation_date")
    private LocalDate graduationDate;

    /**
     * 是否属于劳动力（1:是；2:否）
     */
    @TableField("labour_is")
    private Integer labourIs;

    /**
     * 是否为高校毕业生（1:是；2:否）
     */
    @TableField("colleges_is")
    private Integer collegesIs;

    /**
     * 是否属于城市就业困难人员（1:是；2:否）
     * 通常代表需要公益性岗位或政策补贴扶持的重点群体
     */
    @TableField("urban_hard_obt_empt_is")
    private Integer urbanHardObtEmptIs;

    /**
     * 是否登记失业（1:是；2:否）
     */
    @TableField("djsy_is")
    private Integer djsyIs;

    /**
     * 是否处于参保状态（1:是；2:否）
     */
    @TableField("insure_is")
    private Integer insureIs;

    /**
     * 特长技能描述（纯文本输入）
     * 如："熟练使用Office、吃苦耐劳"等
     */
    @TableField("special_skill")
    private String specialSkill;

    /**
     * 被哪家安置机构接收过（整数编码）
     */
    @TableField("insitutions_accepted")
    private Integer insitutionsAccepted;

    /**
     * 安置机构名称
     */
    @TableField("insitutions")
    private String insitutions;

    /**
     * 安置日期
     */
    @TableField("insitutions_date")
    private LocalDate insitutionsDate;

    /**
     * 已获得的就业服务
     * 如：职业介绍、技能培训、就业援助等
     */
    @TableField("obt_empt_service")
    private String obtEmptService;

    /**
     * 就业状态（1:已就业；2:未就业等）
     */
    @TableField("obt_empt_status")
    private Integer obtEmptStatus;

    /**
     * 就业单位
     */
    @TableField("obt_empt_company")
    private String obtEmptCompany;

    /**
     * 就业方式（整数编码）
     */
    @TableField("obt_empt_way")
    private Integer obtEmptWay;

    /**
     * 期望的就业方式（整数编码）
     */
    @TableField("desire_empt_way")
    private Integer desireEmptWay;

    /**
     * 期望从事的行业大类（整数编码）
     */
    @TableField("desire_category")
    private Integer desireCategory;

    /**
     * 期望的岗位具体类型（整数编码）
     */
    @TableField("desire_job_type")
    private Integer desireJobType;

    /**
     * 期望的薪资范畴（整数编码）
     */
    @TableField("desire_salary")
    private Integer desireSalary;

    /**
     * 创建时间
     */
    @TableField("created_at")
    private java.time.LocalDateTime createdAt;
}
