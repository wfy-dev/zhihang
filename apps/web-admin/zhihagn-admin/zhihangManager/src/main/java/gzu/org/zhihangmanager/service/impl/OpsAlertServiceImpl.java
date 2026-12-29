package gzu.org.zhihangmanager.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.controller.admin.dto.*;
import gzu.org.zhihangmanager.controller.admin.vo.AlertVO;
import gzu.org.zhihangmanager.controller.admin.vo.BackupVO;
import gzu.org.zhihangmanager.controller.admin.vo.OpsPersonnelVO;
import gzu.org.zhihangmanager.controller.admin.vo.ServiceMetricsVO;
import gzu.org.zhihangmanager.domain.Alert;
import gzu.org.zhihangmanager.domain.DataBackup;
import gzu.org.zhihangmanager.domain.ServiceMetrics;
import gzu.org.zhihangmanager.domain.SysUser;
import gzu.org.zhihangmanager.mapper.AlertMapper;
import gzu.org.zhihangmanager.mapper.DataBackupMapper;
import gzu.org.zhihangmanager.mapper.ServiceMetricsMapper;
import gzu.org.zhihangmanager.mapper.SysUserMapper;
import gzu.org.zhihangmanager.service.OpsAlertService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.BeanUtils;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

import java.time.LocalDateTime;
import java.util.*;
import java.util.stream.Collectors;

/**
 * 运维告警服务实现类
 */
@Slf4j
@Service
@RequiredArgsConstructor
public class OpsAlertServiceImpl implements OpsAlertService {
    
    private final AlertMapper alertMapper;
    private final ServiceMetricsMapper serviceMetricsMapper;
    private final DataBackupMapper dataBackupMapper;
    private final SysUserMapper sysUserMapper;
    
    @Override
    public Page<AlertVO> getAlertList(AlertQueryDTO queryDTO) {
        log.info("查询告警列表，参数：{}", queryDTO);
        
        Page<Alert> page = new Page<>(queryDTO.getPageNum(), queryDTO.getPageSize());
        log.info("分页参数 - pageNum: {}, pageSize: {}", queryDTO.getPageNum(), queryDTO.getPageSize());
        
        LambdaQueryWrapper<Alert> wrapper = new LambdaQueryWrapper<>();
        
        // 告警级别筛选
        if (StringUtils.hasText(queryDTO.getLevel())) {
            wrapper.eq(Alert::getLevel, queryDTO.getLevel());
        }
        
        // 告警状态筛选
        if (StringUtils.hasText(queryDTO.getStatus())) {
            wrapper.eq(Alert::getStatus, queryDTO.getStatus());
        }
        
        // 告警来源筛选
        if (StringUtils.hasText(queryDTO.getSource())) {
            wrapper.eq(Alert::getSource, queryDTO.getSource());
        }
        
        // 服务名称筛选
        if (StringUtils.hasText(queryDTO.getServiceName())) {
            wrapper.eq(Alert::getServiceName, queryDTO.getServiceName());
        }
        
        // 按创建时间倒序
        wrapper.orderByDesc(Alert::getCreatedAt);
        
        Page<Alert> alertPage = alertMapper.selectPage(page, wrapper);
        log.info("数据库返回分页结果 - current: {}, size: {}, total: {}, records count: {}", 
                alertPage.getCurrent(), alertPage.getSize(), alertPage.getTotal(), alertPage.getRecords().size());
        
        // 转换为VO
        List<AlertVO> voList = alertPage.getRecords().stream()
                .map(this::convertToAlertVO)
                .collect(Collectors.toList());
        
        Page<AlertVO> resultPage = new Page<>(alertPage.getCurrent(), alertPage.getSize(), alertPage.getTotal());
        resultPage.setRecords(voList);
        
        log.info("查询告警列表完成，共{}条记录", resultPage.getTotal());
        return resultPage;
    }
    
    @Override
    public AlertVO getAlertDetail(Long alertId) {
        Alert alert = alertMapper.selectById(alertId);
        if (alert == null) {
            throw new IllegalArgumentException("告警不存在，ID：" + alertId);
        }
        return convertToAlertVO(alert);
    }
    
    @Override
    @Transactional(rollbackFor = Exception.class)
    public void acknowledgeAlert(Long alertId, Long operatorId) {
        Alert alert = alertMapper.selectById(alertId);
        if (alert == null) {
            throw new IllegalArgumentException("告警不存在");
        }
        
        alert.setStatus("acknowledged");
        alert.setHandlerId(operatorId);
        alert.setAssignedAt(new Date());
        alertMapper.updateById(alert);
        
        log.info("告警已确认，告警ID：{}，处理人：{}", alertId, operatorId);
    }
    
    @Override
    @Transactional(rollbackFor = Exception.class)
    public void assignAlert(AlertAssignDTO assignDTO, Long operatorId) {
        Alert alert = alertMapper.selectById(assignDTO.getAlertId());
        if (alert == null) {
            throw new IllegalArgumentException("告警不存在");
        }
        
        // 获取处理人姓名
        SysUser handler = sysUserMapper.selectById(assignDTO.getHandlerId());
        
        alert.setHandlerId(assignDTO.getHandlerId());
        alert.setHandlerName(handler != null ? handler.getRealName() : null);
        alert.setAssignedAt(new Date());
        if ("active".equals(alert.getStatus())) {
            alert.setStatus("acknowledged");
        }
        alertMapper.updateById(alert);
        
        log.info("告警已指派，告警ID：{}，处理人：{}", assignDTO.getAlertId(), assignDTO.getHandlerId());
    }
    
