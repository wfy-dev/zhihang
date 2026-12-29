package gzu.org.zhihangmanager.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.controller.admin.dto.EssenceDTO;
import gzu.org.zhihangmanager.controller.admin.dto.ExperienceQueryDTO;
import gzu.org.zhihangmanager.domain.InterviewExperience;
import gzu.org.zhihangmanager.mapper.InterviewExperienceMapper;
import gzu.org.zhihangmanager.service.ExperienceAuditService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;

/**
 * 面经审核服务实现类
 */
@Slf4j
@Service
@RequiredArgsConstructor
public class ExperienceAuditServiceImpl implements ExperienceAuditService {

    private final InterviewExperienceMapper experienceMapper;

    @Override
    public Page<InterviewExperience> getExperienceList(ExperienceQueryDTO queryDTO) {
        Page<InterviewExperience> page = new Page<>(queryDTO.getPageNum(), queryDTO.getPageSize());

        LambdaQueryWrapper<InterviewExperience> wrapper = new LambdaQueryWrapper<>();

        // 按审核状态筛选
        if (queryDTO.getStatus() != null && !queryDTO.getStatus().isEmpty()) {
            wrapper.eq(InterviewExperience::getStatus, queryDTO.getStatus());
        }

        // 按面试企业筛选
        if (queryDTO.getCompanyName() != null && !queryDTO.getCompanyName().isEmpty()) {
            wrapper.like(InterviewExperience::getCompanyName, queryDTO.getCompanyName());
        }

        // 按职位类别筛选
        if (queryDTO.getJobCategory() != null && !queryDTO.getJobCategory().isEmpty()) {
            wrapper.like(InterviewExperience::getJobCategory, queryDTO.getJobCategory());
        }

        // 按标题关键词搜索
        if (queryDTO.getKeyword() != null && !queryDTO.getKeyword().isEmpty()) {
            wrapper.like(InterviewExperience::getTitle, queryDTO.getKeyword());
        }

        // 按是否精华筛选
        if (queryDTO.getIsEssence() != null) {
            wrapper.eq(InterviewExperience::getIsEssence, queryDTO.getIsEssence());
        }

        // 排除已删除的
        wrapper.isNull(InterviewExperience::getDeletedAt);

        // 按创建时间倒序
        wrapper.orderByDesc(InterviewExperience::getCreatedAt);

        Page<InterviewExperience> result = experienceMapper.selectPage(page, wrapper);

        // TODO: 关联查询用户姓名
        result.getRecords().forEach(experience -> {
            // 这里可以关联 sys_user 表查询 userName
            experience.setUserName("用户" + experience.getUserId());
        });

        return result;
    }

    @Override
    public InterviewExperience getExperienceById(Long postId) {
        InterviewExperience experience = experienceMapper.selectById(postId);
        if (experience == null) {
            throw new IllegalArgumentException("面经不存在，ID: " + postId);
        }

        // TODO: 关联查询用户姓名
        experience.setUserName("用户" + experience.getUserId());

        return experience;
    }

    @Override
    @Transactional
    public void approveExperience(Long postId, Long operatorId) {
        InterviewExperience experience = experienceMapper.selectById(postId);
        if (experience == null) {
            throw new IllegalArgumentException("面经不存在，ID: " + postId);
        }

        if (!"pending".equals(experience.getStatus())) {
            throw new IllegalStateException("面经状态不是待审核，无法通过");
        }

        experience.setStatus("approved");
        experienceMapper.updateById(experience);

        log.info("面经审核通过，ID: {}, 操作人: {}", postId, operatorId);

        // TODO: 记录审核历史到 operation_logs 表
        // TODO: 发送站内通知给用户
    }

    @Override
    @Transactional
    public void rejectExperience(Long postId, String reason, Long operatorId) {
        InterviewExperience experience = experienceMapper.selectById(postId);
        if (experience == null) {
            throw new IllegalArgumentException("面经不存在，ID: " + postId);
        }

        if (!"pending".equals(experience.getStatus())) {
            throw new IllegalStateException("面经状态不是待审核，无法拒绝");
        }

        experience.setStatus("rejected");
        experienceMapper.updateById(experience);

        log.info("面经审核拒绝，ID: {}, 原因: {}, 操作人: {}", postId, reason, operatorId);

        // TODO: 记录审核历史到 operation_logs 表
        // TODO: 发送站内通知给用户，包含拒绝原因
    }

    @Override
    @Transactional
    public void deleteExperience(Long postId) {
        InterviewExperience experience = experienceMapper.selectById(postId);
        if (experience == null) {
            throw new IllegalArgumentException("面经不存在，ID: " + postId);
        }

        // 软删除：设置 deleted_at
        experience.setDeletedAt(LocalDateTime.now());
        experience.setStatus("offline");
        experienceMapper.updateById(experience);

        log.info("面经已下架，ID: {}", postId);

        // TODO: 记录操作日志
    }

    @Override
    @Transactional
    public void setEssence(Long postId, EssenceDTO dto, Long operatorId) {
        InterviewExperience experience = experienceMapper.selectById(postId);
        if (experience == null) {
            throw new IllegalArgumentException("面经不存在，ID: " + postId);
        }

        if (!"approved".equals(experience.getStatus())) {
            throw new IllegalStateException("只有通过的面经才能设置为精华");
        }

        experience.setIsEssence(true);
        experience.setRecommendReason(dto.getRecommendReason());

        // 计算过期时间
        if (dto.getDuration() != null && dto.getDuration() < 999) {
            experience.setEssenceExpireTime(LocalDateTime.now().plusDays(dto.getDuration()));
        } else {
            // 永久置顶
            experience.setEssenceExpireTime(null);
        }

        experienceMapper.updateById(experience);

        log.info("面经设置为精华置顶，ID: {}, 时长: {}天, 操作人: {}", postId, dto.getDuration(), operatorId);

        // TODO: 记录操作日志
    }

    @Override
    @Transactional
    public void cancelEssence(Long postId) {
        InterviewExperience experience = experienceMapper.selectById(postId);
        if (experience == null) {
            throw new IllegalArgumentException("面经不存在，ID: " + postId);
        }

        if (!Boolean.TRUE.equals(experience.getIsEssence())) {
            throw new IllegalStateException("面经不是精华状态");
        }

        experience.setIsEssence(false);
        experience.setEssenceExpireTime(null);
        experience.setRecommendReason(null);
        experienceMapper.updateById(experience);

        log.info("面经取消精华置顶，ID: {}", postId);

        // TODO: 记录操作日志
    }
}
