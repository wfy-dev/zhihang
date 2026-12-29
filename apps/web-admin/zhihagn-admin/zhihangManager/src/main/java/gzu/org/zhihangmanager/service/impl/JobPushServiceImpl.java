package gzu.org.zhihangmanager.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.domain.JobPushRecord;
import gzu.org.zhihangmanager.mapper.JobPushRecordMapper;
import gzu.org.zhihangmanager.service.JobPushService;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.List;

/**
 * 岗位推送服务实现
 */
@Service
@RequiredArgsConstructor
public class JobPushServiceImpl implements JobPushService {

    private final JobPushRecordMapper jobPushRecordMapper;

    @Override
    @Transactional
    public int batchPushJobsToUsers(List<Long> userIds, List<Long> jobIds, String pushType, Long pushedBy, String remark) {
        if (userIds == null || userIds.isEmpty() || jobIds == null || jobIds.isEmpty()) {
            return 0;
        }

        List<JobPushRecord> records = new ArrayList<>();
        LocalDateTime now = LocalDateTime.now();

        // 为每个用户推送每个岗位
        for (Long userId : userIds) {
            for (Long jobId : jobIds) {
                JobPushRecord record = new JobPushRecord();
                record.setUserId(userId);
                record.setDataSource(null); // 直接推送给用户，不关联外部数据
                record.setExternalRecordId(null);
                record.setJobId(jobId);
                record.setJobTitle(null); // TODO: 可以从job表查询岗位标题
                record.setPushType(pushType != null ? pushType : "manual");
                record.setStatus("pending");
                record.setPushedBy(pushedBy);
                record.setPushedAt(now);
                record.setRemark(remark);
                records.add(record);
            }
        }

        // 批量插入
        for (JobPushRecord record : records) {
            jobPushRecordMapper.insert(record);
        }

        return records.size();
    }

    @Override
    @Transactional
    public int batchPushJobsToExternalRecords(String dataSource, List<Long> externalRecordIds, List<Long> jobIds,
                                              String pushType, Long pushedBy, String remark) {
        if (externalRecordIds == null || externalRecordIds.isEmpty() || jobIds == null || jobIds.isEmpty()) {
            return 0;
        }

        List<JobPushRecord> records = new ArrayList<>();
        LocalDateTime now = LocalDateTime.now();

        // 为每个外部记录推送每个岗位
        for (Long externalRecordId : externalRecordIds) {
            for (Long jobId : jobIds) {
                JobPushRecord record = new JobPushRecord();
                record.setUserId(null); // 暂时未知用户ID，需要通过匹配获取
                record.setDataSource(dataSource);
                record.setExternalRecordId(externalRecordId);
                record.setJobId(jobId);
                record.setJobTitle(null);
                record.setPushType(pushType != null ? pushType : "manual");
                record.setStatus("pending");
                record.setPushedBy(pushedBy);
                record.setPushedAt(now);
                record.setRemark(remark);
                records.add(record);
            }
        }

        // 批量插入
        for (JobPushRecord record : records) {
            jobPushRecordMapper.insert(record);
        }

        return records.size();
    }

    @Override
    public List<JobPushRecord> getUserPushRecords(Long userId, String status, int page, int pageSize) {
        LambdaQueryWrapper<JobPushRecord> wrapper = new LambdaQueryWrapper<>();
        wrapper.eq(JobPushRecord::getUserId, userId)
               .eq(status != null, JobPushRecord::getStatus, status)
               .orderByDesc(JobPushRecord::getPushedAt);

        Page<JobPushRecord> pageInfo = new Page<>(page, pageSize);
        jobPushRecordMapper.selectPage(pageInfo, wrapper);

        return pageInfo.getRecords();
    }

    @Override
    @Transactional
    public void updateRecordStatus(Long recordId, String status) {
        JobPushRecord record = jobPushRecordMapper.selectById(recordId);
        if (record != null) {
            record.setStatus(status);
            
            // 如果标记为已查看，记录查看时间
            if ("viewed".equals(status) && record.getViewedAt() == null) {
                record.setViewedAt(LocalDateTime.now());
            }
            
            jobPushRecordMapper.updateById(record);
        }
    }

    @Override
    @Transactional
    public void markAsViewed(Long recordId) {
        JobPushRecord record = jobPushRecordMapper.selectById(recordId);
        if (record != null && record.getViewedAt() == null) {
            record.setViewedAt(LocalDateTime.now());
            if ("pending".equals(record.getStatus())) {
                record.setStatus("viewed");
            }
            jobPushRecordMapper.updateById(record);
        }
    }

    @Override
    public long countUserPushRecords(Long userId, String status) {
        LambdaQueryWrapper<JobPushRecord> wrapper = new LambdaQueryWrapper<>();
        wrapper.eq(JobPushRecord::getUserId, userId)
               .eq(status != null, JobPushRecord::getStatus, status);
        return jobPushRecordMapper.selectCount(wrapper);
    }
}
