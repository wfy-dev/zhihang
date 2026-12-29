package gzu.org.zhihangmanager.service;

import java.util.Map;

/**
 * 工作台统计服务接口
 */
public interface DashboardService {
    
    /**
     * 获取工作台统计数据
     * 包含核心指标、趋势数据、分布统计等
     */
    Map<String, Object> getDashboardStats();
}
