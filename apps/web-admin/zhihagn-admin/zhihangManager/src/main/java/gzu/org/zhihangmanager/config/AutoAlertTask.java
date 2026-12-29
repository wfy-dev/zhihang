package gzu.org.zhihangmanager.config;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import gzu.org.zhihangmanager.domain.AlertRule;
import gzu.org.zhihangmanager.mapper.AlertMapper;
import gzu.org.zhihangmanager.mapper.AlertRuleMapper;
import gzu.org.zhihangmanager.service.AlertNotificationService;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.context.annotation.Configuration;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.scheduling.annotation.EnableScheduling;
import org.springframework.scheduling.annotation.Scheduled;

import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * 自动预警定时任务
 * 定期检查异常行为并触发告警
 */
@Slf4j
@Configuration
@EnableScheduling
public class AutoAlertTask {
    
    @Autowired
    private AlertRuleMapper alertRuleMapper;
    
    @Autowired
    private AlertNotificationService alertNotificationService;
    
    @Autowired
    private AlertMapper alertMapper;
    
    @Autowired(required = false)
    private JdbcTemplate jdbcTemplate;
    
    private final ObjectMapper objectMapper = new ObjectMapper();
    
    /**
     * 每5分钟执行一次预警规则检查
     */
    @Scheduled(cron = "0 */5 * * * ?")
    public void checkAlertRules() {
        log.info("========== 开始执行自动预警规则检查 ==========");
        
        try {
            // 1. 查询所有启用的规则
            LambdaQueryWrapper<AlertRule> wrapper = new LambdaQueryWrapper<>();
            wrapper.eq(AlertRule::getIsActive, true)
                   .orderByAsc(AlertRule::getRuleId);
            
            List<AlertRule> rules = alertRuleMapper.selectList(wrapper);
            log.info("找到 {} 条启用的预警规则", rules.size());
            
            // 2. 逐条检查规则
            int triggeredCount = 0;
            for (AlertRule rule : rules) {
                try {
                    boolean triggered = checkSingleRule(rule);
                    if (triggered) {
                        triggeredCount++;
                    }
                } catch (Exception e) {
                    log.error("检查规则失败，ruleId: {}, ruleName: {}", 
                             rule.getRuleId(), rule.getRuleName(), e);
                }
            }
            
            log.info("========== 自动预警规则检查完成，触发告警数: {} ==========", triggeredCount);
        } catch (Exception e) {
            log.error("自动预警规则检查失败", e);
        }
    }
    
    /**
     * 检查单条规则
     * @return 是否触发告警
     */
    private boolean checkSingleRule(AlertRule rule) {
        try {
            JsonNode condition = objectMapper.readTree(rule.getConditionExpression());
            String type = condition.get("type").asText();
            
            // 生成告警键（用于去重和聚合）
            String alertKey = rule.getRuleType() + ":" + rule.getTargetType() + ":" + type;
            
            // 检查是否在冷却期内
            if (alertNotificationService.isInCooldownPeriod(alertKey, rule.getCooldownSeconds())) {
                log.debug("规则在冷却期内，跳过检查，ruleId: {}, ruleName: {}", 
                         rule.getRuleId(), rule.getRuleName());
                return false;
            }
            
            // 根据规则类型执行检查
            boolean triggered = false;
            switch (type) {
                case "login_failure":
                    triggered = checkLoginFailure(rule, condition, alertKey);
                    break;
                case "job_post_frequency":
                    triggered = checkJobPostFrequency(rule, condition, alertKey);
                    break;
                case "response_time":
                    triggered = checkResponseTime(rule, condition, alertKey);
                    break;
                case "complaint_rate":
                    triggered = checkComplaintRate(rule, condition, alertKey);
                    break;
                case "db_connection_pool":
                    triggered = checkDbConnectionPool(rule, condition, alertKey);
                    break;
                default:
                    log.warn("未知的规则类型: {}", type);
            }
            
            return triggered;
        } catch (Exception e) {
            log.error("检查规则异常，ruleId: {}", rule.getRuleId(), e);
            return false;
        }
    }
    
