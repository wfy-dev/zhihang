package gzu.org.zhihangmanager.service;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.controller.admin.dto.EssenceDTO;
import gzu.org.zhihangmanager.controller.admin.dto.ExperienceQueryDTO;
import gzu.org.zhihangmanager.domain.InterviewExperience;

/**
 * 面经审核服务接口
 */
public interface ExperienceAuditService {

    /**
     * 分页查询面经列表
     */
    Page<InterviewExperience> getExperienceList(ExperienceQueryDTO queryDTO);

    /**
     * 根据ID获取面经详情
     */
    InterviewExperience getExperienceById(Long postId);

    /**
     * 审核通过面经
     */
    void approveExperience(Long postId, Long operatorId);

    /**
     * 拒绝面经
     */
    void rejectExperience(Long postId, String reason, Long operatorId);

    /**
     * 下架/删除面经
     */
    void deleteExperience(Long postId);

    /**
     * 设置精华置顶
     */
    void setEssence(Long postId, EssenceDTO dto, Long operatorId);

    /**
     * 取消精华置顶
     */
    void cancelEssence(Long postId);
}
