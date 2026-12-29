package gzu.org.zhihangmanager.service;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.controller.admin.dto.BackupTestQueryDTO;
import gzu.org.zhihangmanager.domain.BackupRestoreTest;
import gzu.org.zhihangmanager.domain.BackupTestSchedule;

import java.util.List;
import java.util.Map;

/**
 * 备份恢复测试服务接口
 */
public interface BackupRestoreTestService {
    
    /**
     * 分页查询测试记录列表
     */
    Page<BackupRestoreTest> getTestList(BackupTestQueryDTO queryDTO);
    
    /**
     * 获取测试详情
     */
    BackupRestoreTest getTestDetail(Long testId);
    
    /**
     * 手动触发一次恢复测试
     */
    Long triggerManualTest(Long backupId, Long operatorId);
    
    /**
     * 执行自动恢复测试（定时任务调用）
     */
    Long executeScheduledTest(Long scheduleId);
    
    /**
     * 取消测试
     */
    void cancelTest(Long testId);
    
    /**
     * 获取测试统计信息
     */
    Map<String, Object> getTestStatistics();
    
    /**
     * 获取调度配置列表
     */
    List<BackupTestSchedule> getScheduleList();
    
    /**
     * 更新调度配置
     */
    void updateSchedule(BackupTestSchedule schedule);
    
    /**
     * 启用/禁用调度配置
     */
    void toggleSchedule(Long scheduleId, Boolean isActive);
}
