package gzu.org.zhihangmanager.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.controller.admin.dto.ComplaintArbitrationDTO;
import gzu.org.zhihangmanager.controller.admin.dto.ComplaintQueryDTO;
import gzu.org.zhihangmanager.controller.admin.vo.ComplaintDetailVO;
import gzu.org.zhihangmanager.controller.admin.vo.ComplaintVO;
import gzu.org.zhihangmanager.domain.*;
import gzu.org.zhihangmanager.mapper.*;
import gzu.org.zhihangmanager.service.ComplaintArbitrationService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.List;
import java.util.stream.Collectors;

/**
 * 客诉仲裁服务实现类
 */
@Slf4j
@Service
@RequiredArgsConstructor
public class ComplaintArbitrationServiceImpl implements ComplaintArbitrationService {
    
    private final ComplaintMapper complaintMapper;
    private final SysUserMapper userMapper;
    private final JobMapper jobMapper;
    private final CompanyMapper companyMapper;
    private final OperationLogMapper operationLogMapper;
    private final UserNotificationMapper userNotificationMapper;
    private final HrProfileMapper hrProfileMapper;
    
    @Override
    public Page<ComplaintVO> getComplaintPage(ComplaintQueryDTO queryDTO) {
        log.info("查询客诉工单列表，参数：{}", queryDTO);
        
        // 构建分页对象
        Page<Complaint> page = new Page<>(queryDTO.getPageNum(), queryDTO.getPageSize());
        
        // 构建查询条件
        LambdaQueryWrapper<Complaint> wrapper = new LambdaQueryWrapper<>();
        
        // 状态筛选
        if (StringUtils.hasText(queryDTO.getStatus())) {
            wrapper.eq(Complaint::getStatus, queryDTO.getStatus());
        }
        
        // 目标类型筛选
        if (StringUtils.hasText(queryDTO.getTargetType())) {
            wrapper.eq(Complaint::getTargetType, queryDTO.getTargetType());
        }
        
        // 时间区间筛选
        if (StringUtils.hasText(queryDTO.getStartTime())) {
            try {
                SimpleDateFormat sdf = new SimpleDateFormat("yyyy-MM-dd HH:mm:ss");
                Date startDate = sdf.parse(queryDTO.getStartTime());
                wrapper.ge(Complaint::getCreatedAt, startDate);
            } catch (Exception e) {
                log.warn("开始时间解析失败：{}", e.getMessage());
            }
        }
        if (StringUtils.hasText(queryDTO.getEndTime())) {
            try {
                SimpleDateFormat sdf = new SimpleDateFormat("yyyy-MM-dd HH:mm:ss");
                Date endDate = sdf.parse(queryDTO.getEndTime());
                wrapper.le(Complaint::getCreatedAt, endDate);
            } catch (Exception e) {
                log.warn("结束时间解析失败：{}", e.getMessage());
            }
        }
        
        // 按创建时间倒序排列，优先处理最新工单
        wrapper.orderByDesc(Complaint::getCreatedAt);
        
        // 执行分页查询
        Page<Complaint> complaintPage = complaintMapper.selectPage(page, wrapper);
        
        // 转换为VO并连表获取举报人名称和目标名称
        List<ComplaintVO> voList = complaintPage.getRecords().stream()
                .map(complaint -> {
                    // 查询举报人姓名
                    String complainantName = "未知用户";
                    SysUser user = userMapper.selectById(complaint.getComplainantId());
                    if (user != null) {
                        complainantName = user.getUsername();
                    }
                    
                    // 查询目标名称（企业名或岗位名）
                    String targetName = "未知目标";
                    if ("job".equals(complaint.getTargetType())) {
                        Job job = jobMapper.selectById(complaint.getTargetId());
                        if (job != null) {
                            targetName = job.getTitle();
                        }
                    } else if ("company".equals(complaint.getTargetType())) {
                        Company company = companyMapper.selectById(complaint.getTargetId());
                        if (company != null) {
                            targetName = company.getName();
                        }
                    }
                    
                    return ComplaintVO.builder()
                            .complaintId(complaint.getComplaintId())
                            .complainantId(complaint.getComplainantId())
                            .complainantName(complainantName)
                            .targetType(complaint.getTargetType())
                            .targetId(complaint.getTargetId())
                            .targetName(targetName)
                            .reason(complaint.getReason())
                            .status(complaint.getStatus())
                            .createdAt(complaint.getCreatedAt())
                            .build();
                })
                .collect(Collectors.toList());
        
        // 构建返回的分页对象
        Page<ComplaintVO> resultPage = new Page<>(complaintPage.getCurrent(), complaintPage.getSize(), complaintPage.getTotal());
        resultPage.setRecords(voList);
        
        log.info("查询客诉工单列表完成，共{}条记录", resultPage.getTotal());
        return resultPage;
    }
    
