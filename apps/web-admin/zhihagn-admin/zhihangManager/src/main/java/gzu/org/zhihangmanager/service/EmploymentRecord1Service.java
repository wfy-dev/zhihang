package gzu.org.zhihangmanager.service;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.domain.EmploymentRecord1;
import org.springframework.web.multipart.MultipartFile;

import java.util.Map;

/**
 * 就业人员基础台账服务接口
 */
public interface EmploymentRecord1Service {
    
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
     * @param keyword 搜索关键词（姓名/身份证/手机号）
     * @param labourForceFlag 劳动力状态筛选
     * @param employedFlag 就业状态筛选
     * @return 分页结果
     */
    Page<EmploymentRecord1> getPage(Integer pageNum, Integer pageSize, String keyword, 
                                    Integer labourForceFlag, Integer employedFlag);
    
    /**
     * 匹配系统用户（通过身份证或手机号关联user_id）
     * @return 匹配结果统计
     */
    Map<String, Object> matchUsers();
}
