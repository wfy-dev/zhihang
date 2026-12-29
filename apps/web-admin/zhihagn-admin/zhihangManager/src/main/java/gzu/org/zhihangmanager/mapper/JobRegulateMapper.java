package gzu.org.zhihangmanager.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.controller.admin.dto.JobRegulateQueryDTO;
import gzu.org.zhihangmanager.controller.admin.vo.JobRegulateVO;
import gzu.org.zhihangmanager.domain.Job;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;

@Mapper
public interface JobRegulateMapper extends BaseMapper<Job> {
    /**
     * 岗位监管大盘多条件分页检索
     */
    Page<JobRegulateVO> selectJobRegulatePage(Page<JobRegulateVO> page, @Param("query") JobRegulateQueryDTO query);
}