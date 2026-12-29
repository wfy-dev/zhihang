package gzu.org.zhihangmanager.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.annotation.OperationLogAnnotation;
import gzu.org.zhihangmanager.controller.admin.dto.JobSeekerQueryDTO;
import gzu.org.zhihangmanager.controller.admin.vo.BehaviorTimelineVO;
import gzu.org.zhihangmanager.controller.admin.vo.JobSeekerDetailVO;
import gzu.org.zhihangmanager.domain.*;
import gzu.org.zhihangmanager.mapper.*;
import gzu.org.zhihangmanager.service.SeekerMonitorService;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.springframework.beans.BeanUtils;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.Date;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

@Service
public class SeekerMonitorServiceImpl implements SeekerMonitorService {

    @Autowired
    private SeekerMonitorMapper seekerMonitorMapper;

    @Autowired
    private SysUserMapper userMapper;

    @Autowired
    private JobSeekerProfileMapper seekerProfileMapper;

    @Autowired
    private AbilityRadarMapper abilityRadarMapper;

    @Autowired
    private ResumeMapper resumeMapper;

    @Autowired
    private ResumeParsedMapper resumeParsedMapper;

    @Autowired
    private UserBehaviorLogMapper behaviorLogMapper;

    @Autowired
    private OperationLogMapper operationLogMapper;

    @Override
    public Page<SysUser> getJobSeekerPage(JobSeekerQueryDTO queryDTO) {
        Page<SysUser> page = new Page<>(queryDTO.getPageNum(), queryDTO.getPageSize());
        return seekerMonitorMapper.selectMonitorPage(page, queryDTO);
    }

    @Override
    public JobSeekerDetailVO getJobSeekerDetail(Long userId) {
        SysUser user = userMapper.selectById(userId);
        if (user == null) {
            throw new RuntimeException("该求职者不存在");
        }

        JobSeekerDetailVO vo = new JobSeekerDetailVO();
        BeanUtils.copyProperties(user, vo);

        JobSeekerProfile profile = seekerProfileMapper.selectOne(
                new LambdaQueryWrapper<JobSeekerProfile>().eq(JobSeekerProfile::getUserId, userId));
        if (profile != null) {
            vo.setRealName(profile.getRealName());
            vo.setGender(profile.getGender());
            vo.setSchool(profile.getSchool());
            vo.setEducation(profile.getEducation());
            vo.setDesiredCity(profile.getDesiredCity());
        }

        AbilityRadar radar = abilityRadarMapper.selectOne(
                new LambdaQueryWrapper<AbilityRadar>()
                        .eq(AbilityRadar::getUserId, userId)
                        .orderByDesc(AbilityRadar::getSnapshotTime)
                        .last("LIMIT 1"));
        if (radar != null) {
            vo.setAbilityRadarJson(radar);
        }

        // 获取用户默认简历或最新简历
        Resume resume = resumeMapper.selectOne(
                new LambdaQueryWrapper<Resume>()
                        .eq(Resume::getUserId, userId)
                        .orderByDesc(Resume::getIsDefault)
                        .orderByDesc(Resume::getCreatedAt)
                        .last("LIMIT 1"));
        
        if (resume != null) {
            ResumeParsed parsed = resumeParsedMapper.selectOne(
                    new LambdaQueryWrapper<ResumeParsed>()
                            .eq(ResumeParsed::getResumeId, resume.getResumeId())
                            .orderByDesc(ResumeParsed::getParseTime)
                            .last("LIMIT 1"));
            
            if (parsed != null) {
                Map<String, Object> structuredData = new HashMap<>();
                structuredData.put("skills", parsed.getSkills());
                structuredData.put("projects", parsed.getProjects());
                vo.setResumeParsedJson(structuredData);
            }
        }

        return vo;
    }

    @Override
    public List<BehaviorTimelineVO> getBehaviorTimeline(Long userId) {
        List<BehaviorTimelineVO> timeline = behaviorLogMapper.selectBehaviorTimeline(userId);
        for (BehaviorTimelineVO item : timeline) {
            item.setActionText(mapActionToText(item.getActionType(), item.getTargetType()));
        }
        return timeline;
    }