    /**
     * 检查登录失败次数
     */
    private boolean checkLoginFailure(AlertRule rule, JsonNode condition, String alertKey) {
        int threshold = condition.get("threshold").asInt();
        int timeWindow = condition.get("time_window").asInt();
        
        try {
            // 查询最近N分钟内的登录失败次数
            String sql = "SELECT COUNT(*) FROM user_behavior_logs " +
                        "WHERE action_type = 'login_failed' " +
                        "AND action_time >= NOW() - INTERVAL '" + timeWindow + " minutes'";
            
            Integer failureCount = jdbcTemplate.queryForObject(sql, Integer.class);
            
            if (failureCount != null && failureCount >= threshold) {
                Map<String, Object> context = new HashMap<>();
                context.put("count", failureCount);
                context.put("time_window", timeWindow);
                
                String message = rule.getAlertMessageTemplate()
                    .replace("{count}", String.valueOf(failureCount))
                    .replace("{time_window}", String.valueOf(timeWindow));
                
                Long alertId = alertNotificationService.createAlertAndNotify(
                    rule.getAlertLevel(), "security_monitor", message, "user_login", context);
                alertNotificationService.updateAlertAggregation(rule.getRuleId(), alertKey, alertId);
                
                log.warn("检测到登录失败异常，次数: {}, 时间窗口: {}分钟", failureCount, timeWindow);
                return true;
            }
        } catch (Exception e) {
            log.error("检查登录失败失败", e);
        }
        
        return false;
    }
    
    /**
     * 检查岗位发布频率
     */
    private boolean checkJobPostFrequency(AlertRule rule, JsonNode condition, String alertKey) {
        int threshold = condition.get("threshold").asInt();
        int timeWindow = condition.get("time_window").asInt();
        
        try {
            // 查询每个企业最近N小时内发布的岗位数量，找出超过阈值的企业
            String sql = "SELECT c.company_id, c.name as company_name, COUNT(DISTINCT j.job_id) as job_count " +
                        "FROM companies c " +
                        "INNER JOIN jobs j ON c.company_id = j.company_id " +
                        "WHERE j.publish_time >= NOW() - INTERVAL '" + timeWindow + " hours' " +
                        "GROUP BY c.company_id, c.name " +
                        "HAVING COUNT(DISTINCT j.job_id) >= " + threshold;
            
            List<Map<String, Object>> violations = jdbcTemplate.queryForList(sql);
            
            if (!violations.isEmpty()) {
                for (Map<String, Object> violation : violations) {
                    Map<String, Object> context = new HashMap<>();
                    context.put("company_id", violation.get("company_id"));
                    context.put("company_name", violation.get("company_name"));
                    context.put("job_count", violation.get("job_count"));
                    context.put("time_window", timeWindow);
                    
                    String message = rule.getAlertMessageTemplate()
                        .replace("{company_name}", violation.get("company_name").toString())
                        .replace("{job_count}", violation.get("job_count").toString())
                        .replace("{time_window}", String.valueOf(timeWindow));
                    
                    Long alertId = alertNotificationService.createAlertAndNotify(
                        rule.getAlertLevel(), "behavior_monitor", message, "job_post", context);
                    alertNotificationService.updateAlertAggregation(rule.getRuleId(), alertKey + ":" + violation.get("company_id"), alertId);
                }
                
                log.warn("检测到岗位发布频率异常，违规企业数: {}", violations.size());
                return true;
            }
        } catch (Exception e) {
            log.error("检查岗位发布频率失败", e);
        }
        
        return false;
    }
    
    /**
     * 检查服务响应时间
     */
    private boolean checkResponseTime(AlertRule rule, JsonNode condition, String alertKey) {
        int threshold = condition.get("threshold").asInt();
        
        try {
            // 从service_metrics表查询最近5分钟的平均响应时间
            String sql = "SELECT AVG(avg_response_time) as avg_response_time " +
                        "FROM service_metrics " +
                        "WHERE collected_at >= NOW() - INTERVAL '5 minutes'";
            
            Double avgResponseTime = jdbcTemplate.queryForObject(sql, Double.class);
            
            if (avgResponseTime != null && avgResponseTime > threshold) {
                Map<String, Object> context = new HashMap<>();
                context.put("avg_response_time", avgResponseTime.intValue());
                context.put("threshold", threshold);
                
                String message = rule.getAlertMessageTemplate()
                    .replace("{avg_response_time}", String.valueOf(avgResponseTime.intValue()))
                    .replace("{threshold}", String.valueOf(threshold));
                
                Long alertId = alertNotificationService.createAlertAndNotify(
                    rule.getAlertLevel(), "service_monitor", message, "api_service", context);
                alertNotificationService.updateAlertAggregation(rule.getRuleId(), alertKey, alertId);
                
                log.warn("检测到服务响应时间异常，平均: {}ms, 阈值: {}ms", avgResponseTime.intValue(), threshold);
                return true;
            }
        } catch (Exception e) {
            log.error("检查服务响应时间失败", e);
        }
        
        return false;
    }
    
