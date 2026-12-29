package gzu.org.zhihangmanager.domain;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;
import org.springframework.security.core.GrantedAuthority;
import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.security.core.userdetails.UserDetails;

import java.util.Collection;
import java.util.Collections;
import java.util.Date;
import java.util.List;
import java.util.stream.Collectors;

@Data
@TableName("users") // 配合 MyBatis-Plus
@Schema(description = "系统用户实体")
public class SysUser implements UserDetails {
    @TableId(value = "user_id", type = IdType.AUTO) // 明确指定数据库中的列名为 user_id
    @Schema(description = "用户ID")
    private Long userId;
    
    @Schema(description = "用户名")
    private String username;
    
    @Schema(description = "密码(加密)")
    private String password;
    
    @Schema(description = "手机号")
    private String phone;
    
    @Schema(description = "邮箱")
    private String email;
    
    @Schema(description = "账号状态 (active, frozen, banned, deleted)")
    private String status; 
    
    @Schema(description = "角色类型 (job_seeker, hr, teacher, admin)")
    private String roleType;
    
    @Schema(description = "冻结到期时间")
    private Date frozenExpire;
    
    @Schema(description = "注册时间")
    private Date createdAt;

    // 扩展字段（用于多表联查映射，不直接对应数据库列）
    @TableField(exist = false)
    @Schema(description = "真实姓名 (来自画像表)")
    private String realName;

    @TableField(exist = false)
    @Schema(description = "学校 (来自画像表)")
    private String school;

    @TableField(exist = false)
    @Schema(description = "期望职位 (来自画像表)")
    private String desiredJobTitle;

    @TableField(exist = false)
    @Schema(description = "当前状态 (来自画像表)")
    private String currentStatus;

    // 核心：增加一个权限字符串列表字段，不与数据库表结构直接映射
    @TableField(exist = false)
    private List<String> permissions;

    // --- 实现 UserDetails 接口的方法 ---
    @Override
    public Collection<? extends GrantedAuthority> getAuthorities() {
        // 将标准的字符串（如 sys:user:add）转化为 Security 识别的 SimpleGrantedAuthority
        if (permissions == null || permissions.isEmpty()) {
            return Collections.emptyList();
        }
        return permissions.stream()
                .map(SimpleGrantedAuthority::new)
                .collect(Collectors.toList());
    }

    @Override
    public boolean isAccountNonExpired() { return true; }

    @Override
    public boolean isAccountNonLocked() { return !"banned".equals(status); }

    @Override
    public boolean isCredentialsNonExpired() { return true; }

    @Override
    public boolean isEnabled() { return "active".equals(status); }
}
