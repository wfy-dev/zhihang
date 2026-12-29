package gzu.org.zhihangmanager.service;

import gzu.org.zhihangmanager.controller.admin.dto.BatchCompanyAuditDTO;
import gzu.org.zhihangmanager.controller.admin.dto.CompanyAuditDTO;
import gzu.org.zhihangmanager.controller.admin.dto.CompanyQueryDTO;
import gzu.org.zhihangmanager.domain.Company;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.transaction.annotation.Transactional;

import java.util.Arrays;
import java.util.List;

import static org.junit.jupiter.api.Assertions.*;

/**
 * 企业资质审核服务单元测试
 */
@SpringBootTest
@Transactional
public class CompanyAdminServiceTest {

    @Autowired
    private CompanyAdminService companyAdminService;

    @Test
    public void testGetCompanyList() {
        CompanyQueryDTO queryDTO = new CompanyQueryDTO();
        queryDTO.setPageNum(1);
        queryDTO.setPageSize(10);
        
        Page<Company> page = companyAdminService.getCompanyList(queryDTO);
        
        assertNotNull(page);
        assertTrue(page.getSize() <= 10);
    }

    @Test
    public void testBatchAuditCompany() {
        BatchCompanyAuditDTO batchDTO = new BatchCompanyAuditDTO();
        batchDTO.setCompanyIds(Arrays.asList(201L, 202L));
        batchDTO.setAuditResult("approved");
        
        // 应该不抛出异常
        assertDoesNotThrow(() -> {
            companyAdminService.batchAuditCompany(batchDTO, 1L);
        });
    }

    @Test
    public void testAuditCompanyWithValidData() {
        CompanyAuditDTO auditDTO = new CompanyAuditDTO();
        auditDTO.setCompanyId(201L);
        auditDTO.setAction("approved");
        
        assertDoesNotThrow(() -> {
            companyAdminService.auditCompany(auditDTO, 1L);
        });
    }
}