    @Override
    public ComplaintDetailVO getComplaintDetail(Long complaintId) {
        log.info("查询客诉详情，客诉ID：{}", complaintId);
        
        // 查询客诉基础信息
        Complaint complaint = complaintMapper.selectById(complaintId);
        if (complaint == null) {
            throw new IllegalArgumentException("客诉不存在，ID：" + complaintId);
        }
        
        // 查询举报人姓名
        String complainantName = "未知用户";
        SysUser user = userMapper.selectById(complaint.getComplainantId());
        if (user != null) {
            complainantName = user.getUsername();
        }
        
        // 构建VO
        ComplaintDetailVO detailVO = ComplaintDetailVO.builder()
                .complaintId(complaint.getComplaintId())
                .complainantId(complaint.getComplainantId())
                .complainantName(complainantName)
                .targetType(complaint.getTargetType())
                .targetId(complaint.getTargetId())
                .reason(complaint.getReason())
                .evidence(complaint.getEvidence())
                .status(complaint.getStatus())
                .verdict(complaint.getVerdict())
                .build();
        
        // 根据目标类型查询涉事对象的实时信息
        if ("job".equals(complaint.getTargetType())) {
            Job job = jobMapper.selectById(complaint.getTargetId());
            if (job != null) {
                detailVO.setJobTitle(job.getTitle());
                detailVO.setJobStatus(job.getStatus());
                
                // 查询企业信息
                Company company = companyMapper.selectById(job.getCompanyId());
                if (company != null) {
                    detailVO.setCompanyName(company.getName());
                    detailVO.setCompanyCreditScore(company.getCreditScore());
                }
            }
        } else if ("company".equals(complaint.getTargetType())) {
            Company company = companyMapper.selectById(complaint.getTargetId());
            if (company != null) {
                detailVO.setCompanyName(company.getName());
                detailVO.setCompanyCreditScore(company.getCreditScore());
            }
        }
        
        log.info("查询客诉详情完成");
        return detailVO;
    }
    
