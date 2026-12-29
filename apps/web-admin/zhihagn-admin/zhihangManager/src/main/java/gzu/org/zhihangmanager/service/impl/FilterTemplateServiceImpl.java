package gzu.org.zhihangmanager.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import gzu.org.zhihangmanager.domain.FilterTemplate;
import gzu.org.zhihangmanager.mapper.FilterTemplateMapper;
import gzu.org.zhihangmanager.service.FilterTemplateService;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;

/**
 * 筛选模板服务实现
 */
@Service
@RequiredArgsConstructor
public class FilterTemplateServiceImpl implements FilterTemplateService {

    private final FilterTemplateMapper filterTemplateMapper;

    @Override
    @Transactional
    public Long saveTemplate(FilterTemplate template) {
        // 如果设置为默认模板，先取消其他默认模板
        if (Boolean.TRUE.equals(template.getIsDefault())) {
            cancelOtherDefaults(template.getCreatedBy(), template.getDataSource());
        }
        
        // 初始化使用次数
        if (template.getUsageCount() == null) {
            template.setUsageCount(0);
        }
        
        filterTemplateMapper.insert(template);
        return template.getId();
    }

    @Override
    @Transactional
    public void updateTemplate(FilterTemplate template) {
        // 如果设置为默认模板，先取消其他默认模板
        if (Boolean.TRUE.equals(template.getIsDefault())) {
            cancelOtherDefaults(template.getCreatedBy(), template.getDataSource());
        }
        
        filterTemplateMapper.updateById(template);
    }

    @Override
    @Transactional
    public void deleteTemplate(Long id) {
        filterTemplateMapper.deleteById(id);
    }

    @Override
    public List<FilterTemplate> getUserTemplates(Long userId, String dataSource) {
        LambdaQueryWrapper<FilterTemplate> wrapper = new LambdaQueryWrapper<>();
        wrapper.eq(FilterTemplate::getCreatedBy, userId)
               .eq(dataSource != null, FilterTemplate::getDataSource, dataSource)
               .orderByDesc(FilterTemplate::getIsDefault)
               .orderByDesc(FilterTemplate::getUpdatedAt);
        return filterTemplateMapper.selectList(wrapper);
    }

    @Override
    public FilterTemplate getTemplateById(Long id) {
        return filterTemplateMapper.selectById(id);
    }

    @Override
    @Transactional
    public void setDefaultTemplate(Long userId, String dataSource, Long templateId) {
        // 先取消该用户该数据源的所有默认模板
        cancelOtherDefaults(userId, dataSource);
        
        // 设置新的默认模板
        FilterTemplate template = new FilterTemplate();
        template.setId(templateId);
        template.setIsDefault(true);
        filterTemplateMapper.updateById(template);
    }

    @Override
    @Transactional
    public void incrementUsageCount(Long id) {
        FilterTemplate template = filterTemplateMapper.selectById(id);
        if (template != null) {
            template.setUsageCount(template.getUsageCount() + 1);
            filterTemplateMapper.updateById(template);
        }
    }

    /**
     * 取消其他默认模板
     */
    private void cancelOtherDefaults(Long userId, String dataSource) {
        LambdaQueryWrapper<FilterTemplate> wrapper = new LambdaQueryWrapper<>();
        wrapper.eq(FilterTemplate::getCreatedBy, userId)
               .eq(FilterTemplate::getDataSource, dataSource)
               .eq(FilterTemplate::getIsDefault, true);
        
        List<FilterTemplate> defaultTemplates = filterTemplateMapper.selectList(wrapper);
        for (FilterTemplate template : defaultTemplates) {
            template.setIsDefault(false);
            filterTemplateMapper.updateById(template);
        }
    }
}
