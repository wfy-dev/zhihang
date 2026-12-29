package gzu.org.zhihangmanager.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.alibaba.excel.EasyExcel;
import gzu.org.zhihangmanager.domain.EmploymentRecord1;
import gzu.org.zhihangmanager.mapper.EmploymentRecord1Mapper;
import gzu.org.zhihangmanager.service.EmploymentRecord1Service;
import lombok.RequiredArgsConstructor;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.multipart.MultipartFile;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * 就业人员基础台账服务实现类
 */
@Service
@RequiredArgsConstructor
public class EmploymentRecord1ServiceImpl implements EmploymentRecord1Service {

    private final EmploymentRecord1Mapper record1Mapper;
    private final JdbcTemplate jdbcTemplate;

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
                    
                    EmploymentRecord1 record = new EmploymentRecord1();
                    record.setId(Long.parseLong(fields[0].trim()));
                    record.setName(fields[1].trim());
                    record.setIdcardNumber(fields[2].trim());
                    record.setPhone(fields[3].trim());
                    
                    if (fields.length > 4 && !fields[4].trim().isEmpty()) {
                        record.setLabourForceFlag(Integer.parseInt(fields[4].trim()));
                    }
                    if (fields.length > 5 && !fields[5].trim().isEmpty()) {
                        record.setEmployedFlag(Integer.parseInt(fields[5].trim()));
                    }
                    if (fields.length > 6) record.setEmploymentWay(fields[6].trim());
                    if (fields.length > 7) record.setEmploymentCompanyName(fields[7].trim());
                    if (fields.length > 8) record.setEmploymentAddress(fields[8].trim());
                    if (fields.length > 9) record.setEducationDegree(fields[9].trim());
                    if (fields.length > 10) record.setFlexibleEmploymentWay(fields[10].trim());
                    if (fields.length > 11) record.setQuitLabourMarketReason(fields[11].trim());
                    if (fields.length > 12) record.setUnemployedReason(fields[12].trim());
                    if (fields.length > 13 && !fields[13].trim().isEmpty()) {
                        record.setWillingnessToTrainFlag(Integer.parseInt(fields[13].trim()));
                    }
                    
                    record1Mapper.insert(record);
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
    public Page<EmploymentRecord1> getPage(Integer pageNum, Integer pageSize, String keyword,
                                           Integer labourForceFlag, Integer employedFlag) {
        Page<EmploymentRecord1> page = new Page<>(pageNum, pageSize);
        LambdaQueryWrapper<EmploymentRecord1> wrapper = new LambdaQueryWrapper<>();
        
        // 关键词搜索（姓名/身份证/手机号）
        if (keyword != null && !keyword.isEmpty()) {
            wrapper.and(w -> w.like(EmploymentRecord1::getName, keyword)
                    .or().like(EmploymentRecord1::getIdcardNumber, keyword)
                    .or().like(EmploymentRecord1::getPhone, keyword));
        }
        
        // 劳动力状态筛选
        if (labourForceFlag != null) {
            wrapper.eq(EmploymentRecord1::getLabourForceFlag, labourForceFlag);
        }
        
        // 就业状态筛选
        if (employedFlag != null) {
            wrapper.eq(EmploymentRecord1::getEmployedFlag, employedFlag);
        }
        
        wrapper.orderByDesc(EmploymentRecord1::getId);
        return record1Mapper.selectPage(page, wrapper);
    }

    @Override
    @Transactional
    public Map<String, Object> matchUsers() {
        Map<String, Object> result = new HashMap<>();
        
        try {
            // 通过身份证号匹配
            String sql1 = """
                UPDATE employment_record_1 e1
                SET user_id = u.user_id
                FROM users u
                WHERE e1.idcard_number = u.idcard
                  AND e1.user_id IS NULL
                """;
            int count1 = jdbcTemplate.update(sql1);
            
            // 通过手机号匹配（如果身份证没匹配上）
            String sql2 = """
                UPDATE employment_record_1 e1
                SET user_id = u.user_id
                FROM users u
                WHERE e1.phone = u.phone
                  AND e1.user_id IS NULL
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
