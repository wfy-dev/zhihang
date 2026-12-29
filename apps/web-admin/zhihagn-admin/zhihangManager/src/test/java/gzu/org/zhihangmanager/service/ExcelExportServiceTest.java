package gzu.org.zhihangmanager.service;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.mock.web.MockHttpServletResponse;

import java.util.Arrays;
import java.util.List;

import static org.junit.jupiter.api.Assertions.*;

/**
 * Excel导出服务单元测试
 */
@SpringBootTest
public class ExcelExportServiceTest {

    @Autowired
    private ExcelExportService excelExportService;

    @Test
    public void testExportExcel() {
        MockHttpServletResponse response = new MockHttpServletResponse();
        
        List<TestData> data = Arrays.asList(
            new TestData("测试1", 100),
            new TestData("测试2", 200)
        );
        
        assertDoesNotThrow(() -> {
            excelExportService.exportExcel(response, "测试文件", "测试Sheet", data, TestData.class);
        });
        
        assertEquals("application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", 
                     response.getContentType());
    }

    @Test
    public void testExportCsv() {
        MockHttpServletResponse response = new MockHttpServletResponse();
        
        List<TestData> data = Arrays.asList(
            new TestData("测试1", 100)
        );
        
        assertDoesNotThrow(() -> {
            excelExportService.exportCsv(response, "测试CSV", data, TestData.class);
        });
        
        assertEquals("text/csv;charset=utf-8", response.getContentType());
    }

    // 测试数据类
    public static class TestData {
        private String name;
        private Integer value;

        public TestData() {}

        public TestData(String name, Integer value) {
            this.name = name;
            this.value = value;
        }

        public String getName() { return name; }
        public void setName(String name) { this.name = name; }
        public Integer getValue() { return value; }
        public void setValue(Integer value) { this.value = value; }
    }
}
