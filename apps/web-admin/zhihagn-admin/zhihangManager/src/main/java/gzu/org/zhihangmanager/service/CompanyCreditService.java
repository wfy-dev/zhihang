package gzu.org.zhihangmanager.service;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.controller.admin.dto.CompanyCreditAdjustDTO;
import gzu.org.zhihangmanager.controller.admin.dto.CompanyCreditQueryDTO;
import gzu.org.zhihangmanager.controller.admin.vo.CompanyCreditRankVO;
import gzu.org.zhihangmanager.controller.admin.vo.CreditChangeItemVO;

import java.util.List;

/**
 * 企业信用管理服务接口
 */
public interface CompanyCreditService {
    
    /**
     * 企业信用评级大盘多条件分页排行
     * 
     * @param queryDTO 查询参数
     * @return 分页的企业信用排行数据
     */
    Page<CompanyCreditRankVO> getCompanyCreditRanking(CompanyCreditQueryDTO queryDTO);
    
    /**
     * 获取企业信用扣分历史与违规明细流
     * 
     * @param companyId 企业ID
     * @return 信用变更流水列表（按时间倒序）
     */
    List<CreditChangeItemVO> getCreditChangeHistory(Long companyId);
    
    /**
     * 企业信用评级人工高精干预（手动加分/减分）
     * 
     * @param adjustDTO 调整参数
     * @param operatorId 操作人ID
     */
    void adjustCompanyCredit(CompanyCreditAdjustDTO adjustDTO, Long operatorId);
}
