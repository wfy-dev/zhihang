package gzu.org.zhihangmanager.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.annotation.OperationLogAnnotation;
import gzu.org.zhihangmanager.controller.admin.dto.CompanyCreditAdjustDTO;
import gzu.org.zhihangmanager.controller.admin.dto.CompanyCreditQueryDTO;
import gzu.org.zhihangmanager.controller.admin.vo.CompanyCreditRankVO;
import gzu.org.zhihangmanager.controller.admin.vo.CreditChangeItemVO;
import gzu.org.zhihangmanager.domain.Company;
import gzu.org.zhihangmanager.domain.Complaint;
import gzu.org.zhihangmanager.domain.OperationLog;
import gzu.org.zhihangmanager.mapper.CompanyMapper;
import gzu.org.zhihangmanager.mapper.ComplaintMapper;
import gzu.org.zhihangmanager.mapper.OperationLogMapper;
import gzu.org.zhihangmanager.service.CompanyCreditService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

import java.time.ZoneId;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.stream.Collectors;

/**
 * 企业信用管理服务实现类
 */
@Slf4j
@Service
@RequiredArgsConstructor
public class CompanyCreditServiceImpl implements CompanyCreditService {
    
    private final CompanyMapper companyMapper;
    private final ComplaintMapper complaintMapper;
    private final OperationLogMapper operationLogMapper;
    
    @Override
    public Page<CompanyCreditRankVO> getCompanyCreditRanking(CompanyCreditQueryDTO queryDTO) {
        log.info("查询企业信用排行，参数：{}", queryDTO);
        
        // 构建分页对象
        Page<Company> page = new Page<>(queryDTO.getPageNum(), queryDTO.getPageSize());
        
        // 构建查询条件
        LambdaQueryWrapper<Company> wrapper = new LambdaQueryWrapper<>();
        
        // 企业名称模糊搜索
        if (StringUtils.hasText(queryDTO.getCompanyName())) {
            wrapper.like(Company::getName, queryDTO.getCompanyName());
        }
        
        // 统一社会信用代码精确匹配
        if (StringUtils.hasText(queryDTO.getCreditCode())) {
            wrapper.eq(Company::getCreditCode, queryDTO.getCreditCode());
        }
        
        // 信用分区间筛选
        if (queryDTO.getMinCreditScore() != null) {
            wrapper.ge(Company::getCreditScore, queryDTO.getMinCreditScore());
        }
        if (queryDTO.getMaxCreditScore() != null) {
            wrapper.le(Company::getCreditScore, queryDTO.getMaxCreditScore());
        }
        
        // 排除已删除的企业
        wrapper.isNull(Company::getDeletedAt);
        
        // 执行分页查询
        Page<Company> companyPage = companyMapper.selectPage(page, wrapper);
        
        // 转换为VO并统计投诉次数
        List<CompanyCreditRankVO> voList = companyPage.getRecords().stream()
                .map(company -> {
                    // 统计该企业已裁决的投诉次数
                    Long complaintCount = complaintMapper.countResolvedComplaintsByCompanyId(company.getCompanyId());
                    
                    return CompanyCreditRankVO.builder()
                            .companyId(company.getCompanyId())
                            .companyName(company.getName())
                            .creditCode(company.getCreditCode())
                            .industry(company.getIndustry())
                            .city(company.getCity())
                            .size(company.getSize())
                            .creditScore(company.getCreditScore())
                            .resolvedComplaintCount(complaintCount)
                            .authStatus(company.getAuthStatus())
                            .createdAt(company.getCreatedAt())
                            .build();
                })
                .collect(Collectors.toList());
        
        // 内存排序（根据sortBy和sortOrder）
        String sortBy = queryDTO.getSortBy();
        String sortOrder = queryDTO.getSortOrder();
        
        if ("complaint_count".equals(sortBy)) {
            // 按投诉次数排序
            if ("desc".equalsIgnoreCase(sortOrder)) {
                voList.sort(Comparator.comparing(CompanyCreditRankVO::getResolvedComplaintCount, 
                        Comparator.nullsLast(Comparator.reverseOrder())));
            } else {
                voList.sort(Comparator.comparing(CompanyCreditRankVO::getResolvedComplaintCount, 
                        Comparator.nullsFirst(Comparator.naturalOrder())));
            }
        } else {
            // 默认按信用分排序
            if ("desc".equalsIgnoreCase(sortOrder)) {
                voList.sort(Comparator.comparing(CompanyCreditRankVO::getCreditScore, 
                        Comparator.nullsLast(Comparator.reverseOrder())));
            } else {
                voList.sort(Comparator.comparing(CompanyCreditRankVO::getCreditScore, 
                        Comparator.nullsFirst(Comparator.naturalOrder())));
            }
        }
        
        // 构建返回的分页对象
        Page<CompanyCreditRankVO> resultPage = new Page<>(companyPage.getCurrent(), companyPage.getSize(), companyPage.getTotal());
        resultPage.setRecords(voList);
        
        log.info("查询企业信用排行完成，共{}条记录", resultPage.getTotal());
        return resultPage;
    }
    