    @Override
    @Transactional(rollbackFor = Exception.class)
    public void resolveAlert(AlertResolveDTO resolveDTO, Long operatorId) {
        Alert alert = alertMapper.selectById(resolveDTO.getAlertId());
        if (alert == null) {
            throw new IllegalArgumentException("告警不存在");
        }
        
        alert.setStatus("resolved");
        alert.setResolvedAt(new Date());
        alert.setResolveNote(resolveDTO.getRemark());
        if (alert.getHandlerId() == null) {
            alert.setHandlerId(operatorId);
        }
        alertMapper.updateById(alert);
        
        log.info("告警已解决，告警ID：{}，处理人：{}", resolveDTO.getAlertId(), operatorId);
    }
    
    @Override
    @Transactional(rollbackFor = Exception.class)
    public void batchProcessAlerts(BatchProcessAlertsDTO batchDTO, Long operatorId) {
        for (Long alertId : batchDTO.getAlertIds()) {
            try {
                Alert alert = alertMapper.selectById(alertId);
                if (alert == null) {
                    continue;
                }
                
                if ("acknowledge".equals(batchDTO.getAction())) {
                    alert.setStatus("acknowledged");
                    alert.setHandlerId(operatorId);
                    if (alert.getAssignedAt() == null) {
                        alert.setAssignedAt(new Date());
                    }
                } else if ("resolve".equals(batchDTO.getAction())) {
                    alert.setStatus("resolved");
                    alert.setResolvedAt(new Date());
                    alert.setResolveNote(batchDTO.getResolveNote());
                    if (alert.getHandlerId() == null) {
                        alert.setHandlerId(operatorId);
                    }
                }
                
                alertMapper.updateById(alert);
            } catch (Exception e) {
                log.error("批量处理告警失败，告警ID：{}", alertId, e);
            }
        }
        
        log.info("批量处理告警完成，处理数量：{}", batchDTO.getAlertIds().size());
    }
    
    @Override
    public List<ServiceMetricsVO> getServiceMetrics(String serviceName, String timeRange) {
        // 计算时间范围
        Date startTime = calculateStartTime(timeRange);
        
        LambdaQueryWrapper<ServiceMetrics> wrapper = new LambdaQueryWrapper<>();
        if (StringUtils.hasText(serviceName)) {
            wrapper.eq(ServiceMetrics::getServiceName, serviceName);
        }
        wrapper.ge(ServiceMetrics::getCollectedAt, startTime);
        wrapper.orderByDesc(ServiceMetrics::getCollectedAt);
        
        List<ServiceMetrics> metricsList = serviceMetricsMapper.selectList(wrapper);
        
        // 按服务名分组，取每个服务的最新指标
        Map<String, ServiceMetricsVO> latestMetrics = new LinkedHashMap<>();
        for (ServiceMetrics metrics : metricsList) {
            if (!latestMetrics.containsKey(metrics.getServiceName())) {
                latestMetrics.put(metrics.getServiceName(), convertToServiceMetricsVO(metrics));
            }
        }
        
        return new ArrayList<>(latestMetrics.values());
    }
    
    @Override
    public Map<String, Object> getServiceMetricsTrend(String serviceName, String metricType, String timeRange) {
        Date startTime = calculateStartTime(timeRange);
        
        LambdaQueryWrapper<ServiceMetrics> wrapper = new LambdaQueryWrapper<>();
        wrapper.eq(ServiceMetrics::getServiceName, serviceName);
        wrapper.ge(ServiceMetrics::getCollectedAt, startTime);
        wrapper.orderByAsc(ServiceMetrics::getCollectedAt);
        
        List<ServiceMetrics> metricsList = serviceMetricsMapper.selectList(wrapper);
        
        Map<String, Object> result = new HashMap<>();
        result.put("serviceName", serviceName);
        result.put("metricType", metricType);
        result.put("data", metricsList);
        
        return result;
    }
    
    @Override
    public List<ServiceMetricsVO> getServiceHealthOverview() {
        List<ServiceMetrics> metricsList = serviceMetricsMapper.selectHealthOverview();
        return metricsList.stream()
                .map(this::convertToServiceMetricsVO)
                .collect(Collectors.toList());
    }
    
