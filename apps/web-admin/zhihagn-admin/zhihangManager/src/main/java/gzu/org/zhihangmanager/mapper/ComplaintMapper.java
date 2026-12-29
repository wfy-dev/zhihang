package gzu.org.zhihangmanager.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import gzu.org.zhihangmanager.domain.Complaint;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;

@Mapper
public interface ComplaintMapper extends BaseMapper<Complaint> {
    
    /**
     * 统计企业已裁决的投诉次数
     */
    Long countResolvedComplaintsByCompanyId(@Param("companyId") Long companyId);
}
