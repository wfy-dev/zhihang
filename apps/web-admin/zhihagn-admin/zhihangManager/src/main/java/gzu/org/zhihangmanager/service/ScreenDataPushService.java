package gzu.org.zhihangmanager.service;

import gzu.org.zhihangmanager.config.ScreenDataWebSocketHandler;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Service;

import java.time.LocalDate;
import java.time.format.DateTimeFormatter;
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;

/**
 * 数据大屏实时推送服务
 * 定时聚合数据并通过WebSocket推送到前端
 */
@Slf4j
@Service
@RequiredArgsConstructor
public class ScreenDataPushService {

    @Autowired
    private JdbcTemplate jdbcTemplate;

    // 数据缓存：key为数据类型，value为缓存数据和时间戳
    private final Map<String, CacheEntry> dataCache = new ConcurrentHashMap<>();

    // 缓存有效期（毫秒）- 可配置
    private static final long CACHE_TTL_METRICS = 30000; // 核心指标30秒
    private static final long CACHE_TTL_CHARTS = 60000;  // 图表数据60秒

    /**
     * 每10秒推送一次核心指标数据
     */
    @Scheduled(fixedRate = 10000)
    public void pushCoreMetrics() {
        if (ScreenDataWebSocketHandler.getActiveSessionCount() == 0) {
            log.debug("无活跃WebSocket连接，跳过推送");
            return;
        }

        try {
            Map<String, Object> metrics = getCoreMetricsWithCache();
            
            Map<String, Object> message = new HashMap<>();
            message.put("type", "core_metrics");
            message.put("data", metrics);
            message.put("timestamp", System.currentTimeMillis());
            
            ScreenDataWebSocketHandler.broadcastMessage(message);
            log.debug("已推送核心指标数据");
        } catch (Exception e) {
            log.error("推送核心指标失败", e);
        }
    }

    /**
     * 每30秒推送一次图表数据
     */
    @Scheduled(fixedRate = 30000)
    public void pushChartData() {
        if (ScreenDataWebSocketHandler.getActiveSessionCount() == 0) {
            return;
        }

        try {
            // 用户增长趋势
            List<Map<String, Object>> userGrowth = getUserGrowthTrendWithCache(30);
            
            // 学历分布
            List<Map<String, Object>> educationDist = getEducationDistWithCache();
            
            Map<String, Object> message = new HashMap<>();
            message.put("type", "chart_data");
            message.put("userGrowth", userGrowth);
            message.put("educationDist", educationDist);
            message.put("timestamp", System.currentTimeMillis());
            
            ScreenDataWebSocketHandler.broadcastMessage(message);
            log.debug("已推送图表数据");
        } catch (Exception e) {
            log.error("推送图表数据失败", e);
        }
    }

    /**
     * 获取带缓存的核心指标
     */
    private Map<String, Object> getCoreMetricsWithCache() {
        String cacheKey = "core_metrics";
        CacheEntry cache = dataCache.get(cacheKey);
        
        // 检查缓存是否有效
        if (cache != null && !cache.isExpired(CACHE_TTL_METRICS)) {
            log.debug("核心指标使用缓存数据");
            return (Map<String, Object>) cache.getData();
        }
        
        // 缓存失效，重新查询
        Map<String, Object> metrics = queryCoreMetrics();
        dataCache.put(cacheKey, new CacheEntry(metrics));
        return metrics;
    }

    /**
     * 查询核心指标（真实SQL）
     */
    private Map<String, Object> queryCoreMetrics() {
        Map<String, Object> metrics = new HashMap<>();
        
        try {
            // 今日活跃用户
            Integer activeUsers = querySingleValue(
                "SELECT COUNT(DISTINCT user_id) FROM user_behavior_logs WHERE action_time >= CURRENT_DATE", 
                0
            );
            
            // 今日面试场次
            Integer interviewSessions = querySingleValue(
                "SELECT COUNT(*) FROM interview_sessions WHERE start_time >= CURRENT_DATE", 
                0
            );
            
            // 今日岗位发布
            Integer jobPosts = querySingleValue(
                "SELECT COUNT(*) FROM jobs WHERE publish_time >= CURRENT_DATE", 
                0
            );
            
            // 今日简历投递
            Integer resumeSubmissions = querySingleValue(
                "SELECT COUNT(*) FROM user_behavior_logs WHERE action_type = 'apply' AND action_time >= CURRENT_DATE", 
                0
            );
            
            metrics.put("activeUsers", activeUsers);
            metrics.put("interviewSessions", interviewSessions);
            metrics.put("jobPosts", jobPosts);
            metrics.put("resumeSubmissions", resumeSubmissions);
            
        } catch (Exception e) {
            log.error("查询核心指标失败，使用默认值", e);
            metrics.put("activeUsers", 0);
            metrics.put("interviewSessions", 0);
            metrics.put("jobPosts", 0);
            metrics.put("resumeSubmissions", 0);
        }
        
        return metrics;
    }

