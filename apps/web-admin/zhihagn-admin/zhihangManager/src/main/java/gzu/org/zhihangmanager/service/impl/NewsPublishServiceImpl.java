package gzu.org.zhihangmanager.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.controller.admin.dto.BatchPushDTO;
import gzu.org.zhihangmanager.controller.admin.dto.NewsDTO;
import gzu.org.zhihangmanager.controller.admin.dto.NewsQueryDTO;
import gzu.org.zhihangmanager.domain.SystemAnnouncement;
import gzu.org.zhihangmanager.mapper.SystemAnnouncementMapper;
import gzu.org.zhihangmanager.service.NewsPublishService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.List;

/**
 * 资讯发布服务实现类
 */
@Slf4j
@Service
@RequiredArgsConstructor
public class NewsPublishServiceImpl implements NewsPublishService {

    private final SystemAnnouncementMapper announcementMapper;

    private static final DateTimeFormatter FORMATTER = DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss");

    @Override
    public Page<SystemAnnouncement> getNewsList(NewsQueryDTO queryDTO) {
        Page<SystemAnnouncement> page = new Page<>(queryDTO.getPageNum(), queryDTO.getPageSize());

        LambdaQueryWrapper<SystemAnnouncement> wrapper = new LambdaQueryWrapper<>();

        // 按分类筛选
        if (queryDTO.getCategory() != null && !queryDTO.getCategory().isEmpty()) {
            wrapper.eq(SystemAnnouncement::getCategory, queryDTO.getCategory());
        }

        // 按状态筛选
        if (queryDTO.getStatus() != null && !queryDTO.getStatus().isEmpty()) {
            wrapper.eq(SystemAnnouncement::getStatus, queryDTO.getStatus());
        }

        // 按标题关键词搜索
        if (queryDTO.getKeyword() != null && !queryDTO.getKeyword().isEmpty()) {
            wrapper.like(SystemAnnouncement::getTitle, queryDTO.getKeyword());
        }

        // 按创建时间倒序
        wrapper.orderByDesc(SystemAnnouncement::getCreatedAt);

        Page<SystemAnnouncement> result = announcementMapper.selectPage(page, wrapper);

        // TODO: 关联查询发布者姓名
        result.getRecords().forEach(news -> {
            news.setPublisherName("管理员" + news.getPublisherId());
        });

        return result;
    }

    @Override
    public SystemAnnouncement getNewsById(Long announcementId) {
        SystemAnnouncement announcement = announcementMapper.selectById(announcementId);
        if (announcement == null) {
            throw new IllegalArgumentException("资讯不存在，ID: " + announcementId);
        }

        // TODO: 关联查询发布者姓名
        announcement.setPublisherName("管理员" + announcement.getPublisherId());

        return announcement;
    }

    @Override
    public void addNews(NewsDTO dto, Long publisherId) {
        SystemAnnouncement announcement = new SystemAnnouncement();
        announcement.setTitle(dto.getTitle());
        announcement.setCategory(dto.getCategory());
        announcement.setTargetRole(dto.getTargetRole() != null ? dto.getTargetRole() : "all");
        announcement.setContent(dto.getContent());
        announcement.setSummary(dto.getSummary());
        announcement.setStatus("draft"); // 新增时默认为草稿
        announcement.setPublisherId(publisherId);

        announcementMapper.insert(announcement);
        log.info("新增资讯成功，ID: {}, 发布者: {}", announcement.getAnnouncementId(), publisherId);
    }

    @Override
    public void updateNews(Long announcementId, NewsDTO dto) {
        SystemAnnouncement announcement = announcementMapper.selectById(announcementId);
        if (announcement == null) {
            throw new IllegalArgumentException("资讯不存在，ID: " + announcementId);
        }

        // 已发布的资讯不能直接编辑，需要先下架
        if ("published".equals(announcement.getStatus())) {
            throw new IllegalStateException("已发布的资讯不能直接编辑，请先下架");
        }

        announcement.setTitle(dto.getTitle());
        announcement.setCategory(dto.getCategory());
        announcement.setTargetRole(dto.getTargetRole() != null ? dto.getTargetRole() : "all");
        announcement.setContent(dto.getContent());
        announcement.setSummary(dto.getSummary());

        announcementMapper.updateById(announcement);
        log.info("更新资讯成功，ID: {}", announcementId);
    }

