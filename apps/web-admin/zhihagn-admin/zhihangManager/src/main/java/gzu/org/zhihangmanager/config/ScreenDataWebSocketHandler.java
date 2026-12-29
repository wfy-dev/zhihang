package gzu.org.zhihangmanager.config;

import com.fasterxml.jackson.databind.ObjectMapper;
import lombok.extern.slf4j.Slf4j;
import org.springframework.web.socket.CloseStatus;
import org.springframework.web.socket.TextMessage;
import org.springframework.web.socket.WebSocketSession;
import org.springframework.web.socket.handler.TextWebSocketHandler;

import java.io.IOException;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/**
 * 数据大屏WebSocket处理器
 * 负责实时推送运营数据
 */
@Slf4j
public class ScreenDataWebSocketHandler extends TextWebSocketHandler {

    // 存储所有活跃的WebSocket会话
    private static final Map<String, WebSocketSession> sessions = new ConcurrentHashMap<>();
    private static final ObjectMapper objectMapper = new ObjectMapper();

    @Override
    public void afterConnectionEstablished(WebSocketSession session) throws Exception {
        String sessionId = session.getId();
        sessions.put(sessionId, session);
        log.info("WebSocket连接建立，sessionId: {}, 当前连接数: {}", sessionId, sessions.size());
        
        // 发送欢迎消息
        Map<String, Object> welcomeMsg = Map.of(
            "type", "connected",
            "message", "已成功连接到数据大屏实时推送服务",
            "timestamp", System.currentTimeMillis()
        );
        sendMessage(session, welcomeMsg);
    }

    @Override
    protected void handleTextMessage(WebSocketSession session, TextMessage message) throws Exception {
        String payload = message.getPayload();
        log.debug("收到WebSocket消息: {}", payload);
        
        // 可以处理客户端发来的请求（如切换时间范围等）
        try {
            Map<String, Object> request = objectMapper.readValue(payload, Map.class);
            String type = (String) request.get("type");
            
            if ("subscribe".equals(type)) {
                // 订阅特定数据类型
                log.info("客户端订阅数据类型: {}", request.get("dataType"));
            }
        } catch (Exception e) {
            log.error("处理WebSocket消息失败", e);
        }
    }

    @Override
    public void afterConnectionClosed(WebSocketSession session, CloseStatus status) throws Exception {
        String sessionId = session.getId();
        sessions.remove(sessionId);
        log.info("WebSocket连接关闭，sessionId: {}, 状态: {}, 当前连接数: {}", 
                 sessionId, status, sessions.size());
    }

    @Override
    public void handleTransportError(WebSocketSession session, Throwable exception) throws Exception {
        log.error("WebSocket传输错误，sessionId: {}", session.getId(), exception);
        sessions.remove(session.getId());
    }

    /**
     * 向所有连接的客户端广播消息
     */
    public static void broadcastMessage(Map<String, Object> message) {
        log.debug("广播消息到 {} 个客户端", sessions.size());
        
        sessions.values().forEach(session -> {
            try {
                if (session.isOpen()) {
                    sendMessage(session, message);
                }
            } catch (Exception e) {
                log.error("发送消息失败，sessionId: {}", session.getId(), e);
            }
        });
    }

    /**
     * 向指定会话发送消息
     */
    private static void sendMessage(WebSocketSession session, Map<String, Object> message) throws IOException {
        String jsonMessage = objectMapper.writeValueAsString(message);
        session.sendMessage(new TextMessage(jsonMessage));
    }

    /**
     * 获取当前活跃连接数
     */
    public static int getActiveSessionCount() {
        return sessions.size();
    }
}
