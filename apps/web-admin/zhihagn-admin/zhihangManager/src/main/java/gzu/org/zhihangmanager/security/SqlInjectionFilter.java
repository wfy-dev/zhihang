package gzu.org.zhihangmanager.security;

import jakarta.servlet.*;
import jakarta.servlet.http.HttpServletRequest;
import lombok.extern.slf4j.Slf4j;
import org.springframework.core.annotation.Order;
import org.springframework.stereotype.Component;

import java.io.IOException;
import java.util.Arrays;
import java.util.List;
import java.util.regex.Pattern;

/**
 * SQL注入防护过滤器
 * 检测并拦截包含SQL注入特征的请求参数
 */
@Slf4j
@Component
@Order(2)
public class SqlInjectionFilter implements Filter {

    // SQL注入特征正则表达式
    private static final List<String> SQL_INJECTION_PATTERNS = Arrays.asList(
            // 常见的SQL关键字组合
            "(?i)(\\b(SELECT|INSERT|UPDATE|DELETE|DROP|CREATE|ALTER|EXEC|UNION|SCRIPT)\\b)",
            // SQL注释
            "(--)|(\\/\\*)|(\\*\\/)",
            // SQL特殊字符组合
            "('\\s*(OR|AND)\\s*')",
            // 1=1类型的注入
            "(?i)(\\b(OR|AND)\\s+\\d+=\\d+)",
            // 分号结尾的SQL语句
            "(;\\s*(SELECT|INSERT|UPDATE|DELETE|DROP))",
            // WAITFOR DELAY (时间盲注)
            "(?i)(WAITFOR\\s+DELAY)",
            // SLEEP函数
            "(?i)(SLEEP\\s*\\()",
            // BENCHMARK函数
            "(?i)(BENCHMARK\\s*\\()",
            // LOAD_FILE, INTO OUTFILE等文件操作
            "(?i)(LOAD_FILE|INTO\\s+OUTFILE|INTO\\s+DUMPFILE)"
    );

    private static final List<Pattern> COMPILED_PATTERNS;

    static {
        COMPILED_PATTERNS = SQL_INJECTION_PATTERNS.stream()
                .map(Pattern::compile)
                .toList();
    }

    @Override
    public void init(FilterConfig filterConfig) throws ServletException {
        log.info("SQL注入防护过滤器初始化完成");
    }

    @Override
    public void doFilter(ServletRequest request, ServletResponse response, FilterChain chain)
            throws IOException, ServletException {
        HttpServletRequest httpRequest = (HttpServletRequest) request;
        String method = httpRequest.getMethod();

        // 只检查GET和DELETE请求的参数，POST请求体由业务层校验
        if ("GET".equalsIgnoreCase(method) || "DELETE".equalsIgnoreCase(method)) {
            String queryString = httpRequest.getQueryString();
            if (queryString != null && !queryString.isEmpty()) {
                if (containsSqlInjection(queryString)) {
                    log.warn("检测到潜在的SQL注入攻击，IP: {}, URL: {}, 参数: {}",
                            getClientIp(httpRequest),
                            httpRequest.getRequestURI(),
                            queryString);
                    ((jakarta.servlet.http.HttpServletResponse) response).sendError(
                            jakarta.servlet.http.HttpServletResponse.SC_BAD_REQUEST,
                            "Invalid request parameters");
                    return;
                }
            }
        }

        chain.doFilter(request, response);
    }

    @Override
    public void destroy() {
        log.info("SQL注入防护过滤器销毁");
    }

    /**
     * 检查字符串是否包含SQL注入特征
     */
    private boolean containsSqlInjection(String input) {
        if (input == null || input.isEmpty()) {
            return false;
        }

        for (Pattern pattern : COMPILED_PATTERNS) {
            if (pattern.matcher(input).find()) {
                return true;
            }
        }
        return false;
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
}
