package gzu.org.zhihangmanager.service;

import com.alibaba.excel.EasyExcel;
import jakarta.servlet.http.HttpServletResponse;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;

import java.io.IOException;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.util.List;

/**
 * Excel导出服务
 */
@Slf4j
@Service
public class ExcelExportService {

    /**
     * 导出Excel文件
     *
     * @param response HTTP响应对象
     * @param fileName 文件名（不含扩展名）
     * @param sheetName 工作表名称
     * @param data 数据列表
     * @param clazz 数据类型（需要包含@ExcelProperty注解）
     * @param <T> 数据类型泛型
     */
    public <T> void exportExcel(HttpServletResponse response, String fileName, String sheetName, List<T> data, Class<T> clazz) {
        try {
            // 设置响应头
            response.setContentType("application/vnd.openxmlformats-officedocument.spreadsheetml.sheet");
            response.setCharacterEncoding("utf-8");
            
            // 文件名URL编码，防止中文乱码
            String encodedFileName = URLEncoder.encode(fileName, StandardCharsets.UTF_8).replaceAll("\\+", "%20");
            response.setHeader("Content-disposition", "attachment;filename*=utf-8''" + encodedFileName + ".xlsx");
            
            // 使用EasyExcel导出
            EasyExcel.write(response.getOutputStream(), clazz)
                    .sheet(sheetName)
                    .doWrite(data);
            
            log.info("Excel导出成功: {}, 记录数: {}", fileName, data.size());
        } catch (IOException e) {
            log.error("Excel导出失败: {}", fileName, e);
            throw new RuntimeException("Excel导出失败: " + e.getMessage());
        }
    }

    /**
     * 导出CSV文件
     *
     * @param response HTTP响应对象
     * @param fileName 文件名（不含扩展名）
     * @param data 数据列表
     * @param clazz 数据类型（需要包含@ExcelProperty注解）
     * @param <T> 数据类型泛型
     */
    public <T> void exportCsv(HttpServletResponse response, String fileName, List<T> data, Class<T> clazz) {
        try {
            // 设置响应头
            response.setContentType("text/csv;charset=utf-8");
            response.setCharacterEncoding("utf-8");
            
            // 文件名URL编码
            String encodedFileName = URLEncoder.encode(fileName, StandardCharsets.UTF_8).replaceAll("\\+", "%20");
            response.setHeader("Content-disposition", "attachment;filename*=utf-8''" + encodedFileName + ".csv");
            
            // 使用EasyExcel导出CSV
            EasyExcel.write(response.getOutputStream(), clazz)
                    .excelType(com.alibaba.excel.support.ExcelTypeEnum.CSV)
                    .sheet()
                    .doWrite(data);
            
            log.info("CSV导出成功: {}, 记录数: {}", fileName, data.size());
        } catch (IOException e) {
            log.error("CSV导出失败: {}", fileName, e);
            throw new RuntimeException("CSV导出失败: " + e.getMessage());
        }
    }
}
