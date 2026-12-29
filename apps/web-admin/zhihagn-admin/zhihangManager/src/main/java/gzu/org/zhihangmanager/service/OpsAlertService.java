package gzu.org.zhihangmanager.service;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.controller.admin.dto.*;
import gzu.org.zhihangmanager.controller.admin.vo.AlertVO;
import gzu.org.zhihangmanager.controller.admin.vo.BackupVO;
import gzu.org.zhihangmanager.controller.admin.vo.OpsPersonnelVO;
import gzu.org.zhihangmanager.controller.admin.vo.ServiceMetricsVO;

import java.util.List;
import java.util.Map;

/**
 * 运维告警服务接口
 */
public interface OpsAlertService {
    
    /**
     * 分页查询告警列表
     */
    Page<AlertVO> getAlertList(AlertQueryDTO queryDTO);
    
    /**
     * 获取告警详情
     */
    AlertVO getAlertDetail(Long alertId);
    
    /**
     * 确认告警(开始处理)
     */
    void acknowledgeAlert(Long alertId, Long operatorId);
    
    /**
     * 指派告警给运维人员
     */
    void assignAlert(AlertAssignDTO assignDTO, Long operatorId);
    
    /**
     * 解决告警
     */
    void resolveAlert(AlertResolveDTO resolveDTO, Long operatorId);
    
    /**
     * 批量处理告警
     */
    void batchProcessAlerts(BatchProcessAlertsDTO batchDTO, Long operatorId);
    
    /**
     * 获取微服务指标列表
     */
    List<ServiceMetricsVO> getServiceMetrics(String serviceName, String timeRange);
    
    /**
     * 获取微服务指标趋势
     */
    Map<String, Object> getServiceMetricsTrend(String serviceName, String metricType, String timeRange);
    
    /**
     * 获取服务健康状态概览
     */
    List<ServiceMetricsVO> getServiceHealthOverview();
    
    /**
     * 分页查询备份列表
     */
    Page<BackupVO> getBackupList(BackupQueryDTO queryDTO);
    
    /**
     * 创建备份任务
     */
    void createBackup(CreateBackupDTO createDTO, Long operatorId);
    
    /**
     * 恢复备份
     */
    void restoreBackup(RestoreBackupDTO restoreDTO, Long operatorId);
    
    /**
     * 删除备份
     */
    void deleteBackup(Long backupId);
    
    /**
     * 获取备份统计信息
     */
    Map<String, Object> getBackupStatistics();
    
    /**
     * 获取运维人员列表
     */
    List<OpsPersonnelVO> getOpsPersonnel();
}
