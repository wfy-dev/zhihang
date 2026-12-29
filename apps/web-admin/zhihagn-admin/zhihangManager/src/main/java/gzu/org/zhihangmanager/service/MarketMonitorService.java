package gzu.org.zhihangmanager.service;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.controller.admin.dto.AlertQueryDTO;
import gzu.org.zhihangmanager.controller.admin.dto.AlertResolveDTO;
import gzu.org.zhihangmanager.controller.admin.dto.BlockUserDTO;
import gzu.org.zhihangmanager.controller.admin.vo.AlertVO;

import java.util.Map;

/**
 * 市场监控 / 风控服务接口
 * 
 * 包含：
 * 1. 预警大盘实时轮询
 * 2. 一键断流封杀（封号 + 踢下线 + 状态闭环 + 审计留痕）
 * 3. 误报解除 / 忽略预警
 */
public interface MarketMonitorService {

    /**
     * 【接口一】预警大盘实时轮询
     * 
     * 按 created_at 倒序分页返回 alerts 数据，
     * 支持按 level、source、status 筛选。
     * 
     * @param queryDTO 查询参数（分页 + 筛选条件）
     * @return 分页的预警 VO 列表
     */
    Page<AlertVO> getAlertList(AlertQueryDTO queryDTO);

    /**
     * 获取招聘广场监管统计指标。
     */
    Map<String, Object> getStatistics();

    /**
     * 【接口二】一键断流与封杀
     * 
     * 事务原子操作：
     * 1. 批量封号：UPDATE users SET status = 'frozen' WHERE user_id IN (...)
     * 2. 踢下线：通过 TokenBlacklistUtils 将用户 Token 加入 Redis 黑名单
     * 3. 状态闭环：将关联的 alerts 状态更新为 resolved
     * 4. 审计留痕：向 operation_logs 写入 action='block_spam_user'
     * 
     * @param blockDTO  封杀参数
     * @param operatorId 操作管理员ID
     * @param operatorIp 操作管理员IP
     */
    void blockUsers(BlockUserDTO blockDTO, Long operatorId, String operatorIp);

    /**
     * 【接口三】误报解除 / 忽略预警
     * 
     * 1. 将指定 alert 状态更新为 acknowledged 或 resolved
     * 2. 如果 clearSoftBan = true，清除该用户的限流软限制 / Redis 黑名单
     * 
     * @param resolveDTO 解除参数
     * @param handlerId  处理人ID
     */
    void resolveAlert(AlertResolveDTO resolveDTO, Long handlerId);

    /**
     * 【接口四】获取预警详情（证据链展示）
     * 
     * 返回完整的预警信息、证据链数据、关联用户信息等。
     * 用于前端抽屉组件展示详细的违规证据和处理建议。
     * 
     * @param alertId 预警ID
     * @return 预警详情 VO
     */
    AlertVO getAlertDetail(Long alertId);
}
