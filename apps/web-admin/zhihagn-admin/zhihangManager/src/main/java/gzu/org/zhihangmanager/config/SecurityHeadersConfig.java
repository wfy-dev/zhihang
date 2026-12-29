package gzu.org.zhihangmanager.config;

import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

/**
 * 安全响应头配置
 * 添加常见的HTTP安全响应头，增强应用安全性
 */
@Configuration
public class SecurityHeadersConfig {

    /**
     * 自定义安全头过滤器
     * 为所有API响应添加安全相关的HTTP头
     */
    @Bean
    public org.springframework.web.filter.OncePerRequestFilter securityHeadersFilter() {
        return new org.springframework.web.filter.OncePerRequestFilter() {
            @Override
            protected void doFilterInternal(jakarta.servlet.http.HttpServletRequest request,
                                            jakarta.servlet.http.HttpServletResponse response,
                                            jakarta.servlet.FilterChain filterChain)
                    throws jakarta.servlet.ServletException, java.io.IOException {
                // X-Content-Type-Options: 防止MIME类型嗅探
                response.setHeader("X-Content-Type-Options", "nosniff");

                // X-Frame-Options: 防止点击劫持（允许同源嵌入）
                response.setHeader("X-Frame-Options", "SAMEORIGIN");

                // X-XSS-Protection: 启用浏览器XSS过滤器
                response.setHeader("X-XSS-Protection", "1; mode=block");

                // Referrer-Policy: 控制Referer信息的发送
                response.setHeader("Referrer-Policy", "strict-origin-when-cross-origin");

                // Permissions-Policy: 限制浏览器功能的使用
                response.setHeader("Permissions-Policy",
                        "camera=(), microphone=(), geolocation=(), payment=()");

                // Content-Security-Policy: 内容安全策略（宽松配置，允许同源资源）
                response.setHeader("Content-Security-Policy",
                        "default-src 'self'; " +
                        "script-src 'self' 'unsafe-inline' 'unsafe-eval' cdnjs.cloudflare.com cdn.jsdelivr.net unpkg.com esm.sh; " +
                        "style-src 'self' 'unsafe-inline' cdnjs.cloudflare.com cdn.jsdelivr.net; " +
                        "img-src 'self' data: https: http:; " +
                        "font-src 'self' cdnjs.cloudflare.com cdn.jsdelivr.net; " +
                        "connect-src 'self' ws: wss:; " +
                        "frame-ancestors 'self';");

                // Cache-Control: 防止敏感数据缓存
                if (request.getRequestURI().startsWith("/api/")) {
                    response.setHeader("Cache-Control", "no-store, no-cache, must-revalidate, proxy-revalidate");
                    response.setHeader("Pragma", "no-cache");
                    response.setDateHeader("Expires", 0);
                }

                filterChain.doFilter(request, response);
            }
        };
    }
}
