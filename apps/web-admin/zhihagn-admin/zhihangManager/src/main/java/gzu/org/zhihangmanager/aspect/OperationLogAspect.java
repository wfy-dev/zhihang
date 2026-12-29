package gzu.org.zhihangmanager.aspect;

import com.fasterxml.jackson.databind.ObjectMapper;
import gzu.org.zhihangmanager.annotation.OperationLogAnnotation;
import gzu.org.zhihangmanager.domain.OperationLog;
import gzu.org.zhihangmanager.domain.SysUser;
import gzu.org.zhihangmanager.service.OperationLogService;
import jakarta.servlet.http.HttpServletRequest;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.aspectj.lang.JoinPoint;
import org.aspectj.lang.annotation.AfterReturning;
import org.aspectj.lang.annotation.AfterThrowing;
import org.aspectj.lang.annotation.Aspect;
import org.aspectj.lang.annotation.Pointcut;
import org.aspectj.lang.reflect.MethodSignature;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.stereotype.Component;
import org.springframework.web.context.request.RequestContextHolder;
import org.springframework.web.context.request.ServletRequestAttributes;

import java.lang.reflect.Method;
import java.time.LocalDateTime;

/**
 * 操作日志 AOP 切面
 * 全局拦截带有 @OperationLogAnnotation 注解的方法，自动记录操作日志
 */
@Slf4j
@Aspect
@Component
@RequiredArgsConstructor
public class OperationLogAspect {

    private final OperationLogService operationLogService;
    private final ObjectMapper objectMapper = new ObjectMapper();

    /**
     * 定义切点：所有带有 @OperationLogAnnotation 注解的方法
     */
    @Pointcut("@annotation(gzu.org.zhihangmanager.annotation.OperationLogAnnotation)")
    public void operationLogPointcut() {
    }

    /**
     * 后置通知：方法正常返回时记录日志
     */
    @AfterReturning(pointcut = "operationLogPointcut()", returning = "result")
    public void afterReturning(JoinPoint joinPoint, Object result) {
        saveLog(joinPoint, result, "success", null);
    }

    /**
     * 异常通知：方法抛出异常时记录日志
     */
    @AfterThrowing(pointcut = "operationLogPointcut()", throwing = "exception")
    public void afterThrowing(JoinPoint joinPoint, Throwable exception) {
        saveLog(joinPoint, null, "failure", exception.getMessage());
    }

    /**
     * 保存操作日志
     */
    private void saveLog(JoinPoint joinPoint, Object result, String status, String errorMsg) {
        try {
            // 获取注解信息
            MethodSignature signature = (MethodSignature) joinPoint.getSignature();
            Method method = signature.getMethod();
            OperationLogAnnotation annotation = method.getAnnotation(OperationLogAnnotation.class);

            if (annotation == null) {
                return;
            }

            // 创建日志对象
            OperationLog operationLog = new OperationLog();
            operationLog.setAction(annotation.action());
            operationLog.setModule(annotation.module());
            operationLog.setResult(status);
            operationLog.setErrorMsg(errorMsg);
            operationLog.setCreatedAt(LocalDateTime.now());

            // 获取当前用户信息
            Authentication authentication = SecurityContextHolder.getContext().getAuthentication();
            if (authentication != null && authentication.getPrincipal() instanceof SysUser) {
                SysUser user = (SysUser) authentication.getPrincipal();
                operationLog.setOperatorId(user.getUserId());
                operationLog.setOperatorType(user.getRoleType());
                operationLog.setOperatorName(user.getUsername());
            } else {
                operationLog.setOperatorId(0L);
                operationLog.setOperatorType("system");
                operationLog.setOperatorName("系统");
            }

            // 获取请求信息
            ServletRequestAttributes attributes = (ServletRequestAttributes) RequestContextHolder.getRequestAttributes();
            if (attributes != null) {
                HttpServletRequest request = attributes.getRequest();
                operationLog.setIpAddress(getIpAddress(request));
                operationLog.setUserAgent(request.getHeader("User-Agent"));

                // 记录请求参数
                try {
                    operationLog.setRequestParams(objectMapper.writeValueAsString(joinPoint.getArgs()));
                } catch (Exception e) {
                    log.warn("序列化请求参数失败", e);
                }
            }

            // 解析目标类型和目标ID（支持 SpEL 表达式）
            parseTargetInfo(operationLog, annotation, joinPoint);

            // 记录响应数据
            if (result != null) {
                try {
                    operationLog.setResponseData(objectMapper.writeValueAsString(result));
                } catch (Exception e) {
                    log.warn("序列化响应数据失败", e);
                }
            }

            // 构建操作详情
            buildDetails(operationLog, annotation, joinPoint.getArgs());

            // 异步保存日志
            operationLogService.saveLogAsync(operationLog);

            // 如果是敏感操作，打印告警日志
            if (annotation.sensitive()) {
                log.warn("【敏感操作】操作人: {}, 操作类型: {}, 模块: {}, 目标: {} #{}",
                        operationLog.getOperatorName(),
                        annotation.action(),
                        annotation.module(),
                        operationLog.getTargetType(),
                        operationLog.getTargetId());
            }

        } catch (Exception e) {
            log.error("记录操作日志失败", e);
        }
    }

    /**
     * 解析目标类型和目标ID
     */
    private void parseTargetInfo(OperationLog operationLog, OperationLogAnnotation annotation, JoinPoint joinPoint) {
        // TODO: 实现 SpEL 表达式解析
        // 目前使用简单的方式获取
        String targetType = annotation.targetType();
        String targetId = annotation.targetId();

        if (!targetType.isEmpty()) {
            operationLog.setTargetType(targetType);
        }
        if (!targetId.isEmpty()) {
            try {
                operationLog.setTargetId(Long.parseLong(targetId));
            } catch (NumberFormatException e) {
                log.warn("目标ID格式错误: {}", targetId);
            }
        }
    }

    /**
     * 构建操作详情
     */
    private void buildDetails(OperationLog operationLog, OperationLogAnnotation annotation, Object[] args) {
        try {
            // 将参数转换为 JSON 作为详情
            operationLog.setDetails(objectMapper.writeValueAsString(args));
        } catch (Exception e) {
            operationLog.setDetails("参数序列化失败");
        }
    }

    /**
     * 获取客户端 IP 地址
     */
    private String getIpAddress(HttpServletRequest request) {
        String ip = request.getHeader("X-Forwarded-For");
        if (ip == null || ip.isEmpty() || "unknown".equalsIgnoreCase(ip)) {
            ip = request.getHeader("X-Real-IP");
        }
        if (ip == null || ip.isEmpty() || "unknown".equalsIgnoreCase(ip)) {
            ip = request.getHeader("Proxy-Client-IP");
        }
        if (ip == null || ip.isEmpty() || "unknown".equalsIgnoreCase(ip)) {
            ip = request.getHeader("WL-Proxy-Client-IP");
        }
        if (ip == null || ip.isEmpty() || "unknown".equalsIgnoreCase(ip)) {
            ip = request.getRemoteAddr();
        }
        // 多个代理时，第一个为真实IP
        if (ip != null && ip.contains(",")) {
            ip = ip.split(",")[0].trim();
        }
        return ip;
    }
}