    @Override
    public List<CreditChangeItemVO> getCreditChangeHistory(Long companyId) {
        log.info("查询企业信用变更历史，企业ID：{}", companyId);
        
        List<CreditChangeItemVO> changeItems = new ArrayList<>();
        
        // 1. 查询该企业所有已裁决的投诉记录（客诉败诉导致的扣分事件）
        LambdaQueryWrapper<Complaint> complaintWrapper = new LambdaQueryWrapper<>();
        complaintWrapper.eq(Complaint::getTargetType, "company")
                .eq(Complaint::getTargetId, companyId)
                .eq(Complaint::getStatus, "resolved")
                .orderByDesc(Complaint::getResolvedAt);
        
        List<Complaint> complaints = complaintMapper.selectList(complaintWrapper);
        
        for (Complaint complaint : complaints) {
            CreditChangeItemVO item = CreditChangeItemVO.builder()
                    .eventId(complaint.getComplaintId())
                    .eventType("complaint_resolved")
                    .description("客诉裁决 - 投诉原因：" + complaint.getReason())
                    .scoreChange(null) // 投诉裁决不直接关联分值变化，由系统规则决定
                    .reason(complaint.getVerdict())
                    .operatorId(null)
                    .occurredAt(complaint.getResolvedAt() != null ? complaint.getResolvedAt().toInstant().atZone(ZoneId.systemDefault()).toLocalDateTime() : null)
                    .build();
            changeItems.add(item);
        }
        
        // 2. 查询该企业所有手动调分的操作日志
        LambdaQueryWrapper<OperationLog> logWrapper = new LambdaQueryWrapper<>();
        logWrapper.eq(OperationLog::getTargetType, "company")
                .eq(OperationLog::getTargetId, companyId)
                .eq(OperationLog::getAction, "adjust_company_credit")
                .orderByDesc(OperationLog::getCreatedAt);
        
        List<OperationLog> operationLogs = operationLogMapper.selectList(logWrapper);
        
        for (OperationLog log : operationLogs) {
            // 从details中解析调整分值（假设details存储了JSON格式的调整信息）
            Integer scoreChange = extractScoreChangeFromDetails(log.getDetails());
            
            CreditChangeItemVO item = CreditChangeItemVO.builder()
                    .eventId(log.getLogId())
                    .eventType("manual_adjustment")
                    .description("管理员手动调整信用分")
                    .scoreChange(scoreChange)
                    .reason(extractReasonFromDetails(log.getDetails()))
                    .operatorId(log.getOperatorId())
                    .occurredAt(log.getCreatedAt())
                    .build();
            changeItems.add(item);
        }
        
        // 3. 按发生时间倒序排列
        changeItems.sort(Comparator.comparing(CreditChangeItemVO::getOccurredAt, 
                Comparator.nullsLast(Comparator.reverseOrder())));
        
        log.info("查询企业信用变更历史完成，共{}条记录", changeItems.size());
        return changeItems;
    }
    
