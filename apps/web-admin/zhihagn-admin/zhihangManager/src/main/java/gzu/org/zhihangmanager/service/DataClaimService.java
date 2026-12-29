package gzu.org.zhihangmanager.service;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.domain.DataClaimRecord;
import org.springframework.security.core.userdetails.UserDetails;

import java.util.Map;

/**
 * 数据认领服务接口
 */
public interface DataClaimService {
    
    /**
     * 获取待审核的认领申请列表（管理员）
     * @param pageNum 页码
     * @param pageSize 每页大小
     * @return 分页结果
     */
    Page<DataClaimRecord> getPendingClaims(Integer pageNum, Integer pageSize);
    
    /**
     * 获取已通过的认领申请列表（管理员）
     * @param pageNum 页码
     * @param pageSize 每页大小
     * @return 分页结果
     */
    Page<DataClaimRecord> getApprovedClaims(Integer pageNum, Integer pageSize);
    
    /**
     * 获取已拒绝的认领申请列表（管理员）
     * @param pageNum 页码
     * @param pageSize 每页大小
     * @return 分页结果
     */
    Page<DataClaimRecord> getRejectedClaims(Integer pageNum, Integer pageSize);
    
    /**
     * 审核认领申请（通过/拒绝）
     * @param claimId 认领记录ID
     * @param action 操作（approve/reject）
     * @param remark 审核备注
     * @param adminUser 当前管理员用户信息
     * @return 审核结果
     */
    Map<String, Object> reviewClaim(Long claimId, String action, String remark, UserDetails adminUser);
}
