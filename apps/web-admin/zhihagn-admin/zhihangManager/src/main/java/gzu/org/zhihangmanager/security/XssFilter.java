package gzu.org.zhihangmanager.security;

import jakarta.servlet.*;
import jakarta.servlet.http.HttpServletRequest;
import lombok.extern.slf4j.Slf4j;
import org.springframework.core.annotation.Order;
import org.springframework.stereotype.Component;

import java.io.IOException;

/**
 * XSS防护过滤器
 * 对所有请求参数进行HTML转义，防止跨站脚本攻击
 */
@Slf4j
@Component
@Order(1)
public class XssFilter implements Filter {

    @Override
    public void init(FilterConfig filterConfig) throws ServletException {
        log.info("XSS过滤器初始化完成");
    }

    @Override
    public void doFilter(ServletRequest request, ServletResponse response, FilterChain chain)
            throws IOException, ServletException {
        HttpServletRequest httpRequest = (HttpServletRequest) request;
        String contentType = httpRequest.getContentType();

        // 只对非文件上传的请求进行XSS过滤
        if (contentType == null || !contentType.contains("multipart/form-data")) {
            XssRequestWrapper wrappedRequest = new XssRequestWrapper(httpRequest);
            chain.doFilter(wrappedRequest, response);
        } else {
            // 文件上传请求直接放行（由其他机制处理）
            chain.doFilter(request, response);
        }
    }

    @Override
    public void destroy() {
        log.info("XSS过滤器销毁");
    }
}
