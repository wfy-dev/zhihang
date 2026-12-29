package gzu.org.zhihangmanager.annotation;

import java.lang.annotation.*;

/**
 * 操作日志注解
 * 用于标记需要记录操作日志的方法
 */
@Target({ElementType.METHOD})
@Retention(RetentionPolicy.RUNTIME)
@Documented
public @interface OperationLogAnnotation {

    /**
     * 操作动作/类型
     */
    String action() default "";

    /**
     * 所属模块
     */
    String module() default "";

    /**
     * 是否为敏感操作
     */
    boolean sensitive() default false;

    /**
     * 目标类型表达式（支持 SpEL）
     */
    String targetType() default "";

    /**
     * 目标ID表达式（支持 SpEL）
     */
    String targetId() default "";
}
