package gzu.org.zhihangmanager;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.scheduling.annotation.EnableAsync;
import org.springframework.scheduling.annotation.EnableScheduling;

@SpringBootApplication
@EnableScheduling  // 启用定时任务
@EnableAsync       // 启用异步支持
public class ZhihangManagerApplication {

    public static void main(String[] args) {
        SpringApplication.run(ZhihangManagerApplication.class, args);
    }

}
