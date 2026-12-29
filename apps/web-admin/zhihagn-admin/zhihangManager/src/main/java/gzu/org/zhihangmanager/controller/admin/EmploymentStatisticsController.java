package gzu.org.zhihangmanager.controller.admin;

import gzu.org.zhihangmanager.common.Result;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * 外部数据统计控制器
 */
@Tag(name = "外部数据统计", description = "就业台账数据统计与分析")
@RestController
@RequestMapping("/api/admin/external-data/statistics")
@RequiredArgsConstructor
public class EmploymentStatisticsController {

    private final JdbcTemplate jdbcTemplate;

    @Operation(summary = "获取基础台账统计数据")
    @GetMapping("/record1/overview")
    @PreAuthorize("hasAuthority('sys:external:record1:list')")
    public Result<Map<String, Object>> getRecord1Overview() {
        Map<String, Object> result = new HashMap<>();
        
        try {
            // 总人数
            String totalSql = "SELECT COUNT(*) FROM employment_record_1";
            Integer total = jdbcTemplate.queryForObject(totalSql, Integer.class);
            result.put("total", total != null ? total : 0);
            
            // 劳动力状态统计
            String labourSql = """
                SELECT 
                    COALESCE(SUM(CASE WHEN labour_force_flag = '1' THEN 1 ELSE 0 END), 0) as "hasLabour",
                    COALESCE(SUM(CASE WHEN labour_force_flag = '2' THEN 1 ELSE 0 END), 0) as "noLabour"
                FROM employment_record_1
                """;
            Map<String, Object> labourStats = jdbcTemplate.queryForMap(labourSql);
            result.put("labourForce", labourStats);
            
            // 就业状态统计
            String employedSql = """
                SELECT 
                    COALESCE(SUM(CASE WHEN employed_flag = '1' THEN 1 ELSE 0 END), 0) as "employed",
                    COALESCE(SUM(CASE WHEN employed_flag = '2' THEN 1 ELSE 0 END), 0) as "unemployed"
                FROM employment_record_1
                """;
            Map<String, Object> employedStats = jdbcTemplate.queryForMap(employedSql);
            result.put("employment", employedStats);
            
            // 学历分布
            String eduSql = """
                SELECT education_degree, COUNT(*) as count 
                FROM employment_record_1 
                WHERE education_degree IS NOT NULL AND education_degree != ''
                GROUP BY education_degree 
                ORDER BY count DESC
                LIMIT 10
                """;
            List<Map<String, Object>> eduDistribution = jdbcTemplate.queryForList(eduSql);
            result.put("educationDistribution", eduDistribution);
            
            // 培训意愿统计
            String trainSql = """
                SELECT 
                    COALESCE(SUM(CASE WHEN willingness_to_train_flag = '1' THEN 1 ELSE 0 END), 0) as "willing",
                    COALESCE(SUM(CASE WHEN willingness_to_train_flag = '2' THEN 1 ELSE 0 END), 0) as "notWilling"
                FROM employment_record_1
                """;
            Map<String, Object> trainStats = jdbcTemplate.queryForMap(trainSql);
            result.put("trainingWillingness", trainStats);
            
            // 已匹配用户数
            String matchedSql = "SELECT COUNT(*) FROM employment_record_1 WHERE user_id IS NOT NULL";
            Integer matched = jdbcTemplate.queryForObject(matchedSql, Integer.class);
            result.put("matchedUsers", matched != null ? matched : 0);
            
            return Result.success(result);
        } catch (Exception e) {
            return Result.error(500, "获取统计数据失败: " + e.getMessage());
        }
    }

