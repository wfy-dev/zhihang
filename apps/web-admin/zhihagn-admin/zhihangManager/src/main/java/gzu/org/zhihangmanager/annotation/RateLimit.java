package gzu.org.zhihangmanager.annotation;

import java.lang.annotation.ElementType;
import java.lang.annotation.Retention;
import java.lang.annotation.RetentionPolicy;
import java.lang.annotation.Target;

/**
 * 自定义限流注解 —— 滑动窗口算法
 *
 * 使用示例：
 * &#064;RateLimit(count = 50, time = 60)
 * 表示在 60 秒内最多允许 50 次请求。
 *
 * 当触发限流阈值时：
 * 1. 返回 HTTP 429 Too Many Requests
 * 2. 自动向 alerts 表写入一条 level='P0' / source='RateLimiter' 的告警记录
 */
@Target(ElementType.METHOD)
@Retention(RetentionPolicy.RUNTIME)
public @interface RateLimit {

    /**
     * 令牌数量（窗口内允许的最大请求次数）
     */
    int count() default 50;

    /**
     * 时间窗口大小（秒）
     */
    int time() default 60;

    /**
     * 接口用途描述，用于生成告警消息
     */
    String description() default "";
}
