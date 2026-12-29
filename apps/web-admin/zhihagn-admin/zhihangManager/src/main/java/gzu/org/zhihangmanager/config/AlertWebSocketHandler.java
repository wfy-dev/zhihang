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
 * 告警WebSocket处理器
 * 负责实时推送系统告警信息
 */
@Slf4j
public class AlertWebSocketHandler extends TextWebSocketHandler {

    private static final Map<String, WebSocketSession> sessions = new ConcurrentHashMap<>();
    private static final ObjectMapper objectMapper = new ObjectMapper();

    @Override
    public void afterConnectionEstablished(WebSocketSession session) throws Exception {
        String sessionId = session.getId();
        sessions.put(sessionId, session);
        log.info("告警WebSocket连接建立，sessionId: {}, 当前连接数: {}", sessionId, sessions.size());
    }

    @Override
    protected void handleTextMessage(WebSocketSession session, TextMessage message) throws Exception {
        log.debug("收到告警WebSocket消息: {}", message.getPayload());
    }

    @Override
    public void afterConnectionClosed(WebSocketSession session, CloseStatus status) throws Exception {
        String sessionId = session.getId();
        sessions.remove(sessionId);
        log.info("告警WebSocket连接关闭，sessionId: {}, 当前连接数: {}", sessionId, sessions.size());
    }

    @Override
    public void handleTransportError(WebSocketSession session, Throwable exception) throws Exception {
        log.error("告警WebSocket传输错误", exception);
        sessions.remove(session.getId());
    }

    /**
     * 广播告警消息
     */
    public static void broadcastAlert(Map<String, Object> alertMessage) {
        log.info("广播告警到 {} 个客户端", sessions.size());
        
        sessions.values().forEach(session -> {
            try {
                if (session.isOpen()) {
                    String jsonMessage = objectMapper.writeValueAsString(alertMessage);
                    session.sendMessage(new TextMessage(jsonMessage));
                }
            } catch (Exception e) {
                log.error("发送告警消息失败", e);
            }
        });
    }

    public static int getActiveSessionCount() {
        return sessions.size();
    }
}