    @Operation(summary = "获取详细服务台账统计数据")
    @GetMapping("/record2/overview")
    @PreAuthorize("hasAuthority('sys:external:record2:list')")
    public Result<Map<String, Object>> getRecord2Overview() {
        Map<String, Object> result = new HashMap<>();
        
        try {
            // 总人数
            String totalSql = "SELECT COUNT(*) FROM employment_record_2";
            Integer total = jdbcTemplate.queryForObject(totalSql, Integer.class);
            result.put("total", total != null ? total : 0);
            
            // 高校毕业生统计
            String collegeSql = """
                SELECT 
                    COALESCE(SUM(CASE WHEN colleges_is = 1 THEN 1 ELSE 0 END), 0) as "isCollege",
                    COALESCE(SUM(CASE WHEN colleges_is = 0 THEN 1 ELSE 0 END), 0) as "notCollege"
                FROM employment_record_2
                """;
            Map<String, Object> collegeStats = jdbcTemplate.queryForMap(collegeSql);
            result.put("collegeGraduates", collegeStats);
            
            // 城镇困难人员统计
            String hardSql = """
                SELECT 
                    COALESCE(SUM(CASE WHEN urban_hard_obt_empt_is = 1 THEN 1 ELSE 0 END), 0) as "isHard",
                    COALESCE(SUM(CASE WHEN urban_hard_obt_empt_is = 0 THEN 1 ELSE 0 END), 0) as "notHard"
                FROM employment_record_2
                """;
            Map<String, Object> hardStats = jdbcTemplate.queryForMap(hardSql);
            result.put("urbanHardship", hardStats);
            
            // 登记失业统计
            String djsySql = """
                SELECT 
                    COALESCE(SUM(CASE WHEN djsy_is = 1 THEN 1 ELSE 0 END), 0) as "registered",
                    COALESCE(SUM(CASE WHEN djsy_is = 0 THEN 1 ELSE 0 END), 0) as "notRegistered"
                FROM employment_record_2
                """;
            Map<String, Object> djsyStats = jdbcTemplate.queryForMap(djsySql);
            result.put("unemploymentRegistration", djsyStats);
            
            // 参保状态统计
            String insureSql = """
                SELECT 
                    COALESCE(SUM(CASE WHEN insure_is = 1 THEN 1 ELSE 0 END), 0) as "insured",
                    COALESCE(SUM(CASE WHEN insure_is = 0 THEN 1 ELSE 0 END), 0) as "notInsured"
                FROM employment_record_2
                """;
            Map<String, Object> insureStats = jdbcTemplate.queryForMap(insureSql);
            result.put("insuranceStatus", insureStats);
            
            // 学历分布
            String eduSql = """
                SELECT edu_degree, COUNT(*) as count 
                FROM employment_record_2 
                WHERE edu_degree IS NOT NULL AND edu_degree != ''
                GROUP BY edu_degree 
                ORDER BY count DESC
                LIMIT 10
                """;
            List<Map<String, Object>> eduDistribution = jdbcTemplate.queryForList(eduSql);
            result.put("educationDistribution", eduDistribution);
            
            // 已匹配用户数
            String matchedSql = "SELECT COUNT(*) FROM employment_record_2 WHERE user_id IS NOT NULL";
            Integer matched = jdbcTemplate.queryForObject(matchedSql, Integer.class);
            result.put("matchedUsers", matched != null ? matched : 0);
            
            return Result.success(result);
        } catch (Exception e) {
            return Result.error(500, "获取统计数据失败: " + e.getMessage());
        }
    }

    @Operation(summary = "获取综合统计概览")
    @GetMapping("/overview")
    @PreAuthorize("hasAnyAuthority('sys:external:record1:list', 'sys:external:record2:list')")
    public Result<Map<String, Object>> getOverallStatistics() {
        Map<String, Object> result = new HashMap<>();
        
        try {
            // Record1统计
            String record1TotalSql = "SELECT COUNT(*) FROM employment_record_1";
            Integer record1Total = jdbcTemplate.queryForObject(record1TotalSql, Integer.class);
            
            String record1EmployedSql = "SELECT COUNT(*) FROM employment_record_1 WHERE employed_flag = '1'";
            Integer record1Employed = jdbcTemplate.queryForObject(record1EmployedSql, Integer.class);
            
            Map<String, Object> record1Stats = new HashMap<>();
            record1Stats.put("total", record1Total != null ? record1Total : 0);
            record1Stats.put("employed", record1Employed != null ? record1Employed : 0);
            result.put("record1", record1Stats);
            
            // Record2统计
            String record2TotalSql = "SELECT COUNT(*) FROM employment_record_2";
            Integer record2Total = jdbcTemplate.queryForObject(record2TotalSql, Integer.class);
            
            String record2InsuredSql = "SELECT COUNT(*) FROM employment_record_2 WHERE insure_is = 1";
            Integer record2Insured = jdbcTemplate.queryForObject(record2InsuredSql, Integer.class);
            
            Map<String, Object> record2Stats = new HashMap<>();
            record2Stats.put("total", record2Total != null ? record2Total : 0);
            record2Stats.put("insured", record2Insured != null ? record2Insured : 0);
            result.put("record2", record2Stats);
            
            return Result.success(result);
        } catch (Exception e) {
            return Result.error(500, "获取综合统计失败: " + e.getMessage());
        }
    }

