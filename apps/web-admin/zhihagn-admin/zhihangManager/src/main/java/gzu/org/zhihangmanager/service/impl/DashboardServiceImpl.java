package gzu.org.zhihangmanager.service.impl;

import gzu.org.zhihangmanager.service.DashboardService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;

import java.time.LocalDate;
import java.time.format.DateTimeFormatter;
import java.util.*;

/**
 * 工作台统计服务实现类
 */
@Slf4j
@Service
@RequiredArgsConstructor
public class DashboardServiceImpl implements DashboardService {
    
    private final JdbcTemplate jdbcTemplate;
    
    @Override
    public Map<String, Object> getDashboardStats() {
        Map<String, Object> result = new HashMap<>();
        
        // 1. 核心指标卡片数据
        result.put("coreMetrics", getCoreMetrics());
        
        // 2. 用户增长趋势（最近30天）
        result.put("userGrowthTrend", getUserGrowthTrend());
        
        // 3. 岗位分类统计
        result.put("jobCategoryStats", getJobCategoryStats());
        
        // 4. 企业活跃度分布
        result.put("companyActivityDist", getCompanyActivityDist());
        
        // 5. 面试数据统计
        result.put("interviewStats", getInterviewStats());
        
        // 6. 投诉与仲裁统计
        result.put("complaintStats", getComplaintStats());
        
        // 7. AI Agent质量概览
        result.put("aiAgentOverview", getAiAgentOverview());
        
        return result;
    }
    
    /**
     * 获取核心指标数据
     */
    private Map<String, Object> getCoreMetrics() {
        Map<String, Object> metrics = new HashMap<>();
        
        try {
            // 今日活跃用户数
            Integer todayActiveUsers = queryIntValue(
                "SELECT COUNT(DISTINCT user_id) FROM user_behavior_logs WHERE action_time >= CURRENT_DATE", 0);
            metrics.put("todayActiveUsers", todayActiveUsers);
            
            // 总用户数
            Integer totalUsers = queryIntValue(
                "SELECT COUNT(*) FROM job_seeker_profiles", 0);
            metrics.put("totalUsers", totalUsers);
            
            // 在招岗位数
            Integer activeJobs = queryIntValue(
                "SELECT COUNT(*) FROM jobs WHERE status = 'published' AND (close_time IS NULL OR close_time > NOW())", 0);
            metrics.put("activeJobs", activeJobs);
            
            // 入驻企业数
            Integer totalCompanies = queryIntValue(
                "SELECT COUNT(*) FROM companies WHERE auth_status = 'approved'", 0);
            metrics.put("totalCompanies", totalCompanies);
            
            // 今日面试场次
            Integer todayInterviews = queryIntValue(
                "SELECT COUNT(*) FROM interview_sessions WHERE start_time::date = CURRENT_DATE", 0);
            metrics.put("todayInterviews", todayInterviews);
            
            // 待处理投诉数
            Integer pendingComplaints = queryIntValue(
                "SELECT COUNT(*) FROM complaints WHERE status = 'pending'", 0);
            metrics.put("pendingComplaints", pendingComplaints);
            
        } catch (Exception e) {
            log.error("获取核心指标失败", e);
            metrics.put("todayActiveUsers", 0);
            metrics.put("totalUsers", 0);
            metrics.put("activeJobs", 0);
            metrics.put("totalCompanies", 0);
            metrics.put("todayInterviews", 0);
            metrics.put("pendingComplaints", 0);
        }
        
        return metrics;
    }
    
    /**
     * 获取用户增长趋势（最近30天）
     */
    private List<Map<String, Object>> getUserGrowthTrend() {
        List<Map<String, Object>> trendList = new ArrayList<>();
        DateTimeFormatter dtf = DateTimeFormatter.ofPattern("yyyy-MM-dd");
        LocalDate today = LocalDate.now();
        
        try {
            for (int i = 29; i >= 0; i--) {
                LocalDate date = today.minusDays(i);
                String dateStr = date.format(dtf);
                
                Map<String, Object> dayData = new HashMap<>();
                dayData.put("date", dateStr);
                
                // 当日注册用户数
                Integer regCount = queryIntValue(
                    "SELECT COUNT(*) FROM job_seeker_profiles WHERE created_at::date = '" + date + "'::date", 0);
                dayData.put("registered", regCount);
                
                // 当日活跃用户数
                Integer activeCount = queryIntValue(
                    "SELECT COUNT(DISTINCT user_id) FROM user_behavior_logs WHERE action_time::date = '" + date + "'::date", 0);
                dayData.put("active", activeCount);
                
                trendList.add(dayData);
            }
        } catch (Exception e) {
            log.error("获取用户增长趋势失败", e);
        }
        
        return trendList;
    }
    