    /**
     * 检查投诉率
     */
    private boolean checkComplaintRate(AlertRule rule, JsonNode condition, String alertKey) {
        double threshold = condition.get("threshold").asDouble();
        int minJobs = condition.has("min_jobs") ? condition.get("min_jobs").asInt() : 5;
        
        try {
            // 计算每个企业的投诉率（投诉数/岗位数），找出超过阈值的企业
            // complaints表使用多态关联: target_type='job'时target_id对应job_id
            String sql = "SELECT c.company_id, c.name as company_name, " +
                        "COUNT(DISTINCT comp.complaint_id) as complaint_count, " +
                        "COUNT(DISTINCT j.job_id) as job_count, " +
                        "(COUNT(DISTINCT comp.complaint_id)::float / COUNT(DISTINCT j.job_id)::float * 100) as complaint_rate " +
                        "FROM companies c " +
                        "LEFT JOIN jobs j ON c.company_id = j.company_id " +
                        "LEFT JOIN complaints comp ON j.job_id = comp.target_id AND comp.target_type = 'job' " +
                        "GROUP BY c.company_id, c.name " +
                        "HAVING COUNT(DISTINCT j.job_id) >= " + minJobs + " " +
                        "AND (COUNT(DISTINCT comp.complaint_id)::float / COUNT(DISTINCT j.job_id)::float * 100) >= " + threshold;
            
            List<Map<String, Object>> violations = jdbcTemplate.queryForList(sql);
            
            if (!violations.isEmpty()) {
                for (Map<String, Object> violation : violations) {
                    Map<String, Object> context = new HashMap<>();
                    context.put("company_id", violation.get("company_id"));
                    context.put("company_name", violation.get("company_name"));
                    context.put("complaint_rate", String.format("%.2f", violation.get("complaint_rate")));
                    context.put("complaint_count", violation.get("complaint_count"));
                    
                    String message = rule.getAlertMessageTemplate()
                        .replace("{company_name}", violation.get("company_name").toString())
                        .replace("{complaint_rate}", String.format("%.2f%%", (Double)violation.get("complaint_rate")))
                        .replace("{complaint_count}", violation.get("complaint_count").toString());
                    
                    Long alertId = alertNotificationService.createAlertAndNotify(
                        rule.getAlertLevel(), "security_monitor", message, "complaint", context);
                    alertNotificationService.updateAlertAggregation(rule.getRuleId(), alertKey + ":" + violation.get("company_id"), alertId);
                }
                
                log.warn("检测到投诉率异常，违规企业数: {}", violations.size());
                return true;
            }
        } catch (Exception e) {
            log.error("检查投诉率失败", e);
        }
        
        return false;
    }
    
    /**
     * 检查数据库连接池
     */
    private boolean checkDbConnectionPool(AlertRule rule, JsonNode condition, String alertKey) {
        double threshold = condition.get("threshold").asDouble();
        
        try {
            // 查询当前数据库连接池使用率
            // PostgreSQL: 当前连接数 / 最大连接数 * 100
            String sql = "SELECT (COUNT(*)::float / (SELECT setting::int FROM pg_settings WHERE name = 'max_connections')::float * 100) as usage_rate " +
                        "FROM pg_stat_activity";
            
            Double usageRate = jdbcTemplate.queryForObject(sql, Double.class);
            
            if (usageRate != null && usageRate >= threshold) {
                Map<String, Object> context = new HashMap<>();
                context.put("usage_rate", String.format("%.2f", usageRate));
                context.put("threshold", String.format("%.2f", threshold));
                
                String message = rule.getAlertMessageTemplate()
                    .replace("{usage_rate}", String.format("%.2f%%", usageRate))
                    .replace("{threshold}", String.format("%.2f%%", threshold));
                
                Long alertId = alertNotificationService.createAlertAndNotify(
                    rule.getAlertLevel(), "service_monitor", message, "database", context);
                alertNotificationService.updateAlertAggregation(rule.getRuleId(), alertKey, alertId);
                
                log.warn("检测到数据库连接池使用率过高，当前: {}%, 阈值: {}%", usageRate, threshold);
                return true;
            }
        } catch (Exception e) {
            log.error("检查数据库连接池失败", e);
        }
        
        return false;
    }
}