    /**
     * 劳动力结构分析数据
     */
    @Operation(summary = "劳动力结构分析（就业状态饼图、未就业原因柱状图）")
    @GetMapping("/labor-structure")
    @PreAuthorize("hasAnyAuthority('sys:external:record1:list', 'sys:external:record2:list')")
    public Result<Map<String, Object>> getLaborStructureAnalysis() {
        Map<String, Object> result = new HashMap<>();
        
        try {
            // 就业状态分布（Record1）
            String employmentStatusSql = """
                SELECT 
                    COALESCE(SUM(CASE WHEN employed_flag = '1' THEN 1 ELSE 0 END), 0) as "employed",
                    COALESCE(SUM(CASE WHEN employed_flag = '2' THEN 1 ELSE 0 END), 0) as "unemployed"
                FROM employment_record_1
                WHERE labour_force_flag = '1'
                """;
            Map<String, Object> employmentStatus = jdbcTemplate.queryForMap(employmentStatusSql);
            result.put("employmentStatus", employmentStatus);
            
            // 未就业原因分布（Record1）
            String unemployedReasonSql = """
                SELECT 
                    COALESCE(unemployed_reason, '未知') as reason,
                    COUNT(*) as count
                FROM employment_record_1
                WHERE employed_flag = '2' AND unemployed_reason IS NOT NULL
                GROUP BY unemployed_reason
                ORDER BY count DESC
                LIMIT 10
                """;
            List<Map<String, Object>> unemployedReasons = jdbcTemplate.queryForList(unemployedReasonSql);
            result.put("unemployedReasons", unemployedReasons);
            
            // 退出劳动力市场原因（Record1）
            String quitReasonSql = """
                SELECT 
                    COALESCE(quit_labour_market_reason, '未知') as reason,
                    COUNT(*) as count
                FROM employment_record_1
                WHERE labour_force_flag = '2' AND quit_labour_market_reason IS NOT NULL
                GROUP BY quit_labour_market_reason
                ORDER BY count DESC
                LIMIT 10
                """;
            List<Map<String, Object>> quitReasons = jdbcTemplate.queryForList(quitReasonSql);
            result.put("quitReasons", quitReasons);
            
            return Result.success(result);
        } catch (Exception e) {
            return Result.error(500, "获取劳动力结构分析失败: " + e.getMessage());
        }
    }

    /**
     * 就业质量分析数据
     */
    @Operation(summary = "就业质量分析（就业方式玫瑰图、学历与就业率混合图）")
    @GetMapping("/employment-quality")
    @PreAuthorize("hasAnyAuthority('sys:external:record1:list', 'sys:external:record2:list')")
    public Result<Map<String, Object>> getEmploymentQualityAnalysis() {
        Map<String, Object> result = new HashMap<>();
        
        try {
            // 就业方式分布（Record1 - 玫瑰图）
            String employmentWaySql = """
                SELECT 
                    COALESCE(employment_way, '未知') as way,
                    COUNT(*) as count
                FROM employment_record_1
                WHERE employed_flag = '1' AND employment_way IS NOT NULL
                GROUP BY employment_way
                ORDER BY count DESC
                LIMIT 10
                """;
            List<Map<String, Object>> employmentWays = jdbcTemplate.queryForList(employmentWaySql);
            result.put("employmentWays", employmentWays);
            
            // 学历与就业率关系（Record1 - 混合图）
            String educationEmploymentSql = """
                SELECT 
                    education_degree,
                    COUNT(*) as total,
                    SUM(CASE WHEN employed_flag = '1' THEN 1 ELSE 0 END) as employed_count,
                    ROUND(SUM(CASE WHEN employed_flag = '1' THEN 1 ELSE 0 END)::numeric / COUNT(*) * 100, 2) as employment_rate
                FROM employment_record_1
                WHERE education_degree IS NOT NULL AND education_degree != ''
                GROUP BY education_degree
                ORDER BY total DESC
                LIMIT 10
                """;
            List<Map<String, Object>> educationEmployment = jdbcTemplate.queryForList(educationEmploymentSql);
            result.put("educationEmployment", educationEmployment);
            
            return Result.success(result);
        } catch (Exception e) {
            return Result.error(500, "获取就业质量分析失败: " + e.getMessage());
        }
    }

