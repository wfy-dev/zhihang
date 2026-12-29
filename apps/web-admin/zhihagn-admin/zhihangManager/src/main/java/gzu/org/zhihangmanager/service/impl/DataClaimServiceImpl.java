package gzu.org.zhihangmanager.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.domain.DataClaimRecord;
import gzu.org.zhihangmanager.mapper.DataClaimRecordMapper;
import gzu.org.zhihangmanager.service.DataClaimService;
import lombok.RequiredArgsConstructor;
import org.springframework.security.core.userdetails.UserDetails;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;
import java.util.HashMap;
import java.util.Map;

/**
 * 数据认领服务实现类
 */
@Service
@RequiredArgsConstructor
public class DataClaimServiceImpl implements DataClaimService {

    private final DataClaimRecordMapper dataClaimMapper;

    @Override
    public Page<DataClaimRecord> getPendingClaims(Integer pageNum, Integer pageSize) {
        Page<DataClaimRecord> page = new Page<>(pageNum, pageSize);
        LambdaQueryWrapper<DataClaimRecord> wrapper = new LambdaQueryWrapper<>();
        wrapper.eq(DataClaimRecord::getStatus, "pending")
               .orderByDesc(DataClaimRecord::getCreatedAt);
        return dataClaimMapper.selectPage(page, wrapper);
    }

    @Override
    public Page<DataClaimRecord> getApprovedClaims(Integer pageNum, Integer pageSize) {
        Page<DataClaimRecord> page = new Page<>(pageNum, pageSize);
        LambdaQueryWrapper<DataClaimRecord> wrapper = new LambdaQueryWrapper<>();
        wrapper.eq(DataClaimRecord::getStatus, "approved")
               .orderByDesc(DataClaimRecord::getReviewedAt);
        return dataClaimMapper.selectPage(page, wrapper);
    }

    @Override
    public Page<DataClaimRecord> getRejectedClaims(Integer pageNum, Integer pageSize) {
        Page<DataClaimRecord> page = new Page<>(pageNum, pageSize);
        LambdaQueryWrapper<DataClaimRecord> wrapper = new LambdaQueryWrapper<>();
        wrapper.eq(DataClaimRecord::getStatus, "rejected")
               .orderByDesc(DataClaimRecord::getReviewedAt);
        return dataClaimMapper.selectPage(page, wrapper);
    }

    @Override
    @Transactional
    public Map<String, Object> reviewClaim(Long claimId, String action, String remark, UserDetails adminUser) {
        Map<String, Object> result = new HashMap<>();

        // 查询认领记录
        DataClaimRecord claim = dataClaimMapper.selectById(claimId);
        if (claim == null) {
            result.put("success", false);
            result.put("message", "认领记录不存在");
            return result;
        }

        // 验证状态
        if (!"pending".equals(claim.getStatus())) {
            result.put("success", false);
            result.put("message", "该申请已被处理，无法重复审核");
            return result;
        }

        // 更新审核信息
        claim.setReviewedAt(LocalDateTime.now());
        claim.setReviewRemark(remark);

        // 从adminUser中提取管理员ID（需要根据实际实现调整）
        // 这里假设UserDetails的username是用户ID
        try {
            Long adminId = Long.parseLong(adminUser.getUsername());
            claim.setReviewedBy(adminId);
        } catch (NumberFormatException e) {
            result.put("success", false);
            result.put("message", "获取管理员ID失败");
            return result;
        }

        // 根据操作更新状态
        if ("approve".equals(action)) {
            claim.setStatus("approved");
            // TODO: 这里可以添加关联外部数据到系统用户的逻辑
            result.put("message", "审核通过");
        } else if ("reject".equals(action)) {
            claim.setStatus("rejected");
            result.put("message", "已拒绝");
        } else {
            result.put("success", false);
            result.put("message", "无效的操作类型");
            return result;
        }

        // 保存更新
        int updateCount = dataClaimMapper.updateById(claim);
        if (updateCount > 0) {
            result.put("success", true);
        } else {
            result.put("success", false);
            result.put("message", "审核失败，请稍后重试");
        }

        return result;
    }
}