    @Override
    @Transactional(rollbackFor = Exception.class)
    public void arbitrateComplaint(ComplaintArbitrationDTO arbitrationDTO, Long operatorId) {
        log.info("开始仲裁客诉，客诉ID：{}，操作人ID：{}", arbitrationDTO.getComplaintId(), operatorId);
        
        // 1. 校验客诉是否存在
        Complaint complaint = complaintMapper.selectById(arbitrationDTO.getComplaintId());
        if (complaint == null) {
            throw new IllegalArgumentException("客诉不存在，ID：" + arbitrationDTO.getComplaintId());
        }
        
        // 2. 步骤1：更新客诉状态为resolved，写入仲裁书和处理人
        complaint.setStatus("resolved");
        complaint.setVerdict(arbitrationDTO.getVerdict());
        complaint.setProcessedBy(operatorId);
        complaint.setResolvedAt(new Date());
        
        int updateCount = complaintMapper.updateById(complaint);
        if (updateCount <= 0) {
            throw new RuntimeException("客诉状态更新失败");
        }
        
        // 3. 步骤2：风控断路器 - 如果勾选了下架，立刻下架岗位
        if (Boolean.TRUE.equals(arbitrationDTO.getShouldBanJob())) {
            if ("job".equals(complaint.getTargetType())) {
                Job job = jobMapper.selectById(complaint.getTargetId());
                if (job != null) {
                    job.setStatus("rejected");
                    jobMapper.updateById(job);
                    log.info("岗位已下架，岗位ID：{}", job.getJobId());
                }
            }
        }
        
        // 4. 步骤3：风控惩戒 - 如果填写了扣分，跨表扣除企业信用分
        if (arbitrationDTO.getDeductScore() != null && arbitrationDTO.getDeductScore() > 0) {
            Long companyId = null;
            
            // 确定企业ID
            if ("company".equals(complaint.getTargetType())) {
                companyId = complaint.getTargetId();
            } else if ("job".equals(complaint.getTargetType())) {
                Job job = jobMapper.selectById(complaint.getTargetId());
                if (job != null) {
                    companyId = job.getCompanyId();
                }
            }
            
            if (companyId != null) {
                Company company = companyMapper.selectById(companyId);
                if (company != null) {
                    int currentScore = company.getCreditScore() != null ? company.getCreditScore() : 100;
                    int newScore = Math.max(0, currentScore - arbitrationDTO.getDeductScore());
                    
                    company.setCreditScore(newScore);
                    companyMapper.updateById(company);
                    
                    log.info("企业信用分扣分成功，企业ID：{}，原分数：{}，新分数：{}", 
                            companyId, currentScore, newScore);
                }
            }
        }
        
        // 5. 步骤4：审计留痕 - 写入operation_logs
        String detailsJson = String.format(
            "{\"complaintId\":%d,\"verdict\":\"%s\",\"shouldBanJob\":%b,\"deductScore\":%d}",
            arbitrationDTO.getComplaintId(),
            escapeJsonString(arbitrationDTO.getVerdict() != null ? arbitrationDTO.getVerdict() : ""),
            arbitrationDTO.getShouldBanJob() != null ? arbitrationDTO.getShouldBanJob() : false,
            arbitrationDTO.getDeductScore() != null ? arbitrationDTO.getDeductScore() : 0
        );
        
        OperationLog operationLog = new OperationLog();
        operationLog.setOperatorId(operatorId);
        operationLog.setOperatorType("admin");
        operationLog.setAction("arbitrate_complaint");
        operationLog.setTargetType("complaint");
        operationLog.setTargetId(arbitrationDTO.getComplaintId());
        operationLog.setDetails(detailsJson);
        operationLogMapper.insert(operationLog);
        
        log.info("审计日志已记录，操作ID={}", operationLog.getLogId());
        
        // 6. 步骤5：双向信令通知
        try {
            // 6.1 通知求职者（维权成功）
            UserNotification seekerNotification = new UserNotification();
            seekerNotification.setUserId(complaint.getComplainantId());
            seekerNotification.setTitle("客诉仲裁通知");
            seekerNotification.setContent(String.format(
                "您提交的客诉（ID：%d）已仲裁完成。裁决结果：%s",
                complaint.getComplaintId(),
                arbitrationDTO.getVerdict()
            ));
            seekerNotification.setIsRead(false);
            seekerNotification.setCreatedAt(new Date());
            userNotificationMapper.insert(seekerNotification);
            
            log.info("求职者通知已发送，用户ID={}", complaint.getComplainantId());
            
            // 6.2 通知企业HR（判决结果与惩戒决定）
            Long companyId = null;
            if ("company".equals(complaint.getTargetType())) {
                companyId = complaint.getTargetId();
            } else if ("job".equals(complaint.getTargetType())) {
                Job job = jobMapper.selectById(complaint.getTargetId());
                if (job != null) {
                    companyId = job.getCompanyId();
                }
            }
            
            if (companyId != null) {
                // 查找该企业名下的HR
                LambdaQueryWrapper<HrProfile> hrWrapper = new LambdaQueryWrapper<>();
                hrWrapper.eq(HrProfile::getCompanyId, companyId);
                List<HrProfile> hrProfiles = hrProfileMapper.selectList(hrWrapper);
                
                for (HrProfile hrProfile : hrProfiles) {
                    UserNotification hrNotification = new UserNotification();
                    hrNotification.setUserId(hrProfile.getUserId());
                    hrNotification.setTitle("客诉仲裁处罚通知");
                    
                    StringBuilder content = new StringBuilder();
                    content.append(String.format("您的企业涉及客诉（ID：%d）已被仲裁。", complaint.getComplaintId()));
                    content.append(String.format("裁决结果：%s", arbitrationDTO.getVerdict()));
                    
                    if (Boolean.TRUE.equals(arbitrationDTO.getShouldBanJob())) {
                        content.append("【处罚】相关岗位已被下架。");
                    }
                    if (arbitrationDTO.getDeductScore() != null && arbitrationDTO.getDeductScore() > 0) {
                        content.append(String.format("【处罚】企业信用分扣除%d分。", arbitrationDTO.getDeductScore()));
                    }
                    
                    hrNotification.setContent(content.toString());
                    hrNotification.setIsRead(false);
                    hrNotification.setCreatedAt(new Date());
                    userNotificationMapper.insert(hrNotification);
                }
                
                log.info("HR通知已发送，企业ID={}，HR数量={}", companyId, hrProfiles.size());
            }
        } catch (Exception e) {
            log.error("发送通知失败，但不影响主流程", e);
        }
        
        log.info("客诉仲裁执行完成，客诉ID={}", arbitrationDTO.getComplaintId());
    }
    
    /**
     * 转义JSON字符串中的特殊字符
     */
    private String escapeJsonString(String input) {
        if (input == null) {
            return "";
        }
        return input.replace("\\", "\\\\")
                    .replace("\"", "\\\"")
                    .replace("\n", "\\n")
                    .replace("\r", "\\r")
                    .replace("\t", "\\t");
    }
}
