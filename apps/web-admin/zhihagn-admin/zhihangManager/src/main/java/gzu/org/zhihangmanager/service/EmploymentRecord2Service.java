package gzu.org.zhihangmanager.service;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.domain.EmploymentRecord2;
import org.springframework.web.multipart.MultipartFile;

import java.util.Map;

/**
 * 就业人员详细服务台账服务接口
 */
public interface EmploymentRecord2Service {
    
    /**
     * 导入CSV/Excel文件
     * @param file 上传的文件
     * @return 导入结果统计
     */
    Map<String, Object> importData(MultipartFile file);
    
    /**
     * 分页查询
     * @param pageNum 页码
     * @param pageSize 每页大小
     * @param keyword 搜索关键词（姓名/身份证/手机号/院校/专业）
     * @param djsyIs 是否登记失业筛选
     * @param urbanHardObtEmptIs 是否困难人员筛选
     * @return 分页结果
     */
    Page<EmploymentRecord2> getPage(Integer pageNum, Integer pageSize, String keyword,
                                    Integer djsyIs, Integer urbanHardObtEmptIs);
    
    /**
     * 匹配系统用户（通过身份证或手机号关联user_id）
     * @return 匹配结果统计
     */
    Map<String, Object> matchUsers();
}
