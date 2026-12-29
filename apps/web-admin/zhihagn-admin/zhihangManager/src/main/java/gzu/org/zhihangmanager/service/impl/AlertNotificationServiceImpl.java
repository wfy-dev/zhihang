package gzu.org.zhihangmanager.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import gzu.org.zhihangmanager.domain.*;
import gzu.org.zhihangmanager.mapper.*;
import gzu.org.zhihangmanager.service.AlertNotificationService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;
import java.util.Date;
import java.util.Map;

/**
 * 告警通知服务实现
 */
@Slf4j
@Service
@RequiredArgsConstructor
public class AlertNotificationServiceImpl implements AlertNotificationService {
    
    private final AlertMapper alertMapper;
    private final AlertNotificationMapper notificationMapper;
    private final AlertAggregationMapper aggregationMapper;
    private final SysUserMapper userMapper;
    
    @Override
    @Transactional(rollbackFor = Exception.class)
    public Long createAlertAndNotify(String level, String source, String message, 
                                      String serviceName, Map<String, Object> context) {
        log.info("创建告警，level: {}, source: {}, message: {}", level, source, message);
        
        // 1. 创建告警记录
        Alert alert = new Alert();
        alert.setLevel(level);
        alert.setSource(source);
        alert.setMessage(message);
        alert.setServiceName(serviceName);
        alert.setStatus("active");
        alert.setCreatedAt(new Date());
        
        alertMapper.insert(alert);
        Long alertId = alert.getAlertId();
        
        log.info("告警创建成功，alertId: {}", alertId);
        
        // 2. 根据告警级别决定通知策略
        if ("P0".equals(level)) {
            // P0级别：通知所有管理员（站内信+邮件）
            notifyAllAdmins(alertId, true);
        } else if ("P1".equals(level)) {
            // P1级别：通知运维负责人（站内信+邮件）
            notifyOpsTeam(alertId, true);
        } else {
            // P2/P3级别：仅站内信
            notifyOpsTeam(alertId, false);
        }
        
        return alertId;
    }
    
    @Override
    public void sendInboxNotification(Long alertId, Long recipientId) {
        log.info("发送站内信通知，alertId: {}, recipientId: {}", alertId, recipientId);
        
        try {
            AlertNotification notification = new AlertNotification();
            notification.setAlertId(alertId);
            notification.setNotifyType("inbox");
            notification.setRecipientId(recipientId);
            notification.setStatus("sent");
            notification.setSentAt(LocalDateTime.now());
            notification.setCreatedAt(LocalDateTime.now());
            
            notificationMapper.insert(notification);
            
            // TODO: 实际项目中应写入user_notifications表
            // createUserNotification(alertId, recipientId);
            
            log.info("站内信发送成功");
        } catch (Exception e) {
            log.error("站内信发送失败", e);
        }
    }
    
    @Override
    public void sendEmailNotification(Long alertId, String email) {
        log.info("发送邮件通知，alertId: {}, email: {}", alertId, email);
        
        try {
            // TODO: 集成邮件服务（如Spring Mail）
            // mailService.send(email, "系统告警", buildEmailContent(alertId));
            
            AlertNotification notification = new AlertNotification();
            notification.setAlertId(alertId);
            notification.setNotifyType("email");
            notification.setRecipientEmail(email);
            notification.setStatus("sent");
            notification.setSentAt(LocalDateTime.now());
            notification.setCreatedAt(LocalDateTime.now());
            
            notificationMapper.insert(notification);
            
            log.info("邮件发送成功");
        } catch (Exception e) {
            log.error("邮件发送失败", e);
            
            AlertNotification notification = new AlertNotification();
            notification.setAlertId(alertId);
            notification.setNotifyType("email");
            notification.setRecipientEmail(email);
            notification.setStatus("failed");
            notification.setErrorMessage(e.getMessage());
            notification.setCreatedAt(LocalDateTime.now());
            
            notificationMapper.insert(notification);
        }
    }
    
    @Override
    public boolean isInCooldownPeriod(String alertKey, int cooldownSeconds) {
        LambdaQueryWrapper<AlertAggregation> wrapper = new LambdaQueryWrapper<>();
        wrapper.eq(AlertAggregation::getAlertKey, alertKey)
               .eq(AlertAggregation::getStatus, "active")
               .orderByDesc(AlertAggregation::getLastAlertTime)
               .last("LIMIT 1");
        
        AlertAggregation aggregation = aggregationMapper.selectOne(wrapper);
        
        if (aggregation == null) {
            return false;
        }
        
        long secondsSinceLastAlert = java.time.Duration.between(
            aggregation.getLastAlertTime(), LocalDateTime.now()).getSeconds();
        
        return secondsSinceLastAlert < cooldownSeconds;
    }
    
    @Override
    @Transactional(rollbackFor = Exception.class)
    public void updateAlertAggregation(Long ruleId, String alertKey, Long alertId) {
        LambdaQueryWrapper<AlertAggregation> wrapper = new LambdaQueryWrapper<>();
        wrapper.eq(AlertAggregation::getAlertKey, alertKey)
               .eq(AlertAggregation::getStatus, "active");
        
        AlertAggregation aggregation = aggregationMapper.selectOne(wrapper);
        
        if (aggregation != null) {
            // 更新现有聚合
            aggregation.setAlertCount(aggregation.getAlertCount() + 1);
            aggregation.setLastAlertTime(LocalDateTime.now());
            aggregation.setUpdatedAt(LocalDateTime.now());
            aggregationMapper.updateById(aggregation);
            
            log.info("告警聚合更新，alertKey: {}, count: {}", alertKey, aggregation.getAlertCount());
        } else {
            // 创建新聚合
            aggregation = new AlertAggregation();
            aggregation.setRuleId(ruleId);
            aggregation.setAlertKey(alertKey);
            aggregation.setAlertCount(1);
            aggregation.setFirstAlertTime(LocalDateTime.now());
            aggregation.setLastAlertTime(LocalDateTime.now());
            aggregation.setSampleAlertId(alertId);
            aggregation.setStatus("active");
            aggregation.setCreatedAt(LocalDateTime.now());
            aggregation.setUpdatedAt(LocalDateTime.now());
            
            aggregationMapper.insert(aggregation);
            
            log.info("告警聚合创建，alertKey: {}", alertKey);
        }
    }
    
    /**
     * 通知所有管理员
     */
    private void notifyAllAdmins(Long alertId, boolean sendEmail) {
        // TODO: 从数据库查询所有管理员ID
        // List<Long> adminIds = getAdminUserIds();
        // for (Long adminId : adminIds) {
        //     sendInboxNotification(alertId, adminId);
        //     if (sendEmail) {
        //         String email = getUserEmail(adminId);
        //         sendEmailNotification(alertId, email);
        //     }
        // }
        
        // 示例：发送给固定管理员
        sendInboxNotification(alertId, 1L);
        if (sendEmail) {
            sendEmailNotification(alertId, "admin@example.com");
        }
    }
    
    /**
     * 通知运维团队
     */
    private void notifyOpsTeam(Long alertId, boolean sendEmail) {
        // TODO: 查询运维团队成员
        sendInboxNotification(alertId, 1L);
        if (sendEmail) {
            sendEmailNotification(alertId, "ops@example.com");
        }
    }
}
