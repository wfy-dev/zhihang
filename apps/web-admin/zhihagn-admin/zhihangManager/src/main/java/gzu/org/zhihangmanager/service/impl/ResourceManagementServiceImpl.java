package gzu.org.zhihangmanager.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.ObjectMapper;
import gzu.org.zhihangmanager.controller.admin.dto.AssignMicroCourseDTO;
import gzu.org.zhihangmanager.controller.admin.dto.ResourceDTO;
import gzu.org.zhihangmanager.controller.admin.dto.ResourceQueryDTO;
import gzu.org.zhihangmanager.controller.admin.vo.StudentWeaknessVO;
import gzu.org.zhihangmanager.domain.LearningResource;
import gzu.org.zhihangmanager.mapper.LearningResourceMapper;
import gzu.org.zhihangmanager.service.ResourceManagementService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.*;
import java.util.stream.Collectors;

/**
 * 微课资源管理服务实现类
 */
@Slf4j
@Service
@RequiredArgsConstructor
public class ResourceManagementServiceImpl implements ResourceManagementService {

    private final LearningResourceMapper resourceMapper;
    private final ObjectMapper objectMapper = new ObjectMapper();

    @Override
    public Page<LearningResource> getResourceList(ResourceQueryDTO queryDTO) {
        Page<LearningResource> page = new Page<>(queryDTO.getPageNum(), queryDTO.getPageSize());

        LambdaQueryWrapper<LearningResource> wrapper = new LambdaQueryWrapper<>();

        // 按类型筛选
        if (queryDTO.getType() != null && !queryDTO.getType().isEmpty()) {
            wrapper.eq(LearningResource::getType, queryDTO.getType());
        }

        // 按难度筛选
        if (queryDTO.getDifficulty() != null && !queryDTO.getDifficulty().isEmpty()) {
            wrapper.eq(LearningResource::getDifficulty, queryDTO.getDifficulty());
        }

        // 按关键词搜索标题
        if (queryDTO.getKeyword() != null && !queryDTO.getKeyword().isEmpty()) {
            wrapper.like(LearningResource::getTitle, queryDTO.getKeyword());
        }

        // 按创建时间倒序
        wrapper.orderByDesc(LearningResource::getCreatedAt);

        Page<LearningResource> result = resourceMapper.selectPage(page, wrapper);

        return result;
    }

    @Override
    public LearningResource getResourceById(Long resourceId) {
        LearningResource resource = resourceMapper.selectById(resourceId);
        if (resource == null) {
            throw new IllegalArgumentException("资源不存在，ID: " + resourceId);
        }
        return resource;
    }

    @Override
    public void addResource(ResourceDTO dto) {
        LearningResource resource = new LearningResource();
        resource.setTitle(dto.getTitle());
        resource.setType(dto.getType());
        resource.setDifficulty(dto.getDifficulty() != null ? dto.getDifficulty() : "beginner");
        resource.setUrl(dto.getUrl());
        resource.setDurationMinutes(dto.getDurationMinutes() != null ? dto.getDurationMinutes() : 30);
        resource.setDescription(dto.getDescription());
        resource.setViewCount(0);

        if (dto.getTags() != null) {
            try {
                List<String> tagsList = objectMapper.convertValue(dto.getTags(), new TypeReference<List<String>>() {});
                resource.setTags(tagsList);
            } catch (IllegalArgumentException e) {
                throw new RuntimeException("Failed to parse tags", e);
            }
        }

        resourceMapper.insert(resource);
        log.info("新增资源成功，ID: {}", resource.getResourceId());
    }

