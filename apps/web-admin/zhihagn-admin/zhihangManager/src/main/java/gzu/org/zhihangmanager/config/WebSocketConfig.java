package gzu.org.zhihangmanager.config;

import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.web.socket.config.annotation.EnableWebSocket;
import org.springframework.web.socket.config.annotation.WebSocketConfigurer;
import org.springframework.web.socket.config.annotation.WebSocketHandlerRegistry;
import org.springframework.web.socket.server.standard.ServerEndpointExporter;

/**
 * WebSocket配置类
 * 支持实时数据推送
 */
@Configuration
@EnableWebSocket
public class WebSocketConfig implements WebSocketConfigurer {

    @Override
    public void registerWebSocketHandlers(WebSocketHandlerRegistry registry) {
        // 注册数据大屏WebSocket端点
        registry.addHandler(screenDataWebSocketHandler(), "/ws/screen-data")
                .setAllowedOrigins("*");
        
        // 注册告警WebSocket端点
        registry.addHandler(alertWebSocketHandler(), "/ws/alerts")
                .setAllowedOrigins("*");
    }

    @Bean
    public ScreenDataWebSocketHandler screenDataWebSocketHandler() {
        return new ScreenDataWebSocketHandler();
    }

    @Bean
    public AlertWebSocketHandler alertWebSocketHandler() {
        return new AlertWebSocketHandler();
    }

    /**
     * 用于支持@ServerEndpoint注解
     */
    @Bean
    public ServerEndpointExporter serverEndpointExporter() {
        return new ServerEndpointExporter();
    }
}
