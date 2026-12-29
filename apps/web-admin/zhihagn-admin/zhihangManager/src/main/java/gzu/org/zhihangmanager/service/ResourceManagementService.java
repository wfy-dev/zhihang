package gzu.org.zhihangmanager.service;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.controller.admin.dto.AssignMicroCourseDTO;
import gzu.org.zhihangmanager.controller.admin.dto.ResourceDTO;
import gzu.org.zhihangmanager.controller.admin.dto.ResourceQueryDTO;
import gzu.org.zhihangmanager.controller.admin.vo.StudentWeaknessVO;
import gzu.org.zhihangmanager.domain.LearningResource;

import java.util.List;

/**
 * 微课资源管理服务接口
 */
public interface ResourceManagementService {

    /**
     * 分页查询资源列表
     */
    Page<LearningResource> getResourceList(ResourceQueryDTO queryDTO);

    /**
     * 根据ID获取资源详情
     */
    LearningResource getResourceById(Long resourceId);

    /**
     * 新增资源
     */
    void addResource(ResourceDTO dto);

    /**
     * 更新资源
     */
    void updateResource(Long resourceId, ResourceDTO dto);

    /**
     * 删除资源
     */
    void deleteResource(Long resourceId);

    /**
     * 获取学生能力软肋分析（按高校/专业分组）
     */
    List<StudentWeaknessVO> getStudentWeakness();

    /**
     * 批量分配微课任务至学生
     */
    void assignMicroCourses(AssignMicroCourseDTO dto, Long operatorId);

    /**
     * 获取所有标签列表
     */
    List<String> getAllTags();

    /**
     * 批量更新资源推荐顺序
     * @param resourceIds 按新顺序排列的资源ID列表
     * @param operatorId 操作人ID
     */
    void batchUpdateSortOrder(List<Long> resourceIds, Long operatorId);

    /**
     * 更新单个资源的推荐顺序
     * @param resourceId 资源ID
     * @param sortOrder 新的排序值
     * @param operatorId 操作人ID
     */
    void updateResourceSortOrder(Long resourceId, Integer sortOrder, Long operatorId);
}
