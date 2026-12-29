package gzu.org.zhihangmanager.domain;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

/**
 * 就业人员基础台账（外部导入）
 * 对应数据库表：employment_record_1
 * 业务定位：宏观劳动力状态调查数据，侧重劳动力属性和就业状态
 */
@Data
@TableName("employment_record_1")
public class EmploymentRecord1 {
    /**
     * 主键ID（映射CSV原始主键）
     */
    @TableId(value = "id", type = IdType.NONE)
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
     * 身份证号
     */
    @TableField("idcard_number")
    private String idcardNumber;

    /**
     * 联系电话
     */
    @TableField("phone")
    private String phone;

    /**
     * 是否属于劳动力（1:是；2:否）
     */
    @TableField("labour_force_flag")
    private Integer labourForceFlag;

    /**
     * 是否已就业（1:是；2:否）
     */
    @TableField("employed_flag")
    private Integer employedFlag;

    /**
     * 退出劳动力市场原因
     * 1:劳动年龄外, 2:在校学生, 6/7:重病重残, 12:退休等
     */
    @TableField("quit_labour_market_reason")
    private String quitLabourMarketReason;

    /**
     * 未就业原因
     * 1:正在找工作, 2:暂不找工作, 3:暂无就业意愿
     */
    @TableField("unemployed_reason")
    private String unemployedReason;

    /**
     * 就业单位名称
     */
    @TableField("employment_company_name")
    private String employmentCompanyName;

    /**
     * 就业地点
     */
    @TableField("employment_address")
    private String employmentAddress;

    /**
     * 就业方式
     */
    @TableField("employment_way")
    private String employmentWay;

    /**
     * 灵活就业途径
     */
    @TableField("flexible_employment_way")
    private String flexibleEmploymentWay;

    /**
     * 学历代码（政务标准两位数编码）
     * 如：21-本科毕业, 31-大专毕业, 71-初中毕业
     */
    @TableField("education_degree")
    private String educationDegree;

    /**
     * 是否有参加技能培训的意愿（1:是；2:否）
     */
    @TableField("willingness_to_train_flag")
    private Integer willingnessToTrainFlag;
}
