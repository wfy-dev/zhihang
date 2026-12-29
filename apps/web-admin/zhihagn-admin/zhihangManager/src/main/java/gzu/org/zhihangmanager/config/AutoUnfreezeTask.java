package gzu.org.zhihangmanager.config;

import gzu.org.zhihangmanager.service.JobSeekerAdminService;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.context.annotation.Configuration;
import org.springframework.scheduling.annotation.EnableScheduling;
import org.springframework.scheduling.annotation.Scheduled;

/**
 * 账号自动解封定时任务
 * 每分钟检查一次是否有冻结到期的账号需要自动解封
 */
@Slf4j
@Configuration
@EnableScheduling
public class AutoUnfreezeTask {
    
    @Autowired
    private JobSeekerAdminService jobSeekerAdminService;
    
    /**
     * 每分钟执行一次，检查并自动解封到期账号
     * cron表达式：秒 分 时 日 月 周
     */
    @Scheduled(cron = "0 * * * * ?")
    public void autoUnfreezeExpiredAccounts() {
        log.info("开始执行账号自动解封任务...");
        
        try {
            int count = jobSeekerAdminService.autoUnfreezeExpiredAccounts();
            
            if (count > 0) {
                log.info("账号自动解封任务执行完成，共解封 {} 个账号", count);
            } else {
                log.debug("没有需要自动解封的账号");
            }
        } catch (Exception e) {
            log.error("账号自动解封任务执行失败", e);
        }
    }
}
