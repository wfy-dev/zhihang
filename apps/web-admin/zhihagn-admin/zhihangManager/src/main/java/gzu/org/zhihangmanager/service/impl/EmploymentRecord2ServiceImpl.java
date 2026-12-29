package gzu.org.zhihangmanager.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.alibaba.excel.EasyExcel;
import gzu.org.zhihangmanager.domain.EmploymentRecord2;
import gzu.org.zhihangmanager.mapper.EmploymentRecord2Mapper;
import gzu.org.zhihangmanager.service.EmploymentRecord2Service;
import lombok.RequiredArgsConstructor;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.multipart.MultipartFile;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.time.LocalDate;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * 就业人员详细服务台账服务实现类
 */
@Service
@RequiredArgsConstructor
public class EmploymentRecord2ServiceImpl implements EmploymentRecord2Service {

    private final EmploymentRecord2Mapper record2Mapper;
    private final JdbcTemplate jdbcTemplate;
    private static final DateTimeFormatter DATE_FORMATTER = DateTimeFormatter.ofPattern("yyyy-MM-dd");

    @Override
    @Transactional
    public Map<String, Object> importData(MultipartFile file) {
        Map<String, Object> result = new HashMap<>();
        int successCount = 0;
        int failCount = 0;
        
        try {
            List<String[]> rows = readDataRows(file);
            if (rows.isEmpty()) {
                result.put("success", false);
                result.put("message", "文件为空");
                return result;
            }
            
            for (String[] fields : rows) {
                try {
                    if (fields.length < 4) {
                        failCount++;
                        continue;
                    }
                    
                    EmploymentRecord2 record = new EmploymentRecord2();
                    record.setName(fields[0].trim());
                    
                    // 证件类型和身份证号
                    if (fields.length > 1 && !fields[1].trim().isEmpty()) {
                        record.setCertificateType(Integer.parseInt(fields[1].trim()));
                    }
                    if (fields.length > 2) record.setIdCard(fields[2].trim());
                    if (fields.length > 3 && !fields[3].trim().isEmpty()) {
                        record.setGender(Integer.parseInt(fields[3].trim()));
                    }
                    
                    // 教育背景字段
                    if (fields.length > 4) record.setEduDegree(fields[4].trim());
                    if (fields.length > 5) record.setEduSchool(fields[5].trim());
                    if (fields.length > 6) record.setEduSubject(fields[6].trim());
                    if (fields.length > 7 && !fields[7].trim().isEmpty()) {
                        try {
                            record.setGraduationDate(LocalDate.parse(fields[7].trim(), DATE_FORMATTER));
                        } catch (Exception e) {
                            // 日期格式错误，忽略
                        }
                    }
                    
                    // 劳动力状态等字段
                    if (fields.length > 8 && !fields[8].trim().isEmpty()) {
                        record.setLabourIs(Integer.parseInt(fields[8].trim()));
                    }
                    if (fields.length > 9 && !fields[9].trim().isEmpty()) {
                        record.setCollegesIs(Integer.parseInt(fields[9].trim()));
                    }
                    if (fields.length > 10 && !fields[10].trim().isEmpty()) {
                        record.setUrbanHardObtEmptIs(Integer.parseInt(fields[10].trim()));
                    }
                    if (fields.length > 11 && !fields[11].trim().isEmpty()) {
                        record.setDjsyIs(Integer.parseInt(fields[11].trim()));
                    }
                    if (fields.length > 12 && !fields[12].trim().isEmpty()) {
                        record.setInsureIs(Integer.parseInt(fields[12].trim()));
                    }
                    
                    // 安置机构相关字段
                    if (fields.length > 13 && !fields[13].trim().isEmpty()) {
                        record.setInsitutionsAccepted(Integer.parseInt(fields[13].trim()));
                    }
                    if (fields.length > 14) record.setInsitutions(fields[14].trim());
                    if (fields.length > 15 && !fields[15].trim().isEmpty()) {
                        try {
                            record.setInsitutionsDate(LocalDate.parse(fields[15].trim(), DATE_FORMATTER));
                        } catch (Exception e) {
                            // 日期格式错误，忽略
                        }
                    }
                    
                    // 其他字段
                    if (fields.length > 16) record.setSpecialSkill(fields[16].trim());
                    if (fields.length > 17) record.setObtEmptService(fields[17].trim());
                    if (fields.length > 18 && !fields[18].trim().isEmpty()) {
                        record.setObtEmptStatus(Integer.parseInt(fields[18].trim()));
                    }
                    if (fields.length > 19) record.setObtEmptCompany(fields[19].trim());
                    if (fields.length > 20 && !fields[20].trim().isEmpty()) {
                        record.setObtEmptWay(Integer.parseInt(fields[20].trim()));
                    }
                    
                    // 求职意向字段（整数编码）
                    if (fields.length > 21 && !fields[21].trim().isEmpty()) {
                        record.setDesireEmptWay(Integer.parseInt(fields[21].trim()));
                    }
                    if (fields.length > 22 && !fields[22].trim().isEmpty()) {
                        record.setDesireCategory(Integer.parseInt(fields[22].trim()));
                    }
                    if (fields.length > 23 && !fields[23].trim().isEmpty()) {
                        record.setDesireJobType(Integer.parseInt(fields[23].trim()));
                    }
                    if (fields.length > 24 && !fields[24].trim().isEmpty()) {
                        record.setDesireSalary(Integer.parseInt(fields[24].trim()));
                    }
                    
                    record2Mapper.insert(record);
                    successCount++;
                } catch (Exception e) {
                    failCount++;
                    e.printStackTrace();
                }
            }
            
            result.put("success", true);
            result.put("successCount", successCount);
            result.put("failCount", failCount);
            result.put("message", "导入完成");
            
        } catch (Exception e) {
            result.put("success", false);
            result.put("message", "导入失败: " + e.getMessage());
        }
        
        return result;
    }

