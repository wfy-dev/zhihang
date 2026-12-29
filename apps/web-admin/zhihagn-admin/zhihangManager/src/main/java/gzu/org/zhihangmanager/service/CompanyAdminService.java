package gzu.org.zhihangmanager.service;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.controller.admin.dto.BatchCompanyAuditDTO;
import gzu.org.zhihangmanager.controller.admin.dto.CompanyAuditDTO;
import gzu.org.zhihangmanager.controller.admin.dto.CompanyQueryDTO;
import gzu.org.zhihangmanager.controller.admin.vo.CompanyDetailVO;
import gzu.org.zhihangmanager.domain.Company;

import java.util.List;

/**
 * 企业资质审核管理服务接口
 */
public interface CompanyAdminService {
    
    /**
     * 【接口一】待认证/已认证企业多条件分页列表
     * @param queryDTO 查询条件（包含分页参数）
     * @return 分页结果，按 created_at DESC 排序
     */
    Page<Company> getCompanyList(CompanyQueryDTO queryDTO);
    
    /**
     * 根据ID列表获取企业列表（用于导出）
     * @param companyIds 企业ID列表
     * @return 企业列表
     */
    List<Company> getCompaniesByIds(List<Long> companyIds);
    
    /**
     * 【接口二】企业入驻资质深度详情与HR关联信息
     * @param companyId 企业ID
     * @return 企业详情，包含HR信息和审核历史
     */
    CompanyDetailVO getCompanyDetail(Long companyId);
    
    /**
     * 【接口三】企业资质审核一键联动变更（通过/驳回）
     * @param auditDTO 审核请求（包含动作和原因）
     * @param auditorId 审核人ID（从SecurityContext获取）
     */
    void auditCompany(CompanyAuditDTO auditDTO, Long auditorId);
    
    /**
     * 【接口三补充】批量企业资质审核
     * @param batchAuditDTO 批量审核请求
     * @param auditorId 审核人ID（从SecurityContext获取）
     */
    void batchAuditCompany(BatchCompanyAuditDTO batchAuditDTO, Long auditorId);
    
    /**
     * 【接口四】企业资质重新审核/拉黑下线控制
     * @param companyId 企业ID
     * @param reason 下架/拉黑原因
     * @param operatorId 操作人ID（从SecurityContext获取）
     */
    void blacklistCompany(Long companyId, String reason, Long operatorId);
}