    @Override
    @Transactional
    public void deleteNews(Long announcementId) {
        SystemAnnouncement announcement = announcementMapper.selectById(announcementId);
        if (announcement == null) {
            throw new IllegalArgumentException("资讯不存在，ID: " + announcementId);
        }

        announcementMapper.deleteById(announcementId);
        log.info("删除资讯成功，ID: {}", announcementId);
    }

    @Override
    @Transactional
    public void publishNews(Long announcementId, Long operatorId) {
        SystemAnnouncement announcement = announcementMapper.selectById(announcementId);
        if (announcement == null) {
            throw new IllegalArgumentException("资讯不存在，ID: " + announcementId);
        }

        if (!"draft".equals(announcement.getStatus()) && !"scheduled".equals(announcement.getStatus())) {
            throw new IllegalStateException("只有草稿或待发布状态的资讯才能发布");
        }

        announcement.setStatus("published");
        announcement.setPublishTime(LocalDateTime.now());
        announcementMapper.updateById(announcement);

        log.info("资讯发布成功，ID: {}, 操作人: {}", announcementId, operatorId);

        // TODO: 推送至目标用户的仪表盘首页
        pushToTargetUsers(announcement);
    }

    @Override
    @Transactional
    public void schedulePublish(Long announcementId, String publishTime, Long operatorId) {
        SystemAnnouncement announcement = announcementMapper.selectById(announcementId);
        if (announcement == null) {
            throw new IllegalArgumentException("资讯不存在，ID: " + announcementId);
        }

        if (!"draft".equals(announcement.getStatus())) {
            throw new IllegalStateException("只有草稿状态的资讯才能设置定时发布");
        }

        // 解析发布时间
        LocalDateTime scheduledTime = LocalDateTime.parse(publishTime, FORMATTER);
        if (scheduledTime.isBefore(LocalDateTime.now())) {
            throw new IllegalArgumentException("发布时间必须是未来时间");
        }

        announcement.setStatus("scheduled");
        announcement.setPublishTime(scheduledTime);
        announcementMapper.updateById(announcement);

        log.info("资讯定时发布设置成功，ID: {}, 发布时间: {}, 操作人: {}", announcementId, publishTime, operatorId);

        // TODO: 创建定时任务，在指定时间自动发布
    }

    @Override
    @Transactional
    public void offlineNews(Long announcementId) {
        SystemAnnouncement announcement = announcementMapper.selectById(announcementId);
        if (announcement == null) {
            throw new IllegalArgumentException("资讯不存在，ID: " + announcementId);
        }

        if (!"published".equals(announcement.getStatus())) {
            throw new IllegalStateException("只有已发布的资讯才能下架");
        }

        announcement.setStatus("offline");
        announcementMapper.updateById(announcement);

        log.info("资讯下架成功，ID: {}", announcementId);
    }

    @Override
    @Transactional
    public void batchPushToSeekers(List<Long> ids) {
        if (ids == null || ids.isEmpty()) {
            throw new IllegalArgumentException("资讯ID列表不能为空");
        }

        for (Long id : ids) {
            SystemAnnouncement announcement = announcementMapper.selectById(id);
            if (announcement != null && "published".equals(announcement.getStatus())) {
                // 推送到求职者仪表盘
                pushToSeekers(announcement);
                log.info("资讯已推送至求职者，ID: {}", id);
            }
        }
    }

    /**
     * 推送至目标用户
     */
    private void pushToTargetUsers(SystemAnnouncement announcement) {
        // TODO: 根据 targetRole 推送给对应用户
        String targetRole = announcement.getTargetRole();
        if ("all".equals(targetRole) || "seeker".equals(targetRole)) {
            pushToSeekers(announcement);
        }
        if ("all".equals(targetRole) || "company".equals(targetRole)) {
            pushToCompanies(announcement);
        }
    }

    /**
     * 推送至求职者仪表盘
     */
    private void pushToSeekers(SystemAnnouncement announcement) {
        // TODO: 实现推送逻辑
        // 1. 查询所有活跃的求职者
        // 2. 在 user_notifications 表中插入通知记录
        // 3. 或通过 WebSocket 实时推送
        log.debug("推送资讯至求职者，ID: {}", announcement.getAnnouncementId());
    }

    /**
     * 推送至企业HR仪表盘
     */
    private void pushToCompanies(SystemAnnouncement announcement) {
        // TODO: 实现推送逻辑
        log.debug("推送资讯至企业HR，ID: {}", announcement.getAnnouncementId());
    }
}
