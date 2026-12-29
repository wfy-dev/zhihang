package gzu.org.zhihangmanager.interceptor;

import gzu.org.zhihangmanager.annotation.RateLimit;
import gzu.org.zhihangmanager.domain.Alert;
import gzu.org.zhihangmanager.mapper.AlertMapper;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.data.redis.core.RedisTemplate;
import org.springframework.stereotype.Component;
import org.springframework.web.method.HandlerMethod;
import org.springframework.web.servlet.HandlerInterceptor;

import java.io.IOException;
import java.lang.reflect.Method;
import java.util.Date;
import java.util.concurrent.TimeUnit;

/**
 * Redis 滑动窗口限流拦截器
 * 
 * ============================================================
 *  算法原理：ZSET 滑动窗口
 *  ============================================================
 *  1. Redis Key 格式: rate_limit:{userId}:{methodName}
 *  2. 每次请求将当前时间戳（毫秒）作为 score 和 member 加入 ZSET
 *  3. 移除窗口外的旧记录：ZREMRANGEBYSCORE key 0 (now - windowMs)
 *  4. 统计窗口内剩余记录数：ZCARD key
 *  5. 若 count >= 阈值，触发限流 → HTTP 429 + 插入 P0 告警
 *  6. 设置 Key 过期时间为窗口的两倍，防止僵尸 Key
 * ============================================================
 */
@Slf4j
@Component
public class RateLimitInterceptor implements HandlerInterceptor {

    @Autowired
    private RedisTemplate<String, Object> redisTemplate;

    @Autowired
    private AlertMapper alertMapper;

    /** Redis Key 前缀 */
    private static final String RATE_LIMIT_KEY_PREFIX = "rate_limit:";

    @Override
    public boolean preHandle(HttpServletRequest request,
                             HttpServletResponse response,
                             Object handler) throws Exception {

        // 只处理 Controller 方法
        if (!(handler instanceof HandlerMethod handlerMethod)) {
            return true;
        }

        Method method = handlerMethod.getMethod();
        RateLimit rateLimit = method.getAnnotation(RateLimit.class);
        if (rateLimit == null) {
            return true; // 没有限流注解，直接放行
        }

        int limitCount = rateLimit.count();
        int limitTime = rateLimit.time();
        String description = rateLimit.description();

        // 构建唯一 Key：用户ID + 方法名
        String userId = getUserId(request);
        String methodKey = method.getDeclaringClass().getSimpleName() + "." + method.getName();
        String redisKey = RATE_LIMIT_KEY_PREFIX + userId + ":" + methodKey;

        long now = System.currentTimeMillis();
        long windowStart = now - limitTime * 1000L;

        try {
            // 1. 移除滑动窗口外的旧记录
            redisTemplate.opsForZSet().removeRangeByScore(redisKey, 0, windowStart);

            // 2. 统计当前窗口内的请求次数
            Long currentCount = redisTemplate.opsForZSet().zCard(redisKey);

            if (currentCount != null && currentCount >= limitCount) {
                // ═══════════ 触发限流 ═══════════
                log.warn("RATE LIMIT TRIGGERED | userId={} | method={} | count={}/{}s | key={}",
                        userId, methodKey, limitCount, limitTime, redisKey);

                // 异步插入 P0 告警（不阻塞响应）
                insertAlertAsync(userId, methodKey, description, limitCount, limitTime);

                // 返回 HTTP 429
                sendRateLimitResponse(response, limitCount, limitTime);
                return false;
            }

            // 3. 将本次请求时间戳加入 ZSET
            redisTemplate.opsForZSet().add(redisKey, String.valueOf(now), now);

            // 4. 设置 Key 过期时间（窗口的 2 倍，避免僵尸 Key 堆积）
            redisTemplate.expire(redisKey, limitTime * 2L, TimeUnit.SECONDS);

        } catch (Exception e) {
            // Redis 挂了不应该阻塞业务，降级放行
            log.error("Rate limiter Redis error, fallback pass | key={} | error={}",
                    redisKey, e.getMessage(), e);
            return true;
        }

        return true;
    }

    /**
     * 异步插入 P0 级别告警
     */
    private void insertAlertAsync(String userId, String methodKey,
                                   String description, int limitCount, int limitTime) {
        try {
            Alert alert = new Alert();
            alert.setLevel("P0");
            alert.setSource("RateLimiter");
            alert.setMessage(String.format(
                    "用户 %s 在接口 [%s] %s 的 %d秒内请求超过%d次，触发系统限流拦截",
                    userId, methodKey,
                    description.isEmpty() ? "" : "(" + description + ")",
                    limitTime, limitCount));
            alert.setStatus("active");
            alert.setCreatedAt(new Date());
            alertMapper.insert(alert);
            log.info("P0 alert inserted | userId={} | method={}", userId, methodKey);
        } catch (Exception e) {
            log.error("Failed to insert rate limit alert | userId={} | method={} | error={}",
                    userId, methodKey, e.getMessage(), e);
        }
    }

    /**
     * 返回 HTTP 429 Too Many Requests
     */
    private void sendRateLimitResponse(HttpServletResponse response,
                                        int limitCount, int limitTime) throws IOException {
        response.setStatus(429);
        response.setContentType("application/json;charset=UTF-8");
        response.getWriter().write(String.format(
                "{\"code\":429,\"msg\":\"操作过于频繁，%d秒内最多%d次请求，请稍后再试\",\"data\":null}",
                limitTime, limitCount));
    }

    /**
     * 从请求中提取用户 ID
     */
    private String getUserId(HttpServletRequest request) {
        // 优先从 JWT Token 中获取（通过 SecurityContext）
        try {
            Object principal = org.springframework.security.core.context.SecurityContextHolder
                    .getContext().getAuthentication().getPrincipal();
            if (principal instanceof gzu.org.zhihangmanager.domain.SysUser sysUser) {
                return String.valueOf(sysUser.getUserId());
            }
            if (principal instanceof String) {
                return (String) principal;
            }
        } catch (Exception ignored) {
            // SecurityContext 可能为空（未登录请求）
        }

        // 降级：使用 IP 地址
        String ip = request.getHeader("X-Forwarded-For");
        if (ip == null || ip.isEmpty() || "unknown".equalsIgnoreCase(ip)) {
            ip = request.getHeader("X-Real-IP");
        }
        if (ip == null || ip.isEmpty() || "unknown".equalsIgnoreCase(ip)) {
            ip = request.getRemoteAddr();
        }
        return "ip:" + ip;
    }
}
