package gzu.org.zhihangmanager.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.controller.admin.dto.CompanyAuditDTO;
import gzu.org.zhihangmanager.controller.admin.dto.CompanyQueryDTO;
import gzu.org.zhihangmanager.controller.admin.vo.CompanyDetailVO;
import gzu.org.zhihangmanager.domain.AuditRecord;
import gzu.org.zhihangmanager.domain.Company;
import gzu.org.zhihangmanager.domain.HrProfile;
import gzu.org.zhihangmanager.domain.SysUser;
import gzu.org.zhihangmanager.mapper.AuditRecordMapper;
import gzu.org.zhihangmanager.mapper.CompanyMapper;
import gzu.org.zhihangmanager.mapper.HrProfileMapper;
import gzu.org.zhihangmanager.mapper.SysUserMapper;
import gzu.org.zhihangmanager.service.CompanyAdminService;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.Date;
import java.util.List;
import java.util.stream.Collectors;

@Slf4j
@Service
public class CompanyAdminServiceImpl implements CompanyAdminService {
    
    @Autowired
    private CompanyMapper companyMapper;
    
    @Autowired
    private HrProfileMapper hrProfileMapper;
    
    @Autowired
    private SysUserMapper userMapper;
    
    @Autowired
    private AuditRecordMapper auditRecordMapper;
    
    @Override
    public Page<Company> getCompanyList(CompanyQueryDTO queryDTO) {
        // 构建分页对象
        Page<Company> page = new Page<>(queryDTO.getPageNum(), queryDTO.getPageSize());
        
        // 构建动态查询条件
        LambdaQueryWrapper<Company> wrapper = new LambdaQueryWrapper<>();
        
        // 企业名称模糊搜索
        if (queryDTO.getCompanyName() != null && !queryDTO.getCompanyName().isEmpty()) {
            wrapper.like(Company::getName, queryDTO.getCompanyName());
        }
        
        // 信用代码精确匹配
        if (queryDTO.getCreditCode() != null && !queryDTO.getCreditCode().isEmpty()) {
            wrapper.eq(Company::getCreditCode, queryDTO.getCreditCode());
        }
        
        // 行业类型筛选
        if (queryDTO.getIndustry() != null && !queryDTO.getIndustry().isEmpty()) {
            wrapper.eq(Company::getIndustry, queryDTO.getIndustry());
        }
        
        // 审核状态筛选
        if (queryDTO.getAuthStatus() != null && !queryDTO.getAuthStatus().isEmpty()) {
            wrapper.eq(Company::getAuthStatus, queryDTO.getAuthStatus());
        }
        
        // 排除已软删除的记录
        wrapper.isNull(Company::getDeletedAt);
        
        // 按申请时间倒序排列（新申请优先）
        wrapper.orderByDesc(Company::getCreatedAt);
        
        return companyMapper.selectPage(page, wrapper);
    }
    
    @Override
    public List<Company> getCompaniesByIds(List<Long> companyIds) {
        return companyMapper.selectList(
            new LambdaQueryWrapper<Company>()
                .in(Company::getCompanyId, companyIds)
                .orderByDesc(Company::getCreatedAt)
        );
    }
    
    @Override
    public CompanyDetailVO getCompanyDetail(Long companyId) {
        // 1. 查询企业基础信息
        Company company = companyMapper.selectById(companyId);
        if (company == null) {
            throw new RuntimeException("企业不存在，ID: " + companyId);
        }
        
        // 2. 组装VO基础数据
        CompanyDetailVO vo = new CompanyDetailVO();
        vo.setCompanyId(company.getCompanyId());
        vo.setName(company.getName());
        vo.setCreditCode(company.getCreditCode());
        vo.setLogoUrl(company.getLogoUrl());
        vo.setIndustry(company.getIndustry());
        vo.setSize(company.getSize());
        vo.setCity(company.getCity());
        vo.setAddress(company.getAddress());
        vo.setDescription(company.getDescription());
        vo.setAuthStatus(company.getAuthStatus());
        vo.setCreditScore(company.getCreditScore());
        vo.setCreatedAt(company.getCreatedAt());
        vo.setUpdatedAt(company.getUpdatedAt());
        
        // 3. 联动查询该企业关联的所有HR账号信息
        List<HrProfile> hrProfiles = hrProfileMapper.selectList(
            new LambdaQueryWrapper<HrProfile>()
                .eq(HrProfile::getCompanyId, companyId)
        );
        
        List<CompanyDetailVO.HrInfoVO> hrInfoList = hrProfiles.stream().map(hr -> {
            CompanyDetailVO.HrInfoVO hrInfo = new CompanyDetailVO.HrInfoVO();
            hrInfo.setHrId(hr.getHrId());
            hrInfo.setUserId(hr.getUserId());
            hrInfo.setPosition(hr.getPosition());
            hrInfo.setAuthStatus(hr.getAuthStatus());
            
            // 查询用户表获取真实姓名和手机号
            SysUser user = userMapper.selectById(hr.getUserId());
            if (user != null) {
                hrInfo.setRealName(user.getRealName());
                hrInfo.setPhone(user.getPhone());
                hrInfo.setUserStatus(user.getStatus());
            }
            
            return hrInfo;
        }).collect(Collectors.toList());
        
        vo.setHrList(hrInfoList);
        
        // 4. 联动查询历史审核记录（驳回原因）
        List<AuditRecord> auditRecords = auditRecordMapper.selectList(
            new LambdaQueryWrapper<AuditRecord>()
                .eq(AuditRecord::getTargetType, "company")
                .eq(AuditRecord::getTargetId, companyId)
                .orderByDesc(AuditRecord::getCreatedAt)
        );
        
        List<CompanyDetailVO.AuditRecordVO> auditRecordVOs = auditRecords.stream().map(record -> {
            CompanyDetailVO.AuditRecordVO recordVO = new CompanyDetailVO.AuditRecordVO();
            recordVO.setAuditId(record.getAuditId());
            recordVO.setAction(record.getAction());
            recordVO.setReason(record.getReason());
            recordVO.setAuditorId(record.getAuditorId());
            recordVO.setCreatedAt(record.getCreatedAt());
            return recordVO;
        }).collect(Collectors.toList());
        
        vo.setAuditRecords(auditRecordVOs);
        
        return vo;
    }
    