    private String mapActionToText(String actionType, String targetType) {
        if ("apply".equals(actionType) && "job".equals(targetType)) {
            return "投递了岗位";
        } else if ("view".equals(actionType) && "job".equals(targetType)) {
            return "浏览了岗位";
        } else if ("collect".equals(actionType) && "job".equals(targetType)) {
            return "收藏了岗位";
        } else if ("view".equals(actionType) && "company".equals(targetType)) {
            return "查看了公司主页";
        } else if ("view".equals(actionType) && "experience".equals(targetType)) {
            return "阅读了面经";
        } else if ("share".equals(actionType) && "experience".equals(targetType)) {
            return "分享了面经";
        } else if ("view".equals(actionType) && "resource".equals(targetType)) {
            return "学习了微课资源";
        } else if ("search".equals(actionType)) {
            return "执行了全站搜索";
        }
        return "执行了操作 (" + actionType + " " + targetType + ")";
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    @OperationLogAnnotation(
            action = "#action.equals('freeze') ? 'freeze_user' : (action.equals('unfreeze') ? 'unfreeze_user' : 'delete_account')",
            module = "seeker",
            sensitive = true,
            targetType = "user",
            targetId = "#userId"
    )
    public void changeAccountStatus(Long userId, String action, String reason, Date frozenExpire, Long operatorId) {
        SysUser user = userMapper.selectById(userId);
        if (user == null) {
            throw new RuntimeException("该求职者账号不存在");
        }

        String oldStatus = user.getStatus();
        String newStatus = oldStatus;

        if ("freeze".equals(action)) {
            newStatus = "frozen";
            user.setStatus(newStatus);
            user.setFrozenExpire(frozenExpire);
            
            // 核心联动：挂起相关应用和面试
            seekerMonitorMapper.hangActiveApplicationsByUserId(userId);
            seekerMonitorMapper.pauseInterviewSessionsByUserId(userId);
            
        } else if ("unfreeze".equals(action)) {
            newStatus = "active";
            user.setStatus(newStatus);
            user.setFrozenExpire(null);
        } else if ("delete".equals(action)) {
            newStatus = "deleted";
            user.setStatus(newStatus);
            
            // 执行数据脱敏擦除（数据安全红线）
            // 注意：phone和email字段长度有限制，使用短UUID避免超出字段长度
            String shortUuid = UUID.randomUUID().toString().substring(0, 8);
            user.setPhone("DEL_" + shortUuid);  // 最大12字符，适应varchar(20)
            user.setEmail("del@" + shortUuid + ".com");  // 最大16字符，适应varchar(50)
        } else {
            throw new IllegalArgumentException("未知的操作类型: " + action);
        }

        userMapper.updateById(user);

        // 审计留痕
        OperationLog log = new OperationLog();
        log.setOperatorId(operatorId);
        log.setOperatorType("admin");
        log.setAction("account_" + action);
        log.setTargetType("user");
        log.setTargetId(userId);
        
        Map<String, Object> details = new HashMap<>();
        details.put("reason", reason);
        details.put("oldStatus", oldStatus);
        details.put("newStatus", newStatus);
        if (frozenExpire != null) {
            details.put("frozenExpire", frozenExpire);
        }
        try {
            log.setDetails(new ObjectMapper().writeValueAsString(details));
        } catch (Exception e) {
            log.setDetails(String.valueOf(details));
        }
        
        operationLogMapper.insert(log);
    }

    @Override
    public void detectAbnormalBehavior(Long userId) {
        SysUser user = userMapper.selectById(userId);
        if (user == null) {
            throw new RuntimeException("该求职者账号不存在");
        }

        // TODO: 这里应该调用AI分析服务或行为检测算法
        // 目前仅记录操作日志，实际业务逻辑需要根据具体需求实现
        
        // 审计留痕
        OperationLog log = new OperationLog();
        log.setOperatorId(1L); // 临时使用1作为operatorId，实际应该从SecurityContext获取
        log.setOperatorType("admin");
        log.setAction("detect_abnormal_behavior");
        log.setTargetType("user");
        log.setTargetId(userId);
        
        Map<String, Object> details = new HashMap<>();
        details.put("username", user.getUsername());
        details.put("message", "异常行为检测已触发，请查看预警中心");
        try {
            log.setDetails(new ObjectMapper().writeValueAsString(details));
        } catch (Exception e) {
            log.setDetails(String.valueOf(details));
        }
        
        operationLogMapper.insert(log);
    }
}