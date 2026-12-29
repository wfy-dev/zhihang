package gzu.org.zhihangmanager.service;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import gzu.org.zhihangmanager.domain.SysUser;
import gzu.org.zhihangmanager.mapper.PermissionMapper;
import gzu.org.zhihangmanager.mapper.SysUserMapper;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.security.core.userdetails.UserDetails;
import org.springframework.security.core.userdetails.UserDetailsService;
import org.springframework.security.core.userdetails.UsernameNotFoundException;
import org.springframework.stereotype.Service;

import java.util.List;

@Service
public class UserDetailsServiceImpl implements UserDetailsService {
    
    private static final Logger log = LoggerFactory.getLogger(UserDetailsServiceImpl.class);
    
    @Autowired
    private SysUserMapper userMapper;
    
    @Autowired
    private PermissionMapper permissionMapper;

    @Override
    public UserDetails loadUserByUsername(String username) throws UsernameNotFoundException {
        log.info("Attempting to load user by username: {}", username);
        SysUser user = userMapper.selectOne(new LambdaQueryWrapper<SysUser>()
                .eq(SysUser::getUsername, username));
        if (user == null) {
            log.warn("User not found: {}", username);
            throw new UsernameNotFoundException("用户名不存在");
        }
        log.info("User found: {}, status: {}, role: {}", 
            user.getUsername(), user.getStatus(), user.getRoleType());
            
        // 核心：捞出该用户的按钮级高精权限标识，塞进 user 实体
        List<String> permCodes = permissionMapper.selectPermCodesByUserId(user.getUserId());
        user.setPermissions(permCodes);
        log.info("Loaded permissions for user {}: {}", username, permCodes);

        return user;
    }
}