    @Override
    @Transactional(rollbackFor = Exception.class)
    public void auditCompany(CompanyAuditDTO auditDTO, Long auditorId) {
        Long companyId = auditDTO.getCompanyId();
        String action = auditDTO.getAction();
        String reason = auditDTO.getReason();
        
        // 验证企业是否存在
        Company company = companyMapper.selectById(companyId);
        if (company == null) {
            throw new RuntimeException("企业不存在，ID: " + companyId);
        }
        
        if ("approved".equals(action)) {
            // 【若通过（Approved）】
            // 1. 更新企业认证状态为 approved
            company.setAuthStatus("approved");
            companyMapper.updateById(company);
            
            // 2. 一键联动激活：根据 company_id 找到该企业名下的所有 HR 账号，批量执行 UPDATE users SET status = 'active'
            List<HrProfile> hrProfiles = hrProfileMapper.selectList(
                new LambdaQueryWrapper<HrProfile>()
                    .eq(HrProfile::getCompanyId, companyId)
            );
            
            if (!hrProfiles.isEmpty()) {
                List<Long> userIds = hrProfiles.stream()
                    .map(HrProfile::getUserId)
                    .collect(Collectors.toList());
                
                // 批量激活 HR 账号
                for (Long userId : userIds) {
                    SysUser user = userMapper.selectById(userId);
                    if (user != null) {
                        user.setStatus("active");
                        userMapper.updateById(user);
                    }
                }
                
                log.info("企业审核通过，联动激活 {} 个HR账号，企业ID: {}", userIds.size(), companyId);
            }
            
            // 3. 记录审核流水
            AuditRecord record = new AuditRecord();
            record.setTargetType("company");
            record.setTargetId(companyId);
            record.setAction("approved");
            record.setAuditorId(auditorId);
            auditRecordMapper.insert(record);
            
            log.info("企业审核通过，企业ID: {}, 审核人ID: {}", companyId, auditorId);
            
        } else if ("rejected".equals(action)) {
            // 【若驳回（Rejected）】
            // 1. 更新企业认证状态为 rejected
            company.setAuthStatus("rejected");
            companyMapper.updateById(company);
            
            // 2. 一键锁定/保持锁定：更新下属 HR 账号 users.status = 'frozen'
            List<HrProfile> hrProfiles = hrProfileMapper.selectList(
                new LambdaQueryWrapper<HrProfile>()
                    .eq(HrProfile::getCompanyId, companyId)
            );
            
            if (!hrProfiles.isEmpty()) {
                List<Long> userIds = hrProfiles.stream()
                    .map(HrProfile::getUserId)
                    .collect(Collectors.toList());
                
                // 批量冻结 HR 账号
                for (Long userId : userIds) {
                    SysUser user = userMapper.selectById(userId);
                    if (user != null) {
                        user.setStatus("frozen");
                        userMapper.updateById(user);
                    }
                }
                
                log.info("企业审核驳回，联动冻结 {} 个HR账号，企业ID: {}", userIds.size(), companyId);
            }
            
            // 3. 流水留痕：向 audit_records 表插入一条新记录
            AuditRecord record = new AuditRecord();
            record.setTargetType("company");
            record.setTargetId(companyId);
            record.setAction("rejected");
            record.setReason(reason); // 记录驳回原因
            record.setAuditorId(auditorId);
            auditRecordMapper.insert(record);
            
            log.info("企业审核驳回，企业ID: {}, 审核人ID: {}, 驳回原因: {}", companyId, auditorId, reason);
            
        } else {
            throw new RuntimeException("无效的审核动作: " + action);
        }
    }
    