    @Override
    public void updateResource(Long resourceId, ResourceDTO dto) {
        LearningResource resource = resourceMapper.selectById(resourceId);
        if (resource == null) {
            throw new IllegalArgumentException("资源不存在，ID: " + resourceId);
        }

        resource.setTitle(dto.getTitle());
        resource.setType(dto.getType());
        resource.setDifficulty(dto.getDifficulty() != null ? dto.getDifficulty() : "beginner");
        resource.setUrl(dto.getUrl());
        resource.setDurationMinutes(dto.getDurationMinutes() != null ? dto.getDurationMinutes() : 30);
        resource.setDescription(dto.getDescription());

        if (dto.getTags() != null) {
            try {
                List<String> tagsList = objectMapper.convertValue(dto.getTags(), new TypeReference<List<String>>() {});
                resource.setTags(tagsList);
            } catch (IllegalArgumentException e) {
                throw new RuntimeException("Failed to parse tags", e);
            }
        }

        resourceMapper.updateById(resource);
        log.info("更新资源成功，ID: {}", resourceId);
    }

    @Override
    @Transactional
    public void deleteResource(Long resourceId) {
        LearningResource resource = resourceMapper.selectById(resourceId);
        if (resource == null) {
            throw new IllegalArgumentException("资源不存在，ID: " + resourceId);
        }

        resourceMapper.deleteById(resourceId);
        log.info("删除资源成功，ID: {}", resourceId);
    }

    @Override
    public List<StudentWeaknessVO> getStudentWeakness() {
        // TODO: 这里应该从数据库查询真实的学生能力软肋数据
        // 目前返回 Mock 数据用于演示

        List<StudentWeaknessVO> weaknessList = new ArrayList<>();

        // 示例数据1：贵州大学计算机系
        StudentWeaknessVO group1 = new StudentWeaknessVO();
        group1.setId(1L);
        group1.setUniversityName("贵州大学");
        group1.setDepartment("计算机科学与技术");
        group1.setStudentCount(156);
        group1.setReportTime("2026-05-20 14:30:00");

        List<StudentWeaknessVO.WeaknessItem> weaknesses1 = new ArrayList<>();
        StudentWeaknessVO.WeaknessItem item1 = new StudentWeaknessVO.WeaknessItem();
        item1.setSkill("项目经验");
        item1.setWeaknessScore(78.5);
        weaknesses1.add(item1);

        StudentWeaknessVO.WeaknessItem item2 = new StudentWeaknessVO.WeaknessItem();
        item2.setSkill("算法能力");
        item2.setWeaknessScore(65.2);
        weaknesses1.add(item2);

        StudentWeaknessVO.WeaknessItem item3 = new StudentWeaknessVO.WeaknessItem();
        item3.setSkill("系统设计");
        item3.setWeaknessScore(58.9);
        weaknesses1.add(item3);

        group1.setWeaknesses(weaknesses1);
        weaknessList.add(group1);

        // 示例数据2：四川大学软件学院
        StudentWeaknessVO group2 = new StudentWeaknessVO();
        group2.setId(2L);
        group2.setUniversityName("四川大学");
        group2.setDepartment("软件工程");
        group2.setStudentCount(203);
        group2.setReportTime("2026-05-22 10:15:00");

        List<StudentWeaknessVO.WeaknessItem> weaknesses2 = new ArrayList<>();
        StudentWeaknessVO.WeaknessItem item4 = new StudentWeaknessVO.WeaknessItem();
        item4.setSkill("前端框架");
        item4.setWeaknessScore(72.3);
        weaknesses2.add(item4);

        StudentWeaknessVO.WeaknessItem item5 = new StudentWeaknessVO.WeaknessItem();
        item5.setSkill("数据库优化");
        item5.setWeaknessScore(61.8);
        weaknesses2.add(item5);

        group2.setWeaknesses(weaknesses2);
        weaknessList.add(group2);

        // 示例数据3：电子科技大学
        StudentWeaknessVO group3 = new StudentWeaknessVO();
        group3.setId(3L);
        group3.setUniversityName("电子科技大学");
        group3.setDepartment("信息与通信工程");
        group3.setStudentCount(128);
        group3.setReportTime("2026-05-23 16:45:00");

        List<StudentWeaknessVO.WeaknessItem> weaknesses3 = new ArrayList<>();
        StudentWeaknessVO.WeaknessItem item6 = new StudentWeaknessVO.WeaknessItem();
        item6.setSkill("面试技巧");
        item6.setWeaknessScore(69.5);
        weaknesses3.add(item6);

        StudentWeaknessVO.WeaknessItem item7 = new StudentWeaknessVO.WeaknessItem();
        item7.setSkill("简历优化");
        item7.setWeaknessScore(55.7);
        weaknesses3.add(item7);

        group3.setWeaknesses(weaknesses3);
        weaknessList.add(group3);

        log.info("获取学生能力软肋数据成功，共 {} 个群体", weaknessList.size());
        return weaknessList;
    }

