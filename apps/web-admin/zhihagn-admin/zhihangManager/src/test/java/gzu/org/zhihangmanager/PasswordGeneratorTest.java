package gzu.org.zhihangmanager;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.security.crypto.password.PasswordEncoder;

@SpringBootTest
public class PasswordGeneratorTest {
    
    @Autowired
    private PasswordEncoder passwordEncoder;
    
    @Test
    public void generatePassword() {
        String rawPassword = "123456";
        String encodedPassword = passwordEncoder.encode(rawPassword);
        
        System.out.println("========================================");
        System.out.println("原始密码: " + rawPassword);
        System.out.println("BCrypt加密后: " + encodedPassword);
        System.out.println("验证匹配: " + passwordEncoder.matches(rawPassword, encodedPassword));
        System.out.println("========================================");
        
        // 验证数据库中的旧哈希
        String oldHash = "$2a$10$7JB720yubVSZvUI0rEqK/.VqGOZTH.ulu33dHOiBE8ByOhJIrdAu2";
        System.out.println("\n验证旧哈希:");
        System.out.println("旧哈希: " + oldHash);
        System.out.println("123456 是否匹配旧哈希: " + passwordEncoder.matches("123456", oldHash));
        System.out.println("admin123 是否匹配旧哈希: " + passwordEncoder.matches("admin123", oldHash));
        System.out.println("admin 是否匹配旧哈希: " + passwordEncoder.matches("admin", oldHash));
        System.out.println("password 是否匹配旧哈希: " + passwordEncoder.matches("password", oldHash));
        System.out.println("========================================");
    }
}