    @Override
    @Transactional(rollbackFor = Exception.class)
    @OperationLogAnnotation(
            action = "adjust_company_credit",
            module = "company",
            sensitive = true,
            targetType = "company",
            targetId = "#adjustDTO.companyId"
    )
    public void adjustCompanyCredit(CompanyCreditAdjustDTO adjustDTO, Long operatorId) {
        log.info("开始调整企业信用分，企业ID：{}，调整分值：{}，操作人ID：{}", 
                adjustDTO.getCompanyId(), adjustDTO.getAdjustScore(), operatorId);
        
        // 1. 校验企业是否存在
        Company company = companyMapper.selectById(adjustDTO.getCompanyId());
        if (company == null) {
            throw new IllegalArgumentException("企业不存在，ID：" + adjustDTO.getCompanyId());
        }
        
        // 2. 校验调整分值合理性
        if (adjustDTO.getAdjustScore() == 0) {
            throw new IllegalArgumentException("调整分值不能为0");
        }
        
        // 3. 计算调整后的信用分
        int currentScore = company.getCreditScore() != null ? company.getCreditScore() : 0;
        int newScore = currentScore + adjustDTO.getAdjustScore();
        
        // 4. 数据安全校验：确保修改后的信用分在0-100之间
        if (newScore < 0) {
            throw new IllegalArgumentException("调整后信用分不能低于0，当前分数：" + currentScore + "，调整分值：" + adjustDTO.getAdjustScore());
        }
        if (newScore > 100) {
            throw new IllegalArgumentException("调整后信用分不能超过100，当前分数：" + currentScore + "，调整分值：" + adjustDTO.getAdjustScore());
        }
        
        // 5. 执行信用分更新
        company.setCreditScore(newScore);
        int updateCount = companyMapper.updateById(company);
        if (updateCount <= 0) {
            throw new RuntimeException("企业信用分更新失败");
        }
        
        // 6. 审计留痕：写入操作日志
        OperationLog operationLog = new OperationLog();
        operationLog.setOperatorId(operatorId);
        operationLog.setOperatorType("admin");
        operationLog.setAction("adjust_company_credit");
        operationLog.setTargetType("company");
        operationLog.setTargetId(adjustDTO.getCompanyId());
        
        // 构建details JSON字符串（确保是合法的JSON格式）
        String detailsJson = String.format(
                "{\"adjustScore\":%d,\"previousScore\":%d,\"newScore\":%d,\"reason\":\"%s\"}",
                adjustDTO.getAdjustScore(),
                currentScore,
                newScore,
                escapeJsonString(adjustDTO.getReason())
        );
        operationLog.setDetails(detailsJson);
        
        operationLogMapper.insert(operationLog);
        
        log.info("企业信用分调整成功，企业ID：{}，原分数：{}，新分数：{}，调整原因：{}", 
                adjustDTO.getCompanyId(), currentScore, newScore, adjustDTO.getReason());
    }
    
    /**
     * 从details中提取调整分值
     */
    private Integer extractScoreChangeFromDetails(Object details) {
        if (details == null) {
            return null;
        }
        try {
            String detailsStr = details.toString();
            // 简单解析JSON中的adjustScore字段
            if (detailsStr.contains("adjustScore")) {
                int start = detailsStr.indexOf("adjustScore") + 13;
                int end = detailsStr.indexOf(",", start);
                if (end == -1) {
                    end = detailsStr.indexOf("}", start);
                }
                String scoreStr = detailsStr.substring(start, end).trim();
                return Integer.parseInt(scoreStr);
            }
        } catch (Exception e) {
            log.warn("解析调整分值失败：{}", e.getMessage());
        }
        return null;
    }
    
    /**
     * 从details中提取调整原因
     */
    private String extractReasonFromDetails(Object details) {
        if (details == null) {
            return null;
        }
        try {
            String detailsStr = details.toString();
            if (detailsStr.contains("reason")) {
                int start = detailsStr.indexOf("reason") + 8;
                int end = detailsStr.lastIndexOf("\"");
                if (start < end) {
                    return detailsStr.substring(start, end).replace("\\\"", "\"");
                }
            }
        } catch (Exception e) {
            log.warn("解析调整原因失败：{}", e.getMessage());
        }
        return null;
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
