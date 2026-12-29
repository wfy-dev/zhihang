package gzu.org.zhihangmanager.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.annotation.OperationLogAnnotation;
import gzu.org.zhihangmanager.controller.admin.dto.JobBanDTO;
import gzu.org.zhihangmanager.controller.admin.dto.JobRegulateQueryDTO;
import gzu.org.zhihangmanager.controller.admin.vo.JobBanHistoryVO;
import gzu.org.zhihangmanager.controller.admin.vo.JobRegulateVO;
import gzu.org.zhihangmanager.domain.Company;
import gzu.org.zhihangmanager.domain.Complaint;
import gzu.org.zhihangmanager.domain.HrProfile;
import gzu.org.zhihangmanager.domain.Job;
import gzu.org.zhihangmanager.domain.OperationLog;
import gzu.org.zhihangmanager.domain.UserNotification;
import gzu.org.zhihangmanager.mapper.*;
import gzu.org.zhihangmanager.service.JobRegulateService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

import java.util.Date;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.stream.Collectors;

/**
 * 岗位监管服务实现类
 */
@Slf4j
@Service
@RequiredArgsConstructor
public class JobRegulateServiceImpl implements JobRegulateService {
    
    private final JobMapper jobMapper;
    private final CompanyMapper companyMapper;
    private final ComplaintMapper complaintMapper;
    private final HrProfileMapper hrProfileMapper;
    private final UserNotificationMapper userNotificationMapper;
    private final OperationLogMapper operationLogMapper;
    
