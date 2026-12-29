package gzu.org.zhihangmanager.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import gzu.org.zhihangmanager.domain.Permission;
import gzu.org.zhihangmanager.vo.MenuVO;
import org.apache.ibatis.annotations.Param;
import org.apache.ibatis.annotations.Mapper;
import java.util.List;

@Mapper
public interface PermissionMapper extends BaseMapper<Permission> {
    List<MenuVO> selectPermissionsByUserId(@Param("userId") Long userId);
    
    /**
     * 根据用户ID查询所有权限标识（用于Spring Security鉴权）
     */
    List<String> selectPermCodesByUserId(@Param("userId") Long userId);
}
