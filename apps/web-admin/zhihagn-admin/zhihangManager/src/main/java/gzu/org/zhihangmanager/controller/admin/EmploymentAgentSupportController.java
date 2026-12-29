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

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

@Tag(name = "就业智能体支撑", description = "公共就业数据、政策规则与智能体能力概览")
@RestController
@RequestMapping("/api/admin/employment-agent")
@RequiredArgsConstructor
public class EmploymentAgentSupportController {

    private final JdbcTemplate jdbcTemplate;

    @Operation(summary = "获取就业智能体支撑概览")
    @GetMapping("/overview")
    @PreAuthorize("hasAnyAuthority('sys:external:record1:list', 'sys:external:record2:list')")
    public Result<Map<String, Object>> getOverview() {
        Map<String, Object> result = new HashMap<>();
        try {
            Map<String, Object> summary = new HashMap<>();
            summary.put("record1Total", queryInt("SELECT COUNT(*) FROM employment_record_1"));
            summary.put("record2Total", queryInt("SELECT COUNT(*) FROM employment_record_2"));
            summary.put("enabledPolicyRules", queryInt("SELECT COUNT(*) FROM employment_policy_rules WHERE enabled = TRUE"));
            summary.put("approvedClaims", queryInt("SELECT COUNT(*) FROM data_claim_record WHERE status = 'approved'"));

            Map<String, Object> keyGroups = new HashMap<>();
            keyGroups.put("collegeGraduates", queryInt("SELECT COUNT(*) FROM employment_record_2 WHERE colleges_is = 1"));
            keyGroups.put("registeredUnemployed", queryInt("SELECT COUNT(*) FROM employment_record_2 WHERE djsy_is = 1"));
            keyGroups.put("employmentDifficulty", queryInt("SELECT COUNT(*) FROM employment_record_2 WHERE urban_hard_obt_empt_is = 1"));
            keyGroups.put("trainingWilling", queryInt("SELECT COUNT(*) FROM employment_record_1 WHERE willingness_to_train_flag = '1'"));

            List<Map<String, Object>> policies = jdbcTemplate.queryForList("""
                SELECT policy_id AS "policyId",
                       title,
                       target_group AS "targetGroup",
                       benefits,
                       apply_channel AS "applyChannel",
                       source_name AS "sourceName",
                       enabled
                FROM employment_policy_rules
                WHERE enabled = TRUE
                ORDER BY policy_id
                LIMIT 10
                """);

            List<String> dataQualityNotes = new ArrayList<>();
            dataQualityNotes.add("Record1 缺失身份证 " + queryInt("SELECT COUNT(*) FROM employment_record_1 WHERE idcard_number IS NULL OR idcard_number = ''") + " 条。");
            dataQualityNotes.add("Record2 缺失技能 " + queryInt("SELECT COUNT(*) FROM employment_record_2 WHERE special_skill IS NULL OR special_skill = ''") + " 条。");
            dataQualityNotes.add("政策规则当前来自本地公共就业服务规则库，后续可继续接入公开政策文件和办理链接。");

            List<String> capabilities = List.of(
                "求职者自然语言意图识别",
                "岗位智能匹配与解释",
                "就业政策精准推送",
                "企业岗位对话式标准化发布",
                "公共人才库候选人主动推荐",
                "企业用工画像与招聘数据分析"
            );

            result.put("publicDataSummary", summary);
            result.put("keyGroups", keyGroups);
            result.put("policyRules", policies);
            result.put("dataQualityNotes", dataQualityNotes);
            result.put("intelligentServiceCapabilities", capabilities);
            return Result.success(result);
        } catch (Exception e) {
            return Result.error(500, "获取就业智能体支撑概览失败: " + e.getMessage());
        }
    }

    private Integer queryInt(String sql) {
        Integer value = jdbcTemplate.queryForObject(sql, Integer.class);
        return value != null ? value : 0;
    }
}