    @Override
    public Page<JobRegulateVO> getJobRegulatePage(JobRegulateQueryDTO queryDTO) {
        log.info("查询岗位监管列表，参数：{}", queryDTO);
        
        // 构建分页对象
        Page<Job> page = new Page<>(queryDTO.getPageNum(), queryDTO.getPageSize());
        
        // 构建查询条件
        LambdaQueryWrapper<Job> wrapper = new LambdaQueryWrapper<>();
        
        // 岗位名称模糊搜索
        if (StringUtils.hasText(queryDTO.getJobTitle())) {
            wrapper.like(Job::getTitle, queryDTO.getJobTitle());
        }
        
        // 岗位状态筛选
        if (StringUtils.hasText(queryDTO.getStatus())) {
            wrapper.eq(Job::getStatus, queryDTO.getStatus());
        }
        
        // 城市筛选
        if (StringUtils.hasText(queryDTO.getCity())) {
            wrapper.eq(Job::getCity, queryDTO.getCity());
        }
        
        // 薪资范围筛选
        if (queryDTO.getSalaryMin() != null) {
            wrapper.ge(Job::getSalaryMax, queryDTO.getSalaryMin());
        }
        if (queryDTO.getSalaryMax() != null) {
            wrapper.le(Job::getSalaryMin, queryDTO.getSalaryMax());
        }
        
        // 排除已删除的岗位
        wrapper.isNull(Job::getDeletedAt);
        
        // 执行分页查询
        Page<Job> jobPage = jobMapper.selectPage(page, wrapper);
        
        // 转换为VO并统计投诉次数、关联企业信息
        List<JobRegulateVO> voList = jobPage.getRecords().stream()
                .map(job -> {
                    // 查询企业信息
                    Company company = companyMapper.selectById(job.getCompanyId());
                    String companyName = company != null ? company.getName() : "未知企业";
                    String creditCode = company != null ? company.getCreditCode() : null;
                    
                    // 统计该岗位被举报次数（target_type='job'且target_id=jobId）
                    LambdaQueryWrapper<Complaint> complaintWrapper = new LambdaQueryWrapper<>();
                    complaintWrapper.eq(Complaint::getTargetType, "job")
                            .eq(Complaint::getTargetId, job.getJobId());
                    Long complaintCount = complaintMapper.selectCount(complaintWrapper);
                    
                    return JobRegulateVO.builder()
                            .jobId(job.getJobId())
                            .jobTitle(job.getTitle())
                            .companyId(job.getCompanyId())
                            .companyName(companyName)
                            .creditCode(creditCode)
                            .category(job.getCategory())
                            .city(job.getCity())
                            .salaryMin(job.getSalaryMin())
                            .salaryMax(job.getSalaryMax())
                            .salaryType(job.getSalaryType())
                            .experienceRequired(job.getExperienceRequired())
                            .educationRequired(job.getEducationRequired())
                            .status(job.getStatus())
                            .complaintCount(complaintCount)
                            .publishTime(job.getPublishTime())
                            .createdAt(job.getCreatedAt())
                            .build();
                })
                .collect(Collectors.toList());
        
        // 内存排序（根据sortBy和sortOrder）
        String sortBy = queryDTO.getSortBy();
        String sortOrder = queryDTO.getSortOrder();
        
        if ("publish_time".equals(sortBy)) {
            // 按发布时间排序
            if ("desc".equalsIgnoreCase(sortOrder)) {
                voList.sort(Comparator.comparing(JobRegulateVO::getPublishTime, 
                        Comparator.nullsLast(Comparator.reverseOrder())));
            } else {
                voList.sort(Comparator.comparing(JobRegulateVO::getPublishTime, 
                        Comparator.nullsFirst(Comparator.naturalOrder())));
            }
        } else {
            // 默认按被举报次数排序
            if ("desc".equalsIgnoreCase(sortOrder)) {
                voList.sort(Comparator.comparing(JobRegulateVO::getComplaintCount, 
                        Comparator.nullsLast(Comparator.reverseOrder())));
            } else {
                voList.sort(Comparator.comparing(JobRegulateVO::getComplaintCount, 
                        Comparator.nullsFirst(Comparator.naturalOrder())));
            }
        }
        
        // 企业名称模糊搜索（内存过滤，因为需要JOIN查询）
        if (StringUtils.hasText(queryDTO.getCompanyName())) {
            voList = voList.stream()
                    .filter(vo -> vo.getCompanyName() != null && 
                            vo.getCompanyName().contains(queryDTO.getCompanyName()))
                    .collect(Collectors.toList());
        }
        
        // 构建返回的分页对象
        Page<JobRegulateVO> resultPage = new Page<>(jobPage.getCurrent(), jobPage.getSize(), voList.size());
        resultPage.setRecords(voList);
        
        log.info("查询岗位监管列表完成，共{}条记录", resultPage.getTotal());
        return resultPage;
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    @OperationLogAnnotation(action = "approve_job", module = "job", targetType = "job", targetId = "#jobId")
    public void approveJob(Long jobId, Long operatorId) {
        log.info("开始审核通过岗位，岗位ID：{}，操作人ID：{}", jobId, operatorId);

        // 1. 校验岗位是否存在且状态为待审核
        Job job = jobMapper.selectById(jobId);
        if (job == null) {
            throw new IllegalArgumentException("岗位不存在，ID：" + jobId);
        }
        if (!"pending".equals(job.getStatus())) {
            throw new IllegalStateException("岗位状态不是待审核，无法执行通过操作。当前状态：" + job.getStatus());
        }

        // 2. 变更岗位状态为 published，并设置上线时间
        job.setStatus("published");
        job.setPublishTime(new Date()); // 修复：使用 java.util.Date
        int updateCount = jobMapper.updateById(job);
        if (updateCount <= 0) {
            throw new RuntimeException("岗位状态更新为published失败");
        }

        // 3. (可选) 发送通知给发布者
        sendNotificationToPublisher(job, "【职航】岗位发布成功",
                String.format("您发布的岗位 [%s] 已通过审核并成功上线！", job.getTitle()),
                "job_approved");

        log.info("岗位审核通过成功，岗位ID：{}", jobId);
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    @OperationLogAnnotation(action = "reject_job", module = "job", targetType = "job", targetId = "#jobId")
    public void rejectJob(Long jobId, String reason, Long operatorId) {
        log.info("开始审核驳回岗位，岗位ID：{}，原因：{}，操作人ID：{}", jobId, reason, operatorId);

        // 1. 校验岗位是否存在且状态为待审核
        Job job = jobMapper.selectById(jobId);
        if (job == null) {
            throw new IllegalArgumentException("岗位不存在，ID：" + jobId);
        }
        if (!"pending".equals(job.getStatus())) {
            throw new IllegalStateException("岗位状态不是待审核，无法执行驳回操作。当前状态：" + job.getStatus());
        }

        // 2. 变更岗位状态为 rejected
        job.setStatus("rejected");
        int updateCount = jobMapper.updateById(job);
        if (updateCount <= 0) {
            throw new RuntimeException("岗位状态更新为rejected失败");
        }

        // 3. (可选) 发送通知给发布者
        sendNotificationToPublisher(job, "【职航】岗位发布被驳回",
                String.format("您发布的岗位 [%s] 未能通过审核。原因：%s。请修改后重新提交。", job.getTitle(), reason),
                "job_rejected");

        log.info("岗位审核驳回成功，岗位ID：{}", jobId);
    }
    
    @Override
    @Transactional(rollbackFor = Exception.class)
    @OperationLogAnnotation(
            action = "force_offline_job",
            module = "job",
            sensitive = true,
            targetType = "job",
            targetId = "#banDTO.jobId"
    )
    public void banJob(JobBanDTO banDTO, Long operatorId) {
        log.info("开始下架岗位，岗位ID：{}，违规类型：{}，操作人ID：{}", 
                banDTO.getJobId(), banDTO.getViolationType(), operatorId);
        
        // 1. 校验岗位是否存在
        Job job = jobMapper.selectById(banDTO.getJobId());
        if (job == null) {
            throw new IllegalArgumentException("岗位不存在，ID：" + banDTO.getJobId());
        }
        
        // 2. 断路拦截一：变更岗位状态为 banned
        job.setStatus("banned");
        int updateCount = jobMapper.updateById(job);
        if (updateCount <= 0) {
            throw new RuntimeException("岗位状态更新失败");
        }
        
        // 3. 断路拦截二：一键信令级联动通知HR
        try {
            // 根据job_id查出其所属的company_id
            Long companyId = job.getCompanyId();
            
            // 查找该企业名下的HR用户ID
            LambdaQueryWrapper<HrProfile> hrWrapper = new LambdaQueryWrapper<>();
            hrWrapper.eq(HrProfile::getCompanyId, companyId);
            List<HrProfile> hrProfiles = hrProfileMapper.selectList(hrWrapper);
            
            for (HrProfile hrProfile : hrProfiles) {
                // 向消息通知表写入站内信
                UserNotification notification = new UserNotification();
                notification.setUserId(hrProfile.getUserId());
                notification.setBizType("job_ban");
                notification.setBizId(banDTO.getJobId());
                notification.setTitle("【职航风控通知】岗位强制下架");
                
                String content = String.format(
                        "您发布的岗位[%s]因涉嫌[%s]，已被系统强制下架。处罚依据：%s。请立即限期整改。",
                        job.getTitle(),
                        banDTO.getViolationType(),
                        banDTO.getBanReason()
                );
                notification.setContent(content);
                notification.setIsRead(false);
                
                userNotificationMapper.insert(notification);
                
                log.info("已向HR用户ID：{}发送下架通知", hrProfile.getUserId());
            }
        } catch (Exception e) {
            log.error("发送下架通知失败：{}", e.getMessage());
            // 不抛出异常，避免影响主流程
        }
        
        // 4. 断路拦截三：惩罚性企业信用扣分（扣15分）
        Company company = companyMapper.selectById(job.getCompanyId());
        if (company != null) {
            int currentScore = company.getCreditScore() != null ? company.getCreditScore() : 0;
            int newScore = Math.max(0, currentScore - 15); // 确保不低于0
            
            company.setCreditScore(newScore);
            companyMapper.updateById(company);
            
            log.info("企业信用分扣分成功，企业ID：{}，原分数：{}，新分数：{}", 
                    job.getCompanyId(), currentScore, newScore);
        }
        
        // 5. 审计留痕：写入操作日志
        OperationLog operationLog = new OperationLog();
        operationLog.setOperatorId(operatorId);
        operationLog.setOperatorType("admin");
        operationLog.setAction("ban_job");
        operationLog.setTargetType("job");
        operationLog.setTargetId(banDTO.getJobId());
        
        // 构建details JSON字符串
        String detailsJson = String.format(
                "{\"violationType\":\"%s\",\"banReason\":\"%s\",\"previousStatus\":\"%s\",\"newStatus\":\"banned\",\"companyId\":%d}",
                escapeJsonString(banDTO.getViolationType()),
                escapeJsonString(banDTO.getBanReason()),
                job.getStatus(),
                job.getCompanyId()
        );
        operationLog.setDetails(detailsJson);
        
        operationLogMapper.insert(operationLog);
        
        log.info("岗位下架成功，岗位ID：{}，违规类型：{}，下架原因：{}", 
                banDTO.getJobId(), banDTO.getViolationType(), banDTO.getBanReason());
    }
    
    @Override
    public List<JobBanHistoryVO> getJobBanHistory(Long jobId) {
        log.info("查询岗位下架处罚历史，岗位ID：{}", jobId);
        
        // 联查operation_logs表中action='ban_job'且target_id=jobId的记录
        LambdaQueryWrapper<OperationLog> logWrapper = new LambdaQueryWrapper<>();
        logWrapper.eq(OperationLog::getAction, "ban_job")
                .eq(OperationLog::getTargetType, "job")
                .eq(OperationLog::getTargetId, jobId)
                .orderByDesc(OperationLog::getCreatedAt);
        
        List<OperationLog> operationLogs = operationLogMapper.selectList(logWrapper);
        
        // 转换为VO
        List<JobBanHistoryVO> historyList = new ArrayList<>();
        for (OperationLog log : operationLogs) {
            // 从details中解析违规类型和下架原因
            String violationType = extractFieldFromDetails(log.getDetails(), "violationType");
            String banReason = extractFieldFromDetails(log.getDetails(), "banReason");
            
            JobBanHistoryVO vo = JobBanHistoryVO.builder()
                    .logId(log.getLogId())
                    .operatorId(log.getOperatorId())
                    .violationType(violationType)
                    .banReason(banReason)
                    .createdAt(log.getCreatedAt())
                    .build();
            
            historyList.add(vo);
        }
        
        log.info("查询岗位下架处罚历史完成，共{}条记录", historyList.size());
        return historyList;
    }

    /**
     * 发送通知给岗位发布者
     */
    private void sendNotificationToPublisher(Job job, String title, String content, String bizType) {
        try {
            if (job.getCreatedBy() != null) { // 修复：使用 getCreatedBy()
                UserNotification notification = new UserNotification();
                notification.setUserId(job.getCreatedBy()); // 修复：使用 getCreatedBy()
                notification.setBizType(bizType);
                notification.setBizId(job.getJobId());
                notification.setTitle(title);
                notification.setContent(content);
                notification.setIsRead(false);
                userNotificationMapper.insert(notification);
                log.info("已向用户ID：{}发送岗位审核结果通知", job.getCreatedBy()); // 修复：使用 getCreatedBy()
            }
        } catch (Exception e) {
            log.error("发送岗位审核通知失败：{}", e.getMessage());
            // 不抛出异常，避免影响主流程
        }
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
    
    /**
     * 从details JSON字符串中提取指定字段的值
     */
    private String extractFieldFromDetails(Object details, String fieldName) {
        if (details == null) {
            return null;
        }
        try {
            String detailsStr = details.toString();
            String pattern = "\"" + fieldName + "\":\"";
            int start = detailsStr.indexOf(pattern);
            if (start == -1) {
                return null;
            }
            
            start += pattern.length();
            int end = detailsStr.indexOf("\"", start);
            if (end == -1) {
                return null;
            }
            
            return detailsStr.substring(start, end).replace("\\\"", "\"");
        } catch (Exception e) {
            log.warn("解析details字段失败：{}", e.getMessage());
            return null;
        }
    }
}
