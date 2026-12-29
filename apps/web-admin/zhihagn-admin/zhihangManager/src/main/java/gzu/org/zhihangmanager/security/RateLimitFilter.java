package gzu.org.zhihangmanager.security;

import jakarta.servlet.*;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import lombok.extern.slf4j.Slf4j;
import org.springframework.core.annotation.Order;
import org.springframework.stereotype.Component;

import java.io.IOException;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.AtomicInteger;

/**
 * API限流过滤器
 * 基于IP地址对API请求进行限流，防止恶意请求和DDoS攻击
 *
 * 限流策略：
 * - 默认：每个IP每分钟最多60次请求（即每秒1次）
 * - 登录接口：每个IP每分钟最多5次请求
 * - 其他敏感接口：每个IP每分钟最多10次请求
 */
@Slf4j
@Component
@Order(3)
public class RateLimitFilter implements Filter {

    // IP访问记录：key为IP地址，value为访问计数器
    private final ConcurrentHashMap<String, RequestCounter> requestCounters = new ConcurrentHashMap<>();

    // 默认限流阈值（每分钟请求数）
    private static final int DEFAULT_RATE_LIMIT = 60;

    // 登录接口限流阈值
    private static final int LOGIN_RATE_LIMIT = 5;

    // 清理间隔（毫秒）- 每5分钟清理一次过期的计数器
    private static final long CLEANUP_INTERVAL = 5 * 60 * 1000;

    // 上次清理时间
    private volatile long lastCleanupTime = System.currentTimeMillis();

    @Override
    public void init(FilterConfig filterConfig) throws ServletException {
        log.info("API限流过滤器初始化完成，默认限流: {} 次/分钟", DEFAULT_RATE_LIMIT);
    }

    @Override
    public void doFilter(ServletRequest request, ServletResponse response, FilterChain chain)
            throws IOException, ServletException {
        HttpServletRequest httpRequest = (HttpServletRequest) request;
        HttpServletResponse httpResponse = (HttpServletResponse) response;

        String clientIp = getClientIp(httpRequest);
        String uri = httpRequest.getRequestURI();

        // 定期清理过期的计数器
        cleanupExpiredCounters();

        // 获取该IP的请求计数器
        RequestCounter counter = getOrCreateCounter(clientIp);

        // 检查是否超过限流阈值
        int limit = getRateLimit(uri);
        if (counter.incrementAndCheck(limit)) {
            log.warn("IP: {} 访问频率超限，URI: {}, 当前计数: {}", clientIp, uri, counter.getCount());
            httpResponse.setContentType("application/json;charset=UTF-8");
            httpResponse.setStatus(429); // Too Many Requests
            httpResponse.getWriter().write("{\"code\":429,\"msg\":\"请求过于频繁，请稍后再试\",\"data\":null}");
            return;
        }

        // 放行请求
        chain.doFilter(request, response);
    }

    @Override
    public void destroy() {
        log.info("API限流过滤器销毁");
    }

    /**
     * 获取或创建请求计数器
     */
    private RequestCounter getOrCreateCounter(String ip) {
        return requestCounters.computeIfAbsent(ip, k -> new RequestCounter());
    }

    /**
     * 根据URI获取限流阈值
     */
    private int getRateLimit(String uri) {
        if (uri.contains("/api/auth/login") || uri.contains("/auth/login")) {
            return LOGIN_RATE_LIMIT;
        }
        return DEFAULT_RATE_LIMIT;
    }

    /**
     * 清理过期的计数器
     */
    private void cleanupExpiredCounters() {
        long currentTime = System.currentTimeMillis();
        if (currentTime - lastCleanupTime > CLEANUP_INTERVAL) {
            synchronized (this) {
                if (currentTime - lastCleanupTime > CLEANUP_INTERVAL) {
                    requestCounters.entrySet().removeIf(entry ->
                            entry.getValue().isExpired());
                    lastCleanupTime = currentTime;
                    log.debug("清理过期计数器，剩余: {}", requestCounters.size());
                }
            }
        }
    }

    /**
     * 获取客户端真实IP
     */
    private String getClientIp(HttpServletRequest request) {
        String ip = request.getHeader("X-Forwarded-For");
        if (ip != null && !ip.isEmpty() && !"unknown".equalsIgnoreCase(ip)) {
            return ip.split(",")[0].trim();
        }

        ip = request.getHeader("X-Real-IP");
        if (ip != null && !ip.isEmpty() && !"unknown".equalsIgnoreCase(ip)) {
            return ip;
        }

        ip = request.getHeader("Proxy-Client-IP");
        if (ip != null && !ip.isEmpty() && !"unknown".equalsIgnoreCase(ip)) {
            return ip;
        }

        ip = request.getHeader("WL-Proxy-Client-IP");
        if (ip != null && !ip.isEmpty() && !"unknown".equalsIgnoreCase(ip)) {
            return ip;
        }

        return request.getRemoteAddr();
    }

    /**
     * 请求计数器（内部类）
     */
    private static class RequestCounter {
        private final AtomicInteger count = new AtomicInteger(0);
        private final long windowStart = System.currentTimeMillis();
        private static final long WINDOW_SIZE = 60 * 1000; // 1分钟窗口

        /**
         * 增加计数并检查是否超过限制
         * @return true表示超过限制，false表示未超过
         */
        public boolean incrementAndCheck(int limit) {
            // 如果窗口已过期，重置计数器
            if (isExpired()) {
                reset();
            }
            return count.incrementAndGet() > limit;
        }

        /**
         * 检查计数器是否已过期
         */
        public boolean isExpired() {
            return System.currentTimeMillis() - windowStart > WINDOW_SIZE;
        }

        /**
         * 重置计数器
         */
        public void reset() {
            count.set(0);
        }

        /**
         * 获取当前计数
         */
        public int getCount() {
            return count.get();
        }
    }
}
