package gzu.org.zhihangmanager.aspect;

import jakarta.validation.ConstraintViolation;
import jakarta.validation.Validator;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.aspectj.lang.ProceedingJoinPoint;
import org.aspectj.lang.annotation.Around;
import org.aspectj.lang.annotation.Aspect;
import org.springframework.stereotype.Component;

import java.util.Set;

/**
 * 数据校验切面
 * 对所有Controller方法进行参数校验
 */
@Slf4j
@Aspect
@Component
@RequiredArgsConstructor
public class DataValidationAspect {

    private final Validator validator;

    @Around("execution(* gzu.org.zhihangmanager.controller..*(..)) && @annotation(org.springframework.web.bind.annotation.RequestBody)")
    public Object validateRequestParams(ProceedingJoinPoint joinPoint) throws Throwable {
        Object[] args = joinPoint.getArgs();
        
        for (Object arg : args) {
            if (arg != null) {
                Set<ConstraintViolation<Object>> violations = validator.validate(arg);
                
                if (!violations.isEmpty()) {
                    ConstraintViolation<Object> violation = violations.iterator().next();
                    String message = violation.getPropertyPath() + ": " + violation.getMessage();
                    log.warn("参数校验失败: {}", message);
                    throw new IllegalArgumentException(message);
                }
            }
        }
        
        return joinPoint.proceed();
    }
}