    /**
     * 重点群体监测数据
     */
    @Operation(summary = "重点群体监测（标签韦恩图、服务漏斗图）")
    @GetMapping("/key-groups")
    @PreAuthorize("hasAuthority('sys:external:record2:list')")
    public Result<Map<String, Object>> getKeyGroupsMonitoring() {
        Map<String, Object> result = new HashMap<>();
        
        try {
            // 高校毕业生人数
            String collegeSql = "SELECT COUNT(*) FROM employment_record_2 WHERE colleges_is = 1";
            Integer collegeCount = jdbcTemplate.queryForObject(collegeSql, Integer.class);
            
            // 城镇困难人员人数
            String hardSql = "SELECT COUNT(*) FROM employment_record_2 WHERE urban_hard_obt_empt_is = 1";
            Integer hardCount = jdbcTemplate.queryForObject(hardSql, Integer.class);
            
            // 登记失业人员人数
            String djsySql = "SELECT COUNT(*) FROM employment_record_2 WHERE djsy_is = 1";
            Integer djsyCount = jdbcTemplate.queryForObject(djsySql, Integer.class);
            
            // 参保人员人数
            String insureSql = "SELECT COUNT(*) FROM employment_record_2 WHERE insure_is = 1";
            Integer insureCount = jdbcTemplate.queryForObject(insureSql, Integer.class);
            
            // 既是高校毕业生又是困难人员
            String collegeAndHardSql = """
                SELECT COUNT(*) FROM employment_record_2 
                WHERE colleges_is = 1 AND urban_hard_obt_empt_is = 1
                """;
            Integer collegeAndHard = jdbcTemplate.queryForObject(collegeAndHardSql, Integer.class);
            
            // 既是高校毕业生又登记失业
            String collegeAndDjsySql = """
                SELECT COUNT(*) FROM employment_record_2 
                WHERE colleges_is = 1 AND djsy_is = 1
                """;
            Integer collegeAndDjsy = jdbcTemplate.queryForObject(collegeAndDjsySql, Integer.class);
            
            // 既是困难人员又登记失业
            String hardAndDjsySql = """
                SELECT COUNT(*) FROM employment_record_2 
                WHERE urban_hard_obt_empt_is = 1 AND djsy_is = 1
                """;
            Integer hardAndDjsy = jdbcTemplate.queryForObject(hardAndDjsySql, Integer.class);
            
            // 同时属于三类群体
            String allThreeSql = """
                SELECT COUNT(*) FROM employment_record_2 
                WHERE colleges_is = 1 AND urban_hard_obt_empt_is = 1 AND djsy_is = 1
                """;
            Integer allThree = jdbcTemplate.queryForObject(allThreeSql, Integer.class);
            
            Map<String, Object> vennData = new HashMap<>();
            vennData.put("college", collegeCount != null ? collegeCount : 0);
            vennData.put("hardship", hardCount != null ? hardCount : 0);
            vennData.put("unemployed", djsyCount != null ? djsyCount : 0);
            vennData.put("insured", insureCount != null ? insureCount : 0);
            vennData.put("collegeAndHardship", collegeAndHard != null ? collegeAndHard : 0);
            vennData.put("collegeAndUnemployed", collegeAndDjsy != null ? collegeAndDjsy : 0);
            vennData.put("hardshipAndUnemployed", hardAndDjsy != null ? hardAndDjsy : 0);
            vennData.put("allThree", allThree != null ? allThree : 0);
            result.put("vennData", vennData);
            
            // 服务漏斗图（已获得的就业服务统计）
            String serviceFunnelSql = """
                SELECT 
                    CASE 
                        WHEN obt_empt_service LIKE '%职业介绍%' THEN '职业介绍'
                        WHEN obt_empt_service LIKE '%技能培训%' THEN '技能培训'
                        WHEN obt_empt_service LIKE '%就业援助%' THEN '就业援助'
                        WHEN obt_empt_service LIKE '%创业指导%' THEN '创业指导'
                        ELSE '其他服务'
                    END as service_type,
                    COUNT(*) as count
                FROM employment_record_2
                WHERE obt_empt_service IS NOT NULL AND obt_empt_service != ''
                GROUP BY service_type
                ORDER BY count DESC
                """;
            List<Map<String, Object>> serviceFunnel = jdbcTemplate.queryForList(serviceFunnelSql);
            result.put("serviceFunnel", serviceFunnel);
            
            return Result.success(result);
        } catch (Exception e) {
            return Result.error(500, "获取重点群体监测数据失败: " + e.getMessage());
        }
    }

