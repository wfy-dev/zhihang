package gzu.org.zhihangmanager.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.controller.admin.dto.OperationLogQueryDTO;
import gzu.org.zhihangmanager.domain.OperationLog;
import gzu.org.zhihangmanager.mapper.OperationLogMapper;
import gzu.org.zhihangmanager.service.OperationLogService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.scheduling.annotation.Async;
import org.springframework.stereotype.Service;

import java.util.*;

/**
 * 操作日志服务实现类
 */
@Slf4j
@Service
@RequiredArgsConstructor
public class OperationLogServiceImpl implements OperationLogService {

    private final OperationLogMapper operationLogMapper;

    @Override
    public Page<OperationLog> getOperationLogList(OperationLogQueryDTO queryDTO) {
        Page<OperationLog> page = new Page<>(queryDTO.getPageNum(), queryDTO.getPageSize());

        LambdaQueryWrapper<OperationLog> wrapper = new LambdaQueryWrapper<>();

        // 按操作人姓名筛选（需要关联查询，这里简化处理）
        if (queryDTO.getOperatorName() != null && !queryDTO.getOperatorName().isEmpty()) {
            // TODO: 关联 sys_user 表查询 operator_name
            wrapper.eq(OperationLog::getOperatorId, parseOperatorIdByName(queryDTO.getOperatorName()));
        }

        // 按操作类型筛选
        if (queryDTO.getAction() != null && !queryDTO.getAction().isEmpty()) {
            wrapper.eq(OperationLog::getAction, queryDTO.getAction());
        }

        // 按模块筛选
        if (queryDTO.getModule() != null && !queryDTO.getModule().isEmpty()) {
            wrapper.eq(OperationLog::getModule, queryDTO.getModule());
        }

        // 按目标类型筛选
        if (queryDTO.getTargetType() != null && !queryDTO.getTargetType().isEmpty()) {
            wrapper.eq(OperationLog::getTargetType, queryDTO.getTargetType());
        }

        // 按执行结果筛选
        if (queryDTO.getResult() != null && !queryDTO.getResult().isEmpty()) {
            wrapper.eq(OperationLog::getResult, queryDTO.getResult());
        }

        // 按IP地址筛选
        if (queryDTO.getIpAddress() != null && !queryDTO.getIpAddress().isEmpty()) {
            wrapper.eq(OperationLog::getIpAddress, queryDTO.getIpAddress());
        }

        // 按时间范围筛选
        if (queryDTO.getStartDate() != null && !queryDTO.getStartDate().isEmpty()) {
            wrapper.ge(OperationLog::getCreatedAt, queryDTO.getStartDate() + " 00:00:00");
        }
        if (queryDTO.getEndDate() != null && !queryDTO.getEndDate().isEmpty()) {
            wrapper.le(OperationLog::getCreatedAt, queryDTO.getEndDate() + " 23:59:59");
        }

        // 按创建时间倒序
        wrapper.orderByDesc(OperationLog::getCreatedAt);

        Page<OperationLog> result = operationLogMapper.selectPage(page, wrapper);

        // TODO: 关联查询操作人姓名
        result.getRecords().forEach(log -> {
            log.setOperatorName(getOperatorNameById(log.getOperatorId()));
        });

        return result;
    }

    @Override
    public OperationLog getOperationLogById(Long logId) {
        OperationLog log = operationLogMapper.selectById(logId);
        if (log == null) {
            throw new IllegalArgumentException("日志不存在，ID: " + logId);
        }

        // 关联查询操作人姓名
        log.setOperatorName(getOperatorNameById(log.getOperatorId()));

        return log;
    }

    @Override
    @Async
    public void saveLogAsync(OperationLog operationLog) {
        try {
            operationLogMapper.insert(operationLog);
            log.debug("操作日志保存成功，ID: {}", operationLog.getLogId());
        } catch (Exception e) {
            log.error("保存操作日志失败", e);
        }
    }

    @Override
    public List<Map<String, String>> getOperationTypes() {
        List<Map<String, String>> types = new ArrayList<>();
        types.add(createOption("adjust_company_credit", "调整企业信用分"));
        types.add(createOption("freeze_user", "冻结/解封账号"));
        types.add(createOption("force_offline_job", "强制下架岗位"));
        types.add(createOption("manual_adjust_score", "手动调分"));
        types.add(createOption("audit_approve", "审核通过"));
        types.add(createOption("audit_reject", "审核拒绝"));
        types.add(createOption("delete_data", "删除数据"));
        types.add(createOption("change_permission", "权限变更"));
        types.add(createOption("update_system_config", "系统配置修改"));
        return types;
    }

    @Override
    public List<Map<String, String>> getModules() {
        List<Map<String, String>> modules = new ArrayList<>();
        modules.add(createOption("company", "企业管理"));
        modules.add(createOption("seeker", "求职者管理"));
        modules.add(createOption("job", "岗位管理"));
        modules.add(createOption("experience", "面经管理"));
        modules.add(createOption("system", "系统设置"));
        modules.add(createOption("permission", "权限管理"));
        return modules;
    }

    @Override
    public byte[] exportOperationLogs(OperationLogQueryDTO queryDTO) {
        // TODO: 实现 Excel 导出功能
        // 1. 查询所有符合条件的日志
        // 2. 使用 Apache POI 或 EasyExcel 生成 Excel 文件
        // 3. 返回字节数组
        return new byte[0];
    }

    @Override
    public List<OperationLog> getLogsByTarget(String targetType, Long targetId) {
        LambdaQueryWrapper<OperationLog> wrapper = new LambdaQueryWrapper<>();
        
        // 按目标类型和目标ID过滤
        if (targetType != null && !targetType.isEmpty()) {
            wrapper.eq(OperationLog::getTargetType, targetType);
        }
        if (targetId != null) {
            wrapper.eq(OperationLog::getTargetId, targetId);
        }
        
        // 按创建时间倒序排列（最新的在前）
        wrapper.orderByDesc(OperationLog::getCreatedAt);
        
        return operationLogMapper.selectList(wrapper);
    }

    /**
     * 根据操作人ID获取姓名
     */
    private String getOperatorNameById(Long operatorId) {
        // TODO: 从 sys_user 表查询
        return "管理员" + operatorId;
    }

    /**
     * 根据操作人姓名获取ID
     */
    private Long parseOperatorIdByName(String operatorName) {
        // TODO: 从 sys_user 表查询
        return 1L;
    }

    /**
     * 创建选项
     */
    private Map<String, String> createOption(String value, String label) {
        Map<String, String> option = new HashMap<>();
        option.put("value", value);
        option.put("label", label);
        return option;
    }
}
