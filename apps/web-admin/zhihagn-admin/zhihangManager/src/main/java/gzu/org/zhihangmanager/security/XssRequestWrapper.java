package gzu.org.zhihangmanager.security;

import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletRequestWrapper;
import org.jsoup.Jsoup;
import org.jsoup.safety.Safelist;

import java.util.HashMap;
import java.util.Map;

/**
 * XSS请求包装器
 * 对请求参数进行HTML清理，移除危险的HTML标签和脚本
 */
public class XssRequestWrapper extends HttpServletRequestWrapper {

    private static final Safelist SAFE_LIST = Safelist.relaxed()
            .addTags("iframe", "embed")
            .addAttributes(":all", "class", "style")
            .addProtocols("img", "src", "https", "http", "data");

    public XssRequestWrapper(HttpServletRequest request) {
        super(request);
    }

    @Override
    public String getParameter(String name) {
        String value = super.getParameter(name);
        return cleanXSS(value);
    }

    @Override
    public String[] getParameterValues(String name) {
        String[] values = super.getParameterValues(name);
        if (values == null) {
            return null;
        }
        String[] cleanedValues = new String[values.length];
        for (int i = 0; i < values.length; i++) {
            cleanedValues[i] = cleanXSS(values[i]);
        }
        return cleanedValues;
    }

    @Override
    public Map<String, String[]> getParameterMap() {
        Map<String, String[]> parameterMap = super.getParameterMap();
        Map<String, String[]> cleanedMap = new HashMap<>();
        
        for (Map.Entry<String, String[]> entry : parameterMap.entrySet()) {
            String[] values = entry.getValue();
            if (values != null) {
                String[] cleanedValues = new String[values.length];
                for (int i = 0; i < values.length; i++) {
                    cleanedValues[i] = cleanXSS(values[i]);
                }
                cleanedMap.put(entry.getKey(), cleanedValues);
            }
        }
        
        return cleanedMap;
    }

    @Override
    public String getHeader(String name) {
        String value = super.getHeader(name);
        return cleanXSS(value);
    }

    /**
     * 清理XSS攻击代码
     * @param value 原始值
     * @return 清理后的值
     */
    private String cleanXSS(String value) {
        if (value == null || value.isEmpty()) {
            return value;
        }

        // 使用Jsoup清理HTML，只保留安全的标签和属性
        String cleaned = Jsoup.clean(value, SAFE_LIST);
        
        // 进一步清理潜在的JavaScript事件处理器
        cleaned = cleaned.replaceAll("(?i)\\bon\\w+\\s*=", "");
        
        // 清理javascript:协议
        cleaned = cleaned.replaceAll("(?i)javascript\\s*:", "");
        
        // 清理vbscript:协议
        cleaned = cleaned.replaceAll("(?i)vbscript\\s*:", "");
        
        // 清理expression() CSS函数
        cleaned = cleaned.replaceAll("(?i)expression\\s*\\(", "");
        
        return cleaned.trim();
    }
}
