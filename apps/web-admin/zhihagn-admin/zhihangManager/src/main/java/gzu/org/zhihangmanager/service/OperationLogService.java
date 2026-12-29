package gzu.org.zhihangmanager.service;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.controller.admin.dto.OperationLogQueryDTO;
import gzu.org.zhihangmanager.domain.OperationLog;

import java.util.List;
import java.util.Map;

/**
 * 操作日志服务接口
 */
public interface OperationLogService {

    /**
     * 分页查询操作日志列表
     */
    Page<OperationLog> getOperationLogList(OperationLogQueryDTO queryDTO);

    /**
     * 根据ID获取日志详情
     */
    OperationLog getOperationLogById(Long logId);

    /**
     * 异步保存操作日志
     */
    void saveLogAsync(OperationLog operationLog);

    /**
     * 获取所有操作类型列表
     */
    List<Map<String, String>> getOperationTypes();

    /**
     * 获取所有模块列表
     */
    List<Map<String, String>> getModules();

    /**
     * 导出操作日志
     */
    byte[] exportOperationLogs(OperationLogQueryDTO queryDTO);

    /**
     * 根据目标ID获取操作日志列表（用于查询指定用户的操作记录）
     * @param targetType 目标类型（如 user, company, job 等）
     * @param targetId 目标ID
     * @return 操作日志列表
     */
    List<OperationLog> getLogsByTarget(String targetType, Long targetId);
}
