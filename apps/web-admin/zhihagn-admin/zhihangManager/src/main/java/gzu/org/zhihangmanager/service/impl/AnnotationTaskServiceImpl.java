package gzu.org.zhihangmanager.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.controller.admin.dto.CreateTaskDTO;
import gzu.org.zhihangmanager.controller.admin.dto.ReassignTaskDTO;
import gzu.org.zhihangmanager.controller.admin.vo.AnnotationTaskVO;
import gzu.org.zhihangmanager.domain.AnnotationTask;
import gzu.org.zhihangmanager.domain.HrProfile;
import gzu.org.zhihangmanager.domain.SysUser;
import gzu.org.zhihangmanager.mapper.AnnotationTaskMapper;
import gzu.org.zhihangmanager.mapper.HrProfileMapper;
import gzu.org.zhihangmanager.mapper.SysUserMapper;
import gzu.org.zhihangmanager.service.AnnotationTaskService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;

/**
 * 标注任务服务实现类
 */
@Slf4j
@Service
@RequiredArgsConstructor
public class AnnotationTaskServiceImpl implements AnnotationTaskService {
    
    private final AnnotationTaskMapper annotationTaskMapper;
    private final HrProfileMapper hrProfileMapper;
    private final SysUserMapper userMapper;
    
    @Override
    public Page<AnnotationTaskVO> getTaskList(Integer pageNum, Integer pageSize, Long hrId, String status) {
        Page<AnnotationTask> page = new Page<>(pageNum, pageSize);
        return annotationTaskMapper.selectTaskList(page, hrId, status);
    }
    
    @Override
    public AnnotationTaskVO getTaskDetail(Long taskId) {
        // 直接通过Mapper查询详细信息
        AnnotationTaskVO detail = annotationTaskMapper.selectTaskDetail(taskId);
        if (detail == null) {
            throw new IllegalArgumentException("标注任务不存在，ID: " + taskId);
        }
        
        return detail;
    }
    
    @Override
    @Transactional(rollbackFor = Exception.class)
    public void reassignTask(ReassignTaskDTO dto, Long operatorId) {
        log.info("重新指派标注任务，任务ID: {}, 指派给: {}, 操作人: {}", 
                 dto.getTaskId(), dto.getAssignedTo(), operatorId);
        
        // 1. 查询原任务
        AnnotationTask task = annotationTaskMapper.selectById(dto.getTaskId());
        if (task == null) {
            throw new IllegalArgumentException("标注任务不存在，ID: " + dto.getTaskId());
        }
        
        // 2. 查找新的HR（根据用户名或姓名）
        Long newHrId = findHrByUsernameOrName(dto.getAssignedTo());
        if (newHrId == null) {
            throw new IllegalArgumentException("未找到HR用户: " + dto.getAssignedTo());
        }
        
        // 3. 更新任务
        task.setHrId(newHrId);
        task.setIsAssignedAnnotation(true);
        task.setStatus("pending");
        
        // 解析截止时间
        if (StringUtils.hasText(dto.getDeadline())) {
            try {
                DateTimeFormatter formatter = DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss");
                task.setAnnotationDeadline(LocalDateTime.parse(dto.getDeadline(), formatter));
            } catch (Exception e) {
                log.error("解析截止时间失败: {}", dto.getDeadline(), e);
                throw new IllegalArgumentException("截止时间格式错误，应为: yyyy-MM-dd HH:mm:ss");
            }
        }
        
        // 如果有备注，更新标注内容
        if (StringUtils.hasText(dto.getRemark())) {
            task.setAnnotationContent(dto.getRemark());
        }
        
        int rows = annotationTaskMapper.updateById(task);
        if (rows <= 0) {
            throw new RuntimeException("重新指派任务失败");
        }
        
        log.info("重新指派标注任务成功，任务ID: {}, 新HR ID: {}, 操作人: {}", 
                 dto.getTaskId(), newHrId, operatorId);
    }
    
    @Override
    @Transactional(rollbackFor = Exception.class)
    public Long createTask(CreateTaskDTO dto, Long operatorId) {
        log.info("创建标注任务，任务名: {}, 指派给: {}, 操作人: {}", 
                 dto.getTaskName(), dto.getAssignedTo(), operatorId);
        
        // 1. 查找HR
        Long hrId = findHrByUsernameOrName(dto.getAssignedTo());
        if (hrId == null) {
            throw new IllegalArgumentException("未找到HR用户: " + dto.getAssignedTo());
        }
        
        // 2. 创建标注任务记录
        AnnotationTask task = new AnnotationTask();
        task.setHrId(hrId);
        task.setIsAssignedAnnotation(true);
        task.setStatus("pending");
        
        // 解析截止时间
        if (StringUtils.hasText(dto.getDeadline())) {
            try {
                DateTimeFormatter formatter = DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss");
                task.setAnnotationDeadline(LocalDateTime.parse(dto.getDeadline(), formatter));
            } catch (Exception e) {
                log.error("解析截止时间失败: {}", dto.getDeadline(), e);
                throw new IllegalArgumentException("截止时间格式错误，应为: yyyy-MM-dd HH:mm:ss");
            }
        }
        
        // 设置描述信息
        if (StringUtils.hasText(dto.getDescription())) {
            task.setAnnotationContent(dto.getDescription());
        }
        
        // 3. 插入数据库
        int rows = annotationTaskMapper.insert(task);
        if (rows <= 0) {
            throw new RuntimeException("创建标注任务失败");
        }
        
        log.info("创建标注任务成功，任务ID: {}, HR ID: {}, 操作人: {}", 
                 task.getAnnotationId(), hrId, operatorId);
        
        // 4. TODO: 如果有sessionIds，需要为每个会话创建对应的标注任务
        // 这里简化处理，只创建一个主任务
        
        return task.getAnnotationId();
    }
    
    /**
     * 根据用户名或姓名查找HR的ID
     * 
     * @param usernameOrName 用户名或姓名
     * @return HR的用户ID，如果未找到返回null
     */
    private Long findHrByUsernameOrName(String usernameOrName) {
        if (!StringUtils.hasText(usernameOrName)) {
            return null;
        }
        
        // 1. 先尝试按用户名查找
        LambdaQueryWrapper<SysUser> userWrapper = new LambdaQueryWrapper<>();
        userWrapper.eq(SysUser::getUsername, usernameOrName);
        SysUser user = userMapper.selectOne(userWrapper);
        
        if (user != null) {
            // 验证该用户是否为HR（检查是否存在hr_profiles记录）
            LambdaQueryWrapper<HrProfile> hrWrapper = new LambdaQueryWrapper<>();
            hrWrapper.eq(HrProfile::getUserId, user.getUserId());
            HrProfile hrProfile = hrProfileMapper.selectOne(hrWrapper);
            
            if (hrProfile != null) {
                return user.getUserId();
            }
        }
        
        // 2. 如果按用户名没找到，尝试按真实姓名查找
        LambdaQueryWrapper<SysUser> userByNameWrapper = new LambdaQueryWrapper<>();
        userByNameWrapper.eq(SysUser::getRealName, usernameOrName);
        SysUser userByName = userMapper.selectOne(userByNameWrapper);
        
        if (userByName != null) {
            // 验证是否为HR
            LambdaQueryWrapper<HrProfile> hrWrapper = new LambdaQueryWrapper<>();
            hrWrapper.eq(HrProfile::getUserId, userByName.getUserId());
            HrProfile hrProfile = hrProfileMapper.selectOne(hrWrapper);
            
            if (hrProfile != null) {
                return userByName.getUserId();
            }
        }
        
        return null;
    }
}