    /**
     * 获取岗位分类统计
     */
    private List<Map<String, Object>> getJobCategoryStats() {
        List<Map<String, Object>> stats = new ArrayList<>();
        
        try {
            List<Map<String, Object>> rows = jdbcTemplate.queryForList(
                "SELECT category as name, COUNT(*) as count " +
                "FROM jobs WHERE status = 'published' AND (close_time IS NULL OR close_time > NOW()) " +
                "GROUP BY category ORDER BY count DESC LIMIT 10"
            );
            
            for (Map<String, Object> row : rows) {
                Map<String, Object> item = new HashMap<>();
                item.put("category", row.get("name"));
                item.put("count", row.get("count"));
                stats.add(item);
            }
        } catch (Exception e) {
            log.error("获取岗位分类统计失败", e);
        }
        
        return stats;
    }
    
    /**
     * 获取企业活跃度分布
     */
    private List<Map<String, Object>> getCompanyActivityDist() {
        List<Map<String, Object>> dist = new ArrayList<>();
        
        try {
            // 按近30天发布的岗位数划分企业活跃度
            List<Map<String, Object>> rows = jdbcTemplate.queryForList(
                "SELECT " +
                "CASE " +
                "  WHEN job_count >= 10 THEN '非常活跃(>=10岗)' " +
                "  WHEN job_count >= 5 THEN '活跃(5-9岗)' " +
                "  WHEN job_count >= 1 THEN '一般活跃(1-4岗)' " +
                "  ELSE '不活跃' " +
                "END as level, " +
                "COUNT(*) as count " +
                "FROM (" +
                "  SELECT c.company_id, COUNT(j.job_id) as job_count " +
                "  FROM companies c " +
                "  LEFT JOIN jobs j ON c.company_id = j.company_id AND j.publish_time >= NOW() - INTERVAL '30 days' " +
                "  GROUP BY c.company_id" +
                ") sub " +
                "GROUP BY level ORDER BY count DESC"
            );
            
            for (Map<String, Object> row : rows) {
                Map<String, Object> item = new HashMap<>();
                item.put("level", row.get("level"));
                item.put("count", row.get("count"));
                dist.add(item);
            }
        } catch (Exception e) {
            log.error("获取企业活跃度分布失败", e);
        }
        
        return dist;
    }
    
    /**
     * 获取面试数据统计
     */
    private Map<String, Object> getInterviewStats() {
        Map<String, Object> stats = new HashMap<>();
        
        try {
            // 本周面试总数
            Integer weekInterviews = queryIntValue(
                "SELECT COUNT(*) FROM interview_sessions WHERE start_time >= (CURRENT_DATE - EXTRACT(DOW FROM CURRENT_DATE) * INTERVAL '1 day')::date", 0);
            stats.put("weekInterviews", weekInterviews);
            
            // 平均面试时长（分钟）
            Double avgDuration = queryDoubleValue(
                "SELECT AVG(EXTRACT(EPOCH FROM (end_time - start_time)) / 60) FROM interview_sessions WHERE end_time IS NOT NULL", 0.0);
            stats.put("avgDuration", Math.round(avgDuration * 100.0) / 100.0);
            
            // 面试通过率（有后续录用标记的）
            Double passRate = queryDoubleValue(
                "SELECT COALESCE(AVG(CASE WHEN total_score >= 60 THEN 100.0 ELSE 0 END), 0) FROM interview_sessions WHERE status = 'completed'", 0.0);
            stats.put("passRate", Math.round(passRate * 100.0) / 100.0);
            
            // 待安排面试数
            Integer pendingSchedule = queryIntValue(
                "SELECT COUNT(*) FROM interview_sessions WHERE status = 'scheduled' AND start_time > NOW()", 0);
            stats.put("pendingSchedule", pendingSchedule);
            
        } catch (Exception e) {
            log.error("获取面试数据统计失败", e);
            stats.put("weekInterviews", 0);
            stats.put("avgDuration", 0.0);
            stats.put("passRate", 0.0);
            stats.put("pendingSchedule", 0);
        }
        
        return stats;
    }
    
