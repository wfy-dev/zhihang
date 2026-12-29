package gzu.org.zhihangmanager.service;

import java.util.Map;

/**
 * 告警通知服务
 */
public interface AlertNotificationService {
    
    /**
     * 创建告警并发送通知
     * @param level 告警级别 P0/P1/P2/P3
     * @param source 告警来源
     * @param message 告警消息
     * @param serviceName 服务名称
     * @param context 上下文参数（用于替换消息模板）
     * @return 告警ID
     */
    Long createAlertAndNotify(String level, String source, String message, 
                              String serviceName, Map<String, Object> context);
    
    /**
     * 发送站内信通知
     * @param alertId 告警ID
     * @param recipientId 接收人ID
     */
    void sendInboxNotification(Long alertId, Long recipientId);
    
    /**
     * 发送邮件通知
     * @param alertId 告警ID
     * @param email 接收邮箱
     */
    void sendEmailNotification(Long alertId, String email);
    
    /**
     * 检查是否在冷却期内
     * @param alertKey 告警键
     * @param cooldownSeconds 冷却时间（秒）
     * @return true-在冷却期内，false-可以告警
     */
    boolean isInCooldownPeriod(String alertKey, int cooldownSeconds);
    
    /**
     * 更新或创建告警聚合
     * @param ruleId 规则ID
     * @param alertKey 告警键
     * @param alertId 告警ID
     */
    void updateAlertAggregation(Long ruleId, String alertKey, Long alertId);
}