    private List<String[]> readDataRows(MultipartFile file) throws IOException {
        String filename = file.getOriginalFilename();
        String lowerName = filename == null ? "" : filename.toLowerCase();
        if (lowerName.endsWith(".xlsx") || lowerName.endsWith(".xls")) {
            return readExcelRows(file);
        }
        return readCsvRows(file);
    }

    private List<String[]> readExcelRows(MultipartFile file) throws IOException {
        List<Map<Integer, String>> excelRows = EasyExcel.read(file.getInputStream())
                .sheet()
                .headRowNumber(1)
                .doReadSync();
        List<String[]> rows = new ArrayList<>();
        for (Map<Integer, String> row : excelRows) {
            int maxColumn = row.keySet().stream().mapToInt(Integer::intValue).max().orElse(-1);
            String[] fields = new String[maxColumn + 1];
            for (int i = 0; i <= maxColumn; i++) {
                fields[i] = row.getOrDefault(i, "").trim();
            }
            rows.add(fields);
        }
        return rows;
    }

    private List<String[]> readCsvRows(MultipartFile file) throws IOException {
        List<String[]> rows = new ArrayList<>();
        try (BufferedReader reader = new BufferedReader(new InputStreamReader(file.getInputStream(), StandardCharsets.UTF_8))) {
            String header = reader.readLine();
            if (header == null) {
                return rows;
            }
            String line;
            while ((line = reader.readLine()) != null) {
                rows.add(line.split(",", -1));
            }
        }
        return rows;
    }

    @Override
    public Page<EmploymentRecord2> getPage(Integer pageNum, Integer pageSize, String keyword,
                                           Integer djsyIs, Integer urbanHardObtEmptIs) {
        Page<EmploymentRecord2> page = new Page<>(pageNum, pageSize);
        LambdaQueryWrapper<EmploymentRecord2> wrapper = new LambdaQueryWrapper<>();
        
        // 关键词搜索（姓名/身份证/手机号/院校/专业）
        if (keyword != null && !keyword.isEmpty()) {
            wrapper.and(w -> w.like(EmploymentRecord2::getName, keyword)
                    .or().like(EmploymentRecord2::getIdCard, keyword)
                    .or().like(EmploymentRecord2::getPhone, keyword)
                    .or().like(EmploymentRecord2::getEduSchool, keyword)
                    .or().like(EmploymentRecord2::getEduSubject, keyword));
        }
        
        // 是否登记失业筛选
        if (djsyIs != null) {
            wrapper.eq(EmploymentRecord2::getDjsyIs, djsyIs);
        }
        
        // 是否困难人员筛选
        if (urbanHardObtEmptIs != null) {
            wrapper.eq(EmploymentRecord2::getUrbanHardObtEmptIs, urbanHardObtEmptIs);
        }
        
        wrapper.orderByDesc(EmploymentRecord2::getId);
        return record2Mapper.selectPage(page, wrapper);
    }

    @Override
    @Transactional
    public Map<String, Object> matchUsers() {
        Map<String, Object> result = new HashMap<>();
        
        try {
            // 通过身份证号匹配
            String sql1 = """
                UPDATE employment_record_2 e2
                SET user_id = u.user_id
                FROM users u
                WHERE e2.id_card = u.idcard
                  AND e2.user_id IS NULL
                """;
            int count1 = jdbcTemplate.update(sql1);
            
            // 通过手机号匹配（如果身份证没匹配上）
            String sql2 = """
                UPDATE employment_record_2 e2
                SET user_id = u.user_id
                FROM users u
                WHERE e2.phone = u.phone
                  AND e2.user_id IS NULL
                """;
            int count2 = jdbcTemplate.update(sql2);
            
            result.put("success", true);
            result.put("matchedByIdcard", count1);
            result.put("matchedByPhone", count2);
            result.put("totalMatched", count1 + count2);
            result.put("message", "用户匹配完成");
            
        } catch (Exception e) {
            result.put("success", false);
            result.put("message", "匹配失败: " + e.getMessage());
        }
        
        return result;
    }
}