    /**
     * 获取投诉与仲裁统计
     */
    private Map<String, Object> getComplaintStats() {
        Map<String, Object> stats = new HashMap<>();
        
        try {
            // 本月投诉总数
            Integer monthComplaints = queryIntValue(
                "SELECT COUNT(*) FROM complaints WHERE created_at >= DATE_TRUNC('month', CURRENT_DATE)", 0);
            stats.put("monthComplaints", monthComplaints);
            
            // 待处理投诉数
            Integer pendingComplaints = queryIntValue(
                "SELECT COUNT(*) FROM complaints WHERE status = 'pending'", 0);
            stats.put("pendingComplaints", pendingComplaints);
            
            // 已解决投诉数
            Integer resolvedComplaints = queryIntValue(
                "SELECT COUNT(*) FROM complaints WHERE status = 'resolved'", 0);
            stats.put("resolvedComplaints", resolvedComplaints);
            
            // 平均处理时长（小时）
            Double avgResolveHours = queryDoubleValue(
                "SELECT COALESCE(AVG(EXTRACT(EPOCH FROM (resolved_at - created_at)) / 3600), 0) FROM complaints WHERE status = 'resolved' AND resolved_at IS NOT NULL", 0.0);
            stats.put("avgResolveHours", Math.round(avgResolveHours * 100.0) / 100.0);
            
        } catch (Exception e) {
            log.error("获取投诉与仲裁统计失败", e);
            stats.put("monthComplaints", 0);
            stats.put("pendingComplaints", 0);
            stats.put("resolvedComplaints", 0);
            stats.put("avgResolveHours", 0.0);
        }
        
        return stats;
    }
    
    /**
     * 获取AI Agent质量概览
     */
    private Map<String, Object> getAiAgentOverview() {
        Map<String, Object> overview = new HashMap<>();
        
        try {
            // AI标注任务总数
            Integer totalTasks = queryIntValue(
                "SELECT COUNT(*) FROM annotation_tasks", 0);
            overview.put("totalTasks", totalTasks);
            
            // 待审核标注数
            Integer pendingReview = queryIntValue(
                "SELECT COUNT(*) FROM annotation_tasks WHERE status = 'pending_review'", 0);
            overview.put("pendingReview", pendingReview);
            
            // AI模型平均准确率
            Double avgAccuracy = queryDoubleValue(
                "SELECT COALESCE(AVG(accuracy), 0) FROM model_evaluations", 0.0);
            overview.put("avgAccuracy", Math.round(avgAccuracy * 100.0) / 100.0);
            
        } catch (Exception e) {
            log.error("获取AI Agent质量概览失败", e);
            overview.put("totalTasks", 0);
            overview.put("pendingReview", 0);
            overview.put("avgAccuracy", 0.0);
        }
        
        return overview;
    }
    
    /**
     * 查询整数值
     */
    private Integer queryIntValue(String sql, Integer defaultValue) {
        try {
            Integer value = jdbcTemplate.queryForObject(sql, Integer.class);
            return value != null ? value : defaultValue;
        } catch (Exception e) {
            log.debug("查询整数值失败: {}", sql);
            return defaultValue;
        }
    }
    
    /**
     * 查询双精度浮点值
     */
    private Double queryDoubleValue(String sql, Double defaultValue) {
        try {
            Double value = jdbcTemplate.queryForObject(sql, Double.class);
            return value != null ? value : defaultValue;
        } catch (Exception e) {
            log.debug("查询双精度浮点值失败: {}", sql);
            return defaultValue;
        }
    }
}