    @Override
    @Transactional(rollbackFor = Exception.class)
    public void blacklistCompany(Long companyId, String reason, Long operatorId) {
        // 1. 验证企业是否存在
        Company company = companyMapper.selectById(companyId);
        if (company == null) {
            throw new RuntimeException("企业不存在，ID: " + companyId);
        }
        
        // 2. 将企业认证状态强制变更为 rejected
        company.setAuthStatus("rejected");
        companyMapper.updateById(company);
        
        // 3. 联动将下属所有 HR 封号
        List<HrProfile> hrProfiles = hrProfileMapper.selectList(
            new LambdaQueryWrapper<HrProfile>()
                .eq(HrProfile::getCompanyId, companyId)
        );
        
        if (!hrProfiles.isEmpty()) {
            List<Long> userIds = hrProfiles.stream()
                .map(HrProfile::getUserId)
                .collect(Collectors.toList());
            
            for (Long userId : userIds) {
                SysUser user = userMapper.selectById(userId);
                if (user != null) {
                    user.setStatus("banned"); // 永久封禁
                    userMapper.updateById(user);
                }
            }
            
            log.warn("企业被拉黑下线，联动封禁 {} 个HR账号，企业ID: {}", userIds.size(), companyId);
        }
        
        // 4. 下架该企业发布的所有岗位（UPDATE jobs SET status = 'closed'）
        // 注意：这里需要 JobMapper，暂时留空，后续补充
        // jobMapper.update(null, new LambdaUpdateWrapper<Job>()
        //     .eq(Job::getCompanyId, companyId)
        //     .set(Job::getStatus, "closed"));
        
        // 5. 记录审核流水
        AuditRecord record = new AuditRecord();
        record.setTargetType("company");
        record.setTargetId(companyId);
        record.setAction("rejected");
        record.setReason(reason);
        record.setAuditorId(operatorId);
        auditRecordMapper.insert(record);
        
        log.warn("企业被强制拉黑下线，企业ID: {}, 操作人ID: {}, 原因: {}", companyId, operatorId, reason);
    }
    
    @Override
    @Transactional(rollbackFor = Exception.class)
    public void batchAuditCompany(gzu.org.zhihangmanager.controller.admin.dto.BatchCompanyAuditDTO batchAuditDTO, Long auditorId) {
        List<Long> companyIds = batchAuditDTO.getCompanyIds();
        String auditResult = batchAuditDTO.getAuditResult();
        String rejectReason = batchAuditDTO.getRejectReason();
        
        log.info("开始批量审核企业，数量: {}, 结果: {}, 操作人ID: {}", companyIds.size(), auditResult, auditorId);
        
        for (Long companyId : companyIds) {
            try {
                // 验证企业是否存在
                Company company = companyMapper.selectById(companyId);
                if (company == null) {
                    log.warn("企业不存在，跳过，ID: {}", companyId);
                    continue;
                }
                
                // 更新企业认证状态
                company.setAuthStatus(auditResult);
                companyMapper.updateById(company);
                
                // 如果通过审核，激活下属HR账号
                if ("approved".equals(auditResult)) {
                    List<HrProfile> hrProfiles = hrProfileMapper.selectList(
                        new LambdaQueryWrapper<HrProfile>()
                            .eq(HrProfile::getCompanyId, companyId)
                    );
                    
                    if (!hrProfiles.isEmpty()) {
                        for (HrProfile hrProfile : hrProfiles) {
                            SysUser user = userMapper.selectById(hrProfile.getUserId());
                            if (user != null && "pending".equals(user.getStatus())) {
                                user.setStatus("active");
                                userMapper.updateById(user);
                            }
                        }
                        log.info("企业审核通过，激活 {} 个HR账号，企业ID: {}", hrProfiles.size(), companyId);
                    }
                } else if ("rejected".equals(auditResult)) {
                    // 如果驳回，冻结下属HR账号
                    List<HrProfile> hrProfiles = hrProfileMapper.selectList(
                        new LambdaQueryWrapper<HrProfile>()
                            .eq(HrProfile::getCompanyId, companyId)
                    );
                    
                    if (!hrProfiles.isEmpty()) {
                        for (HrProfile hrProfile : hrProfiles) {
                            SysUser user = userMapper.selectById(hrProfile.getUserId());
                            if (user != null) {
                                user.setStatus("frozen");
                                userMapper.updateById(user);
                            }
                        }
                        log.info("企业审核驳回，冻结 {} 个HR账号，企业ID: {}", hrProfiles.size(), companyId);
                    }
                }
                
                // 记录审核流水
                AuditRecord record = new AuditRecord();
                record.setTargetType("company");
                record.setTargetId(companyId);
                record.setAction(auditResult);
                record.setReason("rejected".equals(auditResult) ? rejectReason : "批量审核通过");
                record.setAuditorId(auditorId);
                auditRecordMapper.insert(record);
                
            } catch (Exception e) {
                log.error("批量审核企业失败，企业ID: {}", companyId, e);
                // 继续处理下一个企业，不中断整个批量操作
            }
        }
        
        log.info("批量审核企业完成，成功处理: {} 个企业", companyIds.size());
    }
}
