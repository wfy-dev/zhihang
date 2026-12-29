package gzu.org.zhihangmanager.controller.auth;

import gzu.org.zhihangmanager.common.Result;
import gzu.org.zhihangmanager.common.utils.JwtUtils;
import gzu.org.zhihangmanager.controller.auth.dto.ChangePasswordDTO;
import gzu.org.zhihangmanager.controller.auth.dto.LoginDTO;
import gzu.org.zhihangmanager.domain.SysUser;
import gzu.org.zhihangmanager.mapper.SysUserMapper;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.security.authentication.AuthenticationManager;
import org.springframework.security.authentication.BadCredentialsException;
import org.springframework.security.authentication.LockedException;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.web.bind.annotation.*;

@Tag(name = "公共认证模块", description = "提供用户登录、退出、注册、修改密码等基础认证接口")
@RestController
@RequestMapping("/api/auth")
public class AuthController {
    
    private static final Logger log = LoggerFactory.getLogger(AuthController.class);

    @Autowired
    private AuthenticationManager authenticationManager;

    @Autowired
    private JwtUtils jwtUtils;

    @Autowired
    private PasswordEncoder passwordEncoder;
    
    @Autowired
    private SysUserMapper userMapper;

    @Operation(summary = "用户登录", description = "传入用户名和密码获取JWT Token")
    @PostMapping("/login")
    public Result<String> login(@RequestBody LoginDTO loginDTO) {
        log.info("Received login request for username: '{}', password: '{}'", loginDTO.getUsername(), loginDTO.getPassword());
        try {
            // 1. 触发 Spring Security 的认证机制
            Authentication authentication = authenticationManager.authenticate(
                    new UsernamePasswordAuthenticationToken(loginDTO.getUsername(), loginDTO.getPassword())
            );

            // 2. 认证成功，获取用户信息
            SysUser user = (SysUser) authentication.getPrincipal();
            log.info("Authentication successful for user: {}", user.getUsername());

            // 3. 签发 JWT Token
            String token = jwtUtils.generateToken(user.getUsername(), user.getUserId());

            return Result.success(token);

        } catch (BadCredentialsException e) {
            log.error("Authentication failed: Bad credentials");
            return Result.error(401, "用户名或密码错误");
        } catch (LockedException e) {
            log.error("Authentication failed: Account locked");
            return Result.error(401, "账号已被封禁");
        } catch (Exception e) {
            log.error("Authentication failed with unexpected error", e);
            return Result.error(500, "系统内部错误：" + e.getMessage());
        }
    }

    @Operation(summary = "用户退出", description = "退出登录，清除当前会话状态（如果有Redis也可在此处使Token失效）")
    @PostMapping("/logout")
    public Result<String> logout() {
        // 由于 JWT 是无状态的，后端无法直接让一个未过期的 Token 失效。
        // 常规做法是：前端清除本地保存的 Token。
        // 如果后端要强管控（如强制下线），需要将失效的 Token 加入 Redis 黑名单。
        // 这里提供基础的清除 SecurityContext 逻辑（虽然对于无状态 JWT 意义不大，但可以作为扩展点）
        SecurityContextHolder.clearContext();
        return Result.success("退出登录成功");
    }
    
    @Operation(summary = "修改密码", description = "需要提供旧密码进行验证，并传入新密码。必须在登录状态下调用。")
    @PostMapping("/change-password")
    public Result<String> changePassword(@RequestBody ChangePasswordDTO dto) {
        // 从 Security 上下文获取当前登录用户
        Authentication authentication = SecurityContextHolder.getContext().getAuthentication();
        if (authentication == null || !(authentication.getPrincipal() instanceof SysUser)) {
            return Result.error(401, "未登录或登录已失效");
        }
        SysUser currentUser = (SysUser) authentication.getPrincipal();

        // 验证旧密码
        if (!passwordEncoder.matches(dto.getOldPassword(), currentUser.getPassword())) {
            return Result.error(400, "原密码错误");
        }

        // 校验新密码复杂度（这里可根据实际业务规则进行扩展）
        if (dto.getNewPassword() == null || dto.getNewPassword().length() < 6) {
             return Result.error(400, "新密码长度不能少于6位");
        }
        
        // 更新密码
        SysUser updateRecord = new SysUser();
        updateRecord.setUserId(currentUser.getUserId());
        // 使用 BCrypt 加密新密码
        updateRecord.setPassword(passwordEncoder.encode(dto.getNewPassword()));
        
        userMapper.updateById(updateRecord);

        // 修改完密码后应该清除 SecurityContext，让用户使用新密码重新登录
        SecurityContextHolder.clearContext();

        return Result.success("密码修改成功，请重新登录");
    }

    @Operation(
        summary = "获取当前登录用户信息",
        description = "需要在请求头中携带有效的 JWT Token。返回当前登录用户的基本信息。"
    )
    @GetMapping("/info")
    public Result<String> getUserInfo() {
        // 这个接口在Spring Security配置中被拦截，需要提供正确的JWT才能访问
        return Result.success("当前用户Mock信息, 你已经成功通过了JWT鉴权!");
    }
}
