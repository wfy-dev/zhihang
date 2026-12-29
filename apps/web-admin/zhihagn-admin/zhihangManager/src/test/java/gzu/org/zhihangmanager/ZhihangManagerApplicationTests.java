package gzu.org.zhihangmanager;

import org.junit.jupiter.api.Test;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;

@SpringBootTest
class ZhihangManagerApplicationTests {

    @Test
    void contextLoads() {
    }
    
    @Test
    void testPasswordMatch() {
        BCryptPasswordEncoder encoder = new BCryptPasswordEncoder();
        // 测试你数据库里的密文，能不能和 "123456" 匹配上
        String dbHash = "$2a$10$e.w2pS.a.B9.R1K./j0WcOY1r8tK39z8u.t9R3Y62fXm991.x4ZfS";
        boolean isMatch = encoder.matches("123456", dbHash);
        System.out.println("==================================================");
        System.out.println("Does '123456' match the hash? " + isMatch);
        System.out.println("==================================================");
    }
}
