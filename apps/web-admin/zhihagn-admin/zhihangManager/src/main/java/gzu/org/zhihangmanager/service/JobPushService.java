package gzu.org.zhihangmanager.service;

import gzu.org.zhihangmanager.domain.JobPushRecord;

import java.util.List;

/**
 * 岗位推送服务接口
 */
public interface JobPushService {
    
    /**
     * 批量推送岗位给多个用户
     * @param userIds 接收人用户ID列表
     * @param jobIds 岗位ID列表
     * @param pushType 推送方式（manual/auto）
     * @param pushedBy 推送人ID
     * @param remark 备注
     * @return 推送记录数量
     */
    int batchPushJobsToUsers(List<Long> userIds, List<Long> jobIds, String pushType, Long pushedBy, String remark);
    
    /**
     * 批量推送岗位给外部数据人员（通过外部记录ID）
     * @param dataSource 数据源类型（record1/record2）
     * @param externalRecordIds 外部记录ID列表
     * @param jobIds 岗位ID列表
     * @param pushType 推送方式
     * @param pushedBy 推送人ID
     * @param remark 备注
     * @return 推送记录数量
     */
    int batchPushJobsToExternalRecords(String dataSource, List<Long> externalRecordIds, List<Long> jobIds, 
                                       String pushType, Long pushedBy, String remark);
    
    /**
     * 获取用户的岗位推送记录
     * @param userId 用户ID
     * @param status 状态过滤（可选）
     * @param page 页码
     * @param pageSize 每页大小
     * @return 推送记录列表
     */
    List<JobPushRecord> getUserPushRecords(Long userId, String status, int page, int pageSize);
    
    /**
     * 更新推送记录状态
     * @param recordId 记录ID
     * @param status 新状态
     */
    void updateRecordStatus(Long recordId, String status);
    
    /**
     * 标记为已查看
     * @param recordId 记录ID
     */
    void markAsViewed(Long recordId);
    
    /**
     * 统计用户的推送记录数量
     * @param userId 用户ID
     * @param status 状态过滤（可选）
     * @return 数量
     */
    long countUserPushRecords(Long userId, String status);
}
