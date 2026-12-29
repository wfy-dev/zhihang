package gzu.org.zhihangmanager.common.utils;

import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.data.redis.core.RedisTemplate;
import org.springframework.stereotype.Component;

import java.util.Collection;
import java.util.concurrent.TimeUnit;

/**
 * JWT Token 黑名单工具
 * 
 * 用于"一键断流"操作中强制用户下线：
 * 1. 将用户的所有活跃 Token 加入 Redis 黑名单
 * 2. JwtAuthenticationFilter 每次校验时检查 Token 是否在黑名单中
 * 3. 黑名单 Key 的 TTL 与 JWT 过期时间保持一致（24小时）
 * 
 * Redis Key 格式:
 *   token_blacklist:{token_hash} → "1"
 */
@Slf4j
@Component
public class TokenBlacklistUtils {

    @Autowired
    private RedisTemplate<String, Object> redisTemplate;

    /** 黑名单 Key 前缀 */
    private static final String TOKEN_BLACKLIST_KEY = "token_blacklist:";

    /** 黑名单过期时间：24小时（与 JWT 过期时间一致） */
    private static final long BLACKLIST_TTL_HOURS = 24;

    /**
     * 将指定 Token 加入黑名单
     */
    public void blacklistToken(String token) {
        String key = TOKEN_BLACKLIST_KEY + hashToken(token);
        redisTemplate.opsForValue().set(key, "1", BLACKLIST_TTL_HOURS, TimeUnit.HOURS);
        log.info("Token blacklisted | tokenHash={}", hashToken(token));
    }

    /**
     * 批量将 Token 加入黑名单
     */
    public void blacklistTokens(Collection<String> tokens) {
        for (String token : tokens) {
            blacklistToken(token);
        }
        log.info("Batch blacklisted {} tokens", tokens.size());
    }

    /**
     * 检查 Token 是否在黑名单中
     */
    public boolean isBlacklisted(String token) {
        String key = TOKEN_BLACKLIST_KEY + hashToken(token);
        Boolean exists = redisTemplate.hasKey(key);
        return Boolean.TRUE.equals(exists);
    }

    /**
     * 将指定用户的所有限流黑名单 Key 清除（误报解除时调用）
     * 
     * @param userId 用户ID
     */
    public void clearUserRateLimitKeys(Long userId) {
        String pattern = "rate_limit:" + userId + ":*";
        try {
            var keys = redisTemplate.keys(pattern);
            if (keys != null && !keys.isEmpty()) {
                redisTemplate.delete(keys);
                log.info("Cleared {} rate limit keys for userId={}", keys.size(), userId);
            }
        } catch (Exception e) {
            log.error("Failed to clear rate limit keys for userId={} | error={}",
                    userId, e.getMessage(), e);
        }
    }

    /**
     * 将指定用户加入自动软限制黑名单（限流触发后自动锁定）
     * 
     * @param userId 用户ID
     * @param ttlSeconds 软限制持续时间（秒）
     */
    public void addSoftBan(Long userId, long ttlSeconds) {
        String key = "soft_ban:" + userId;
        redisTemplate.opsForValue().set(key, "1", ttlSeconds, TimeUnit.SECONDS);
        log.info("User soft-banned | userId={} | ttl={}s", userId, ttlSeconds);
    }

    /**
     * 检查用户是否处于软限制状态
     */
    public boolean isSoftBanned(Long userId) {
        String key = "soft_ban:" + userId;
        Boolean exists = redisTemplate.hasKey(key);
        return Boolean.TRUE.equals(exists);
    }

    /**
     * 清除用户的软限制状态（误报解除时调用）
     */
    public void clearSoftBan(Long userId) {
        String key = "soft_ban:" + userId;
        redisTemplate.delete(key);
        log.info("Soft ban cleared for userId={}", userId);
    }

    /**
     * 对 Token 做简单哈希，避免直接存储原始 Token
     */
    private String hashToken(String token) {
        // 取 Token 后 16 位 + hashCode 取绝对值，避免 Key 过长
        if (token == null || token.isEmpty()) {
            return "empty";
        }
        int h = Math.abs(token.hashCode());
        String suffix = token.length() > 16 ? token.substring(token.length() - 16) : token;
        return suffix + "_" + h;
    }
}