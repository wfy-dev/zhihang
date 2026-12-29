package gzu.org.zhihangmanager.service;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.controller.admin.dto.JobBanDTO;
import gzu.org.zhihangmanager.controller.admin.dto.JobRegulateQueryDTO;
import gzu.org.zhihangmanager.controller.admin.vo.JobBanHistoryVO;
import gzu.org.zhihangmanager.controller.admin.vo.JobRegulateVO;

import java.util.List;

/**
 * 岗位监管服务接口
 */
public interface JobRegulateService {
    
    /**
     * 岗位监管大盘多条件分页检索
     * 
     * @param queryDTO 查询参数
     * @return 分页的岗位监管数据
     */
    Page<JobRegulateVO> getJobRegulatePage(JobRegulateQueryDTO queryDTO);

    /**
     * 审核通过岗位
     *
     * @param jobId 岗位ID
     * @param operatorId 操作人ID
     */
    void approveJob(Long jobId, Long operatorId);

    /**
     * 审核驳回岗位
     *
     * @param jobId 岗位ID
     * @param reason 驳回原因
     * @param operatorId 操作人ID
     */
    void rejectJob(Long jobId, String reason, Long operatorId);

    /**
     * 岗位违规下架与一键信令联动通知（核心风控高危接口）
     * 
     * @param banDTO 下架参数
     * @param operatorId 操作人ID
     */
    void banJob(JobBanDTO banDTO, Long operatorId);
    
    /**
     * 下架处罚历史流水查看
     * 
     * @param jobId 岗位ID
     * @return 下架处罚历史记录列表
     */
    List<JobBanHistoryVO> getJobBanHistory(Long jobId);
}
