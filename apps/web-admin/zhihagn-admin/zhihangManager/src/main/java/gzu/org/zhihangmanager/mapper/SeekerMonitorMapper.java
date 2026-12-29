package gzu.org.zhihangmanager.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.controller.admin.dto.JobSeekerQueryDTO;
import gzu.org.zhihangmanager.domain.SysUser;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;

@Mapper
public interface SeekerMonitorMapper extends BaseMapper<SysUser> {
    Page<SysUser> selectMonitorPage(Page<SysUser> page, @Param("query") JobSeekerQueryDTO query);
    
    void hangActiveApplicationsByUserId(@Param("userId") Long userId);
    
    void pauseInterviewSessionsByUserId(@Param("userId") Long userId);
}