    @Override
    public Page<BackupVO> getBackupList(BackupQueryDTO queryDTO) {
        Page<DataBackup> page = new Page<>(queryDTO.getPageNum(), queryDTO.getPageSize());
        LambdaQueryWrapper<DataBackup> wrapper = new LambdaQueryWrapper<>();
        
        if (StringUtils.hasText(queryDTO.getBackupType())) {
            wrapper.eq(DataBackup::getBackupType, queryDTO.getBackupType());
        }
        if (StringUtils.hasText(queryDTO.getStorageType())) {
            wrapper.eq(DataBackup::getStorageType, queryDTO.getStorageType());
        }
        if (StringUtils.hasText(queryDTO.getStatus())) {
            wrapper.eq(DataBackup::getStatus, queryDTO.getStatus());
        }
        
        wrapper.orderByDesc(DataBackup::getCreatedAt);
        
        Page<DataBackup> backupPage = dataBackupMapper.selectPage(page, wrapper);
        
        List<BackupVO> voList = backupPage.getRecords().stream()
                .map(this::convertToBackupVO)
                .collect(Collectors.toList());
        
        Page<BackupVO> resultPage = new Page<>(backupPage.getCurrent(), backupPage.getSize(), backupPage.getTotal());
        resultPage.setRecords(voList);
        
        return resultPage;
    }
    
    @Override
    @Transactional(rollbackFor = Exception.class)
    public void createBackup(CreateBackupDTO createDTO, Long operatorId) {
        DataBackup backup = new DataBackup();
        BeanUtils.copyProperties(createDTO, backup);
        backup.setStatus("pending");
        backup.setOperatorId(operatorId);
        
        // 获取操作人姓名
        SysUser operator = sysUserMapper.selectById(operatorId);
        backup.setOperatorName(operator != null ? operator.getRealName() : null);
        
        // 计算过期时间
        Calendar calendar = Calendar.getInstance();
        calendar.add(Calendar.DAY_OF_YEAR, createDTO.getRetentionDays());
        backup.setExpireAt(calendar.getTime());
        
        dataBackupMapper.insert(backup);
        
        log.info("备份任务已创建，备份ID：{}", backup.getBackupId());
        
        // TODO: 异步执行备份任务
    }
    
    @Override
    @Transactional(rollbackFor = Exception.class)
    public void restoreBackup(RestoreBackupDTO restoreDTO, Long operatorId) {
        DataBackup backup = dataBackupMapper.selectById(restoreDTO.getBackupId());
        if (backup == null) {
            throw new IllegalArgumentException("备份不存在");
        }
        
        if (!"success".equals(backup.getStatus())) {
            throw new IllegalStateException("只有成功的备份才能恢复");
        }
        
        log.warn("开始恢复备份，备份ID：{}，操作人：{}", restoreDTO.getBackupId(), operatorId);
        
        // TODO: 执行实际的恢复逻辑
        
        log.info("备份恢复任务已提交");
    }
    
    @Override
    @Transactional(rollbackFor = Exception.class)
    public void deleteBackup(Long backupId) {
        DataBackup backup = dataBackupMapper.selectById(backupId);
        if (backup == null) {
            throw new IllegalArgumentException("备份不存在");
        }
        
        dataBackupMapper.deleteById(backupId);
        
        log.info("备份已删除，备份ID：{}", backupId);
    }
    
    @Override
    public Map<String, Object> getBackupStatistics() {
        return dataBackupMapper.selectBackupStatistics();
    }
    
    @Override
    public List<OpsPersonnelVO> getOpsPersonnel() {
        // 查询所有具有运维角色的用户
        LambdaQueryWrapper<SysUser> wrapper = new LambdaQueryWrapper<>();
        wrapper.eq(SysUser::getRoleType, "ops_admin")
                .or()
                .eq(SysUser::getRoleType, "admin")
                .eq(SysUser::getStatus, "active");
        
        List<SysUser> users = sysUserMapper.selectList(wrapper);
        
        return users.stream()
                .map(user -> {
                    OpsPersonnelVO vo = new OpsPersonnelVO();
                    vo.setUserId(user.getUserId());
                    vo.setRealName(user.getRealName());
                    vo.setPhone(user.getPhone());
                    vo.setEmail(user.getEmail());
                    vo.setRole(user.getRoleType());
                    return vo;
                })
                .collect(Collectors.toList());
    }
    
    // ==================== 私有辅助方法 ====================
    
    private AlertVO convertToAlertVO(Alert alert) {
        AlertVO vo = new AlertVO();
        BeanUtils.copyProperties(alert, vo);
        return vo;
    }
    
    private ServiceMetricsVO convertToServiceMetricsVO(ServiceMetrics metrics) {
        ServiceMetricsVO vo = new ServiceMetricsVO();
        BeanUtils.copyProperties(metrics, vo);
        return vo;
    }
    
    private BackupVO convertToBackupVO(DataBackup backup) {
        BackupVO vo = new BackupVO();
        BeanUtils.copyProperties(backup, vo);
        return vo;
    }
    
    private Date calculateStartTime(String timeRange) {
        Calendar calendar = Calendar.getInstance();
        
        switch (timeRange) {
            case "6h":
                calendar.add(Calendar.HOUR_OF_DAY, -6);
                break;
            case "24h":
                calendar.add(Calendar.HOUR_OF_DAY, -24);
                break;
            case "7d":
                calendar.add(Calendar.DAY_OF_YEAR, -7);
                break;
            case "1h":
            default:
                calendar.add(Calendar.HOUR_OF_DAY, -1);
                break;
        }
        
        return calendar.getTime();
    }
}
