package gzu.org.zhihangmanager.service;

import gzu.org.zhihangmanager.domain.FilterTemplate;

import java.util.List;

/**
 * 筛选模板服务接口
 */
public interface FilterTemplateService {
    
    /**
     * 保存筛选模板
     */
    Long saveTemplate(FilterTemplate template);
    
    /**
     * 更新筛选模板
     */
    void updateTemplate(FilterTemplate template);
    
    /**
     * 删除筛选模板
     */
    void deleteTemplate(Long id);
    
    /**
     * 获取用户的筛选模板列表
     */
    List<FilterTemplate> getUserTemplates(Long userId, String dataSource);
    
    /**
     * 获取模板详情
     */
    FilterTemplate getTemplateById(Long id);
    
    /**
     * 设置默认模板
     */
    void setDefaultTemplate(Long userId, String dataSource, Long templateId);
    
    /**
     * 增加使用次数
     */
    void incrementUsageCount(Long id);
}