    @Override
    @Transactional
    public void assignMicroCourses(AssignMicroCourseDTO dto, Long operatorId) {
        // TODO: 实现批量分配逻辑
        // 1. 遍历所有选中的学生群体
        // 2. 对于每个群体，查询该群体下的所有学生
        // 3. 为每个学生创建学习任务记录（在 user_learning_tasks 表中）
        // 4. 发送站内通知告知学生有新任务

        log.info("开始批量分配微课任务");
        log.info("资源IDs: {}", dto.getResourceIds());
        log.info("群体IDs: {}", dto.getGroupIds());
        log.info("截止时间: {}", dto.getDeadline());
        log.info("操作人: {}", operatorId);

        // 模拟分配逻辑
        int totalStudents = 0;
        for (Long groupId : dto.getGroupIds()) {
            // TODO: 根据 groupId 查询该群体下的学生数量
            // 这里假设每个群体有 100 名学生
            int studentCount = 100;
            totalStudents += studentCount;

            for (Long resourceId : dto.getResourceIds()) {
                // TODO: 为每个学生创建学习任务记录
                // INSERT INTO user_learning_tasks (user_id, resource_id, deadline, status)
                // VALUES (studentId, resourceId, deadline, 'pending')
                log.debug("为群体 {} 分配资源 {}", groupId, resourceId);
            }
        }

        log.info("批量分配完成，共影响 {} 名学生，分配 {} 个资源", totalStudents, dto.getResourceIds().size());

        // TODO: 发送站内通知
        // sendNotificationToStudents(studentIds, "您有新的微课学习任务");
    }

    @Override
    public List<String> getAllTags() {
        // TODO: 从数据库中获取所有唯一的标签
        // 目前返回预定义的常用标签
        return Arrays.asList(
            "Java", "Python", "JavaScript", "Vue.js", "React", "Node.js",
            "数据结构", "算法", "数据库", "操作系统", "计算机网络",
            "项目经验", "面试技巧", "简历优化", "沟通能力", "团队协作"
        );
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public void batchUpdateSortOrder(List<Long> resourceIds, Long operatorId) {
        log.info("批量更新资源推荐顺序，资源数量: {}, 操作人ID: {}", resourceIds.size(), operatorId);
        
        if (resourceIds == null || resourceIds.isEmpty()) {
            throw new IllegalArgumentException("资源ID列表不能为空");
        }
        
        // 遍历资源ID列表，按顺序设置sort_order（从0开始）
        for (int i = 0; i < resourceIds.size(); i++) {
            Long resourceId = resourceIds.get(i);
            Integer sortOrder = i;
            
            LearningResource resource = resourceMapper.selectById(resourceId);
            if (resource != null) {
                resource.setSortOrder(sortOrder);
                resourceMapper.updateById(resource);
                log.debug("更新资源 {} 的排序为 {}", resourceId, sortOrder);
            } else {
                log.warn("资源不存在，跳过，resourceId: {}", resourceId);
            }
        }
        
        log.info("批量更新资源推荐顺序完成");
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public void updateResourceSortOrder(Long resourceId, Integer sortOrder, Long operatorId) {
        log.info("更新单个资源推荐顺序，resourceId: {}, sortOrder: {}, 操作人ID: {}", 
                 resourceId, sortOrder, operatorId);
        
        LearningResource resource = resourceMapper.selectById(resourceId);
        if (resource == null) {
            throw new IllegalArgumentException("资源不存在，ID: " + resourceId);
        }
        
        resource.setSortOrder(sortOrder);
        resourceMapper.updateById(resource);
        
        log.info("资源推荐顺序更新成功");
    }
}