    /**
     * 获取带缓存的用户增长趋势
     */
    private List<Map<String, Object>> getUserGrowthTrendWithCache(int days) {
        String cacheKey = "user_growth_" + days;
        CacheEntry cache = dataCache.get(cacheKey);
        
        if (cache != null && !cache.isExpired(CACHE_TTL_CHARTS)) {
            return (List<Map<String, Object>>) cache.getData();
        }
        
        List<Map<String, Object>> trend = queryUserGrowthTrend(days);
        dataCache.put(cacheKey, new CacheEntry(trend));
        return trend;
    }

    /**
     * 查询用户增长趋势
     */
    private List<Map<String, Object>> queryUserGrowthTrend(int days) {
        List<Map<String, Object>> result = new ArrayList<>();
        
        try {
            LocalDate today = LocalDate.now();
            DateTimeFormatter dtf = DateTimeFormatter.ofPattern("M/d");
            
            for (int i = days - 1; i >= 0; i--) {
                LocalDate date = today.minusDays(i);
                
                Integer registered = querySingleValue(
                    "SELECT COUNT(*) FROM job_seeker_profiles WHERE created_at::date = '" + date + "'::date",
                    0
                );
                
                Integer active = querySingleValue(
                    "SELECT COUNT(DISTINCT user_id) FROM user_behavior_logs WHERE action_time::date = '" + date + "'::date",
                    0
                );
                
                Map<String, Object> point = new HashMap<>();
                point.put("date", date.format(dtf));
                point.put("registered", registered);
                point.put("active", active);
                result.add(point);
            }
        } catch (Exception e) {
            log.error("查询用户增长趋势失败", e);
        }
        
        return result;
    }

    /**
     * 获取带缓存的学历分布
     */
    private List<Map<String, Object>> getEducationDistWithCache() {
        String cacheKey = "education_dist";
        CacheEntry cache = dataCache.get(cacheKey);
        
        if (cache != null && !cache.isExpired(CACHE_TTL_CHARTS)) {
            return (List<Map<String, Object>>) cache.getData();
        }
        
        List<Map<String, Object>> dist = queryEducationDist();
        dataCache.put(cacheKey, new CacheEntry(dist));
        return dist;
    }

    /**
     * 查询学历分布
     */
    private List<Map<String, Object>> queryEducationDist() {
        List<Map<String, Object>> result = new ArrayList<>();
        
        try {
            List<Map<String, Object>> rows = jdbcTemplate.queryForList(
                "SELECT COALESCE(education, '其他') as name, COUNT(*) as value FROM job_seeker_profiles GROUP BY education"
            );
            
            if (rows.isEmpty()) {
                result.add(createPieItem("本科", 0));
                result.add(createPieItem("硕士", 0));
                result.add(createPieItem("博士", 0));
                result.add(createPieItem("大专", 0));
                result.add(createPieItem("其他", 0));
            } else {
                for (Map<String, Object> row : rows) {
                    result.add(createPieItem(
                        row.get("name").toString(), 
                        ((Number) row.get("value")).intValue()
                    ));
                }
            }
        } catch (Exception e) {
            log.error("查询学历分布失败", e);
        }
        
        return result;
    }

    /**
     * 创建饼图数据项
     */
    private Map<String, Object> createPieItem(String name, int value) {
        Map<String, Object> item = new HashMap<>();
        item.put("name", name);
        item.put("value", value);
        return item;
    }

    /**
     * 通用单值查询方法
     */
    private Integer querySingleValue(String sql, Integer defaultValue) {
        try {
            return jdbcTemplate.queryForObject(sql, Integer.class);
        } catch (Exception e) {
            log.warn("SQL查询失败: {}, 使用默认值: {}", sql, defaultValue);
            return defaultValue;
        }
    }

    /**
     * 清理过期缓存（每小时执行一次）
     */
    @Scheduled(fixedRate = 3600000)
    public void cleanExpiredCache() {
        long now = System.currentTimeMillis();
        dataCache.entrySet().removeIf(entry -> {
            long age = now - entry.getValue().getTimestamp();
            return age > 3600000; // 超过1小时则清理
        });
        log.debug("缓存清理完成，当前缓存数: {}", dataCache.size());
    }

    /**
     * 缓存条目内部类
     */
    private static class CacheEntry {
        private final Object data;
        private final long timestamp;

        public CacheEntry(Object data) {
            this.data = data;
            this.timestamp = System.currentTimeMillis();
        }

        public Object getData() {
            return data;
        }

        public long getTimestamp() {
            return timestamp;
        }

        public boolean isExpired(long ttlMillis) {
            return (System.currentTimeMillis() - timestamp) > ttlMillis;
        }
    }
}