    /**
     * 求职意向匹配数据
     */
    @Operation(summary = "求职意向匹配（薪资分布折线图、行业偏好TOP10）")
    @GetMapping("/job-intention")
    @PreAuthorize("hasAuthority('sys:external:record2:list')")
    public Result<Map<String, Object>> getJobIntentionMatching() {
        Map<String, Object> result = new HashMap<>();
        
        try {
            // 期望薪资分布（Record2 - 折线图）
            String salaryDistributionSql = """
                SELECT 
                    CASE desire_salary
                        WHEN 1 THEN '2000以下'
                        WHEN 2 THEN '2000-4000'
                        WHEN 3 THEN '4000-6000'
                        WHEN 4 THEN '6000以上'
                        ELSE '未指定'
                    END as salary_range,
                    COUNT(*) as count
                FROM employment_record_2
                WHERE desire_salary IS NOT NULL
                GROUP BY desire_salary
                ORDER BY desire_salary
                """;
            List<Map<String, Object>> salaryDistribution = jdbcTemplate.queryForList(salaryDistributionSql);
            result.put("salaryDistribution", salaryDistribution);
            
            // 期望行业TOP10（Record2 - 柱状图）
            String industryPreferenceSql = """
                SELECT 
                    CASE desire_category
                        WHEN 100 THEN '建筑业'
                        WHEN 200 THEN '种植业'
                        WHEN 300 THEN '服务业'
                        WHEN 400 THEN '制造业'
                        WHEN 500 THEN '自主创业'
                        ELSE '其他行业'
                    END as industry,
                    COUNT(*) as count
                FROM employment_record_2
                WHERE desire_category IS NOT NULL
                GROUP BY desire_category
                ORDER BY count DESC
                LIMIT 10
                """;
            List<Map<String, Object>> industryPreference = jdbcTemplate.queryForList(industryPreferenceSql);
            result.put("industryPreference", industryPreference);
            
            // 期望岗位类型分布
            String jobTypeDistributionSql = """
                SELECT 
                    CASE desire_job_type
                        WHEN 1 THEN '全职'
                        WHEN 2 THEN '兼职'
                        WHEN 3 THEN '实习'
                        WHEN 4 THEN '见习'
                        WHEN 5 THEN '零工'
                        WHEN 6 THEN '均可'
                        ELSE '其他类型'
                    END as job_type,
                    COUNT(*) as count
                FROM employment_record_2
                WHERE desire_job_type IS NOT NULL
                GROUP BY desire_job_type
                ORDER BY count DESC
                """;
            List<Map<String, Object>> jobTypeDistribution = jdbcTemplate.queryForList(jobTypeDistributionSql);
            result.put("jobTypeDistribution", jobTypeDistribution);
            
            return Result.success(result);
        } catch (Exception e) {
            return Result.error(500, "获取求职意向匹配数据失败: " + e.getMessage());
        }
    }

    /**
     * TOP KPI核心指标数据
     */
    @Operation(summary = "核心KPI指标（总人口、劳动力、就业率、失业、困难人员）")
    @GetMapping("/kpi")
    @PreAuthorize("hasAnyAuthority('sys:external:record1:list', 'sys:external:record2:list')")
    public Result<Map<String, Object>> getCoreKPI() {
        Map<String, Object> result = new HashMap<>();
        
        try {
            // 总人口（Record1）
            String totalPopulationSql = "SELECT COUNT(*) FROM employment_record_1";
            Integer totalPopulation = jdbcTemplate.queryForObject(totalPopulationSql, Integer.class);
            result.put("totalPopulation", totalPopulation != null ? totalPopulation : 0);
            
            // 劳动力总数
            String laborForceSql = """
                SELECT COUNT(*) FROM employment_record_1 
                WHERE labour_force_flag = '1'
                """;
            Integer laborForce = jdbcTemplate.queryForObject(laborForceSql, Integer.class);
            result.put("laborForce", laborForce != null ? laborForce : 0);
            
            // 就业人数
            String employedSql = """
                SELECT COUNT(*) FROM employment_record_1 
                WHERE employed_flag = '1'
                """;
            Integer employed = jdbcTemplate.queryForObject(employedSql, Integer.class);
            result.put("employed", employed != null ? employed : 0);
            
            // 就业率
            double employmentRate = laborForce != null && laborForce > 0 
                ? (employed != null ? employed : 0) * 100.0 / laborForce 
                : 0;
            result.put("employmentRate", Math.round(employmentRate * 100.0) / 100.0);
            
            // 失业人数
            String unemployedSql = """
                SELECT COUNT(*) FROM employment_record_1 
                WHERE employed_flag = '2'
                """;
            Integer unemployed = jdbcTemplate.queryForObject(unemployedSql, Integer.class);
            result.put("unemployed", unemployed != null ? unemployed : 0);
            
            // 困难人员数（Record2）
            String hardshipSql = "SELECT COUNT(*) FROM employment_record_2 WHERE urban_hard_obt_empt_is = 1";
            Integer hardship = jdbcTemplate.queryForObject(hardshipSql, Integer.class);
            result.put("hardshipCases", hardship != null ? hardship : 0);
            
            return Result.success(result);
        } catch (Exception e) {
            return Result.error(500, "获取核心KPI数据失败: " + e.getMessage());
        }
    }
}
