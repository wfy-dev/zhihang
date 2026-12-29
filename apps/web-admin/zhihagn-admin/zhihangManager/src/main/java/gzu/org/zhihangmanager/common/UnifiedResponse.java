package gzu.org.zhihangmanager.common;

import lombok.Data;

/**
 * 统一响应结果封装
 */
@Data
public class UnifiedResponse<T> {
    
    private int code;
    private String msg;
    private T data;
    private long timestamp;
    
    public UnifiedResponse() {
        this.timestamp = System.currentTimeMillis();
    }
    
    public UnifiedResponse(int code, String msg, T data) {
        this.code = code;
        this.msg = msg;
        this.data = data;
        this.timestamp = System.currentTimeMillis();
    }
    
    // 成功响应
    public static <T> UnifiedResponse<T> success(T data) {
        return new UnifiedResponse<>(200, "操作成功", data);
    }
    
    public static <T> UnifiedResponse<T> success(String msg, T data) {
        return new UnifiedResponse<>(200, msg, data);
    }
    
    public static <T> UnifiedResponse<T> success() {
        return new UnifiedResponse<>(200, "操作成功", null);
    }
    
    // 错误响应
    public static <T> UnifiedResponse<T> error(int code, String msg) {
        return new UnifiedResponse<>(code, msg, null);
    }
    
    public static <T> UnifiedResponse<T> error(String msg) {
        return new UnifiedResponse<>(500, msg, null);
    }
    
    // 权限相关
    public static <T> UnifiedResponse<T> unauthorized() {
        return new UnifiedResponse<>(401, "未授权或登录已过期，请重新登录", null);
    }
    
    public static <T> UnifiedResponse<T> forbidden() {
        return new UnifiedResponse<>(403, "没有访问权限", null);
    }
    
    public static <T> UnifiedResponse<T> notFound() {
        return new UnifiedResponse<>(404, "资源不存在", null);
    }
}
