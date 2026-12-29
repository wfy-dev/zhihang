package gzu.org.zhihangmanager.util;

import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;

public class PasswordTest {
    public static void main(String[] args) {
        BCryptPasswordEncoder encoder = new BCryptPasswordEncoder();
        
        String rawPassword = "123456";
        String dbHash = "$2a$10$7JB720yubVSZvUI0rEqK/.VqGOZTH.ulu33dHOiBE8ByOhJIrdAu2";
        
        System.out.println("=== 密码验证测试 ===");
        System.out.println("测试密码: " + rawPassword);
        System.out.println("数据库哈希: " + dbHash);
        System.out.println("密码是否匹配: " + encoder.matches(rawPassword, dbHash));
        System.out.println();
        
        // 生成新的哈希
        String newHash = encoder.encode(rawPassword);
        System.out.println("重新生成的哈希: " + newHash);
        System.out.println("新哈希是否匹配: " + encoder.matches(rawPassword, newHash));
        System.out.println();
        
        // 测试其他常见密码
        String[] testPasswords = {"admin", "admin123", "password", "123456789"};
        System.out.println("=== 测试其他常见密码 ===");
        for (String pwd : testPasswords) {
            boolean matches = encoder.matches(pwd, dbHash);
            System.out.println("密码 '" + pwd + "' 是否匹配: " + matches);
        }
    }
}
