package gzu.org.zhihangmanager.service;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.controller.admin.dto.ComplaintArbitrationDTO;
import gzu.org.zhihangmanager.controller.admin.dto.ComplaintQueryDTO;
import gzu.org.zhihangmanager.controller.admin.vo.ComplaintDetailVO;
import gzu.org.zhihangmanager.controller.admin.vo.ComplaintVO;

/**
 * 客诉仲裁服务接口
 */
public interface ComplaintArbitrationService {
    
    /**
     * 客诉工单分页大盘接口
     * 
     * @param queryDTO 查询参数
     * @return 分页的客诉工单数据
     */
    Page<ComplaintVO> getComplaintPage(ComplaintQueryDTO queryDTO);
    
    /**
     * 客诉证据链与对象详情获取接口
     * 
     * @param complaintId 客诉ID
     * @return 客诉详情与涉事对象实时信息
     */
    ComplaintDetailVO getComplaintDetail(Long complaintId);
    
    /**
     * 一键下发仲裁与多维惩戒接口（核心高危）
     * 
     * @param arbitrationDTO 仲裁参数
     * @param operatorId 当前管理员ID
     */
    void arbitrateComplaint(ComplaintArbitrationDTO arbitrationDTO, Long operatorId);
}
