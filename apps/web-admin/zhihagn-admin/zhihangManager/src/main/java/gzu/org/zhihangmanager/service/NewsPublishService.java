package gzu.org.zhihangmanager.service;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.controller.admin.dto.BatchPushDTO;
import gzu.org.zhihangmanager.controller.admin.dto.NewsDTO;
import gzu.org.zhihangmanager.controller.admin.dto.NewsQueryDTO;
import gzu.org.zhihangmanager.domain.SystemAnnouncement;

import java.util.List;

/**
 * 资讯发布服务接口
 */
public interface NewsPublishService {

    /**
     * 分页查询资讯列表
     */
    Page<SystemAnnouncement> getNewsList(NewsQueryDTO queryDTO);

    /**
     * 根据ID获取资讯详情
     */
    SystemAnnouncement getNewsById(Long announcementId);

    /**
     * 新增资讯（保存为草稿）
     */
    void addNews(NewsDTO dto, Long publisherId);

    /**
     * 更新资讯
     */
    void updateNews(Long announcementId, NewsDTO dto);

    /**
     * 删除资讯
     */
    void deleteNews(Long announcementId);

    /**
     * 立即发布资讯
     */
    void publishNews(Long announcementId, Long operatorId);

    /**
     * 定时发布资讯
     */
    void schedulePublish(Long announcementId, String publishTime, Long operatorId);

    /**
     * 下架资讯
     */
    void offlineNews(Long announcementId);

    /**
     * 批量推送至求职者仪表盘
     */
    void batchPushToSeekers(List<Long> ids);
}
