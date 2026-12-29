package gzu.org.zhihangmanager.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.controller.admin.dto.QuestionDTO;
import gzu.org.zhihangmanager.controller.admin.dto.QuestionQueryDTO;
import gzu.org.zhihangmanager.domain.QuestionBank;
import gzu.org.zhihangmanager.mapper.QuestionBankMapper;
import gzu.org.zhihangmanager.service.QuestionBankService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;
import java.util.List;
import java.util.stream.Collectors;

/**
 * 题库服务实现类
 */
@Slf4j
@Service
@RequiredArgsConstructor
public class QuestionBankServiceImpl implements QuestionBankService {

    private final QuestionBankMapper questionBankMapper;

    @Override
    public Page<QuestionBank> getQuestionList(QuestionQueryDTO queryDTO) {
        Page<QuestionBank> page = new Page<>(queryDTO.getPageNum(), queryDTO.getPageSize());

        LambdaQueryWrapper<QuestionBank> wrapper = new LambdaQueryWrapper<>();

        // 按分类筛选
        if (queryDTO.getCategory() != null && !queryDTO.getCategory().isEmpty()) {
            wrapper.eq(QuestionBank::getCategory, queryDTO.getCategory());
        }

        // 按难度筛选
        if (queryDTO.getDifficulty() != null) {
            wrapper.eq(QuestionBank::getDifficulty, queryDTO.getDifficulty());
        }

        // 关键词搜索（题目内容）
        if (queryDTO.getKeyword() != null && !queryDTO.getKeyword().isEmpty()) {
            wrapper.like(QuestionBank::getQuestionText, queryDTO.getKeyword());
        }

        // 按创建时间倒序
        wrapper.orderByDesc(QuestionBank::getCreatedAt);

        return questionBankMapper.selectPage(page, wrapper);
    }

    @Override
    public QuestionBank getQuestionById(Long questionId) {
        QuestionBank question = questionBankMapper.selectById(questionId);
        if (question == null) {
            throw new IllegalArgumentException("题目不存在，ID: " + questionId);
        }
        return question;
    }

    @Override
    public void addQuestion(QuestionDTO dto) {
        QuestionBank question = new QuestionBank();
        question.setCategory(dto.getCategory());
        question.setDifficulty(dto.getDifficulty());
        question.setQuestionText(dto.getQuestionText());
        question.setReferenceAnswer(dto.getReferenceAnswer());
        question.setUsageCount(0);

        // 手动设置创建和更新时间，作为自动填充的备用方案
        question.setCreatedAt(LocalDateTime.now());
        question.setUpdatedAt(LocalDateTime.now());

        questionBankMapper.insert(question);
        log.info("新增题目成功，ID: {}", question.getQuestionId());
    }

    @Override
    public void updateQuestion(Long questionId, QuestionDTO dto) {
        QuestionBank question = questionBankMapper.selectById(questionId);
        if (question == null) {
            throw new IllegalArgumentException("题目不存在，ID: " + questionId);
        }

        question.setCategory(dto.getCategory());
        question.setDifficulty(dto.getDifficulty());
        question.setQuestionText(dto.getQuestionText());
        question.setReferenceAnswer(dto.getReferenceAnswer());

        // 手动设置更新时间
        question.setUpdatedAt(LocalDateTime.now());

        questionBankMapper.updateById(question);
        log.info("更新题目成功，ID: {}", questionId);
    }

    @Override
    @Transactional
    public void deleteQuestion(Long questionId) {
        QuestionBank question = questionBankMapper.selectById(questionId);
        if (question == null) {
            throw new IllegalArgumentException("题目不存在，ID: " + questionId);
        }

        questionBankMapper.deleteById(questionId);
        log.info("删除题目成功，ID: {}", questionId);
    }

    @Override
    @Transactional
    public void batchDeleteQuestions(List<Long> ids) {
        if (ids == null || ids.isEmpty()) {
            throw new IllegalArgumentException("删除ID列表不能为空");
        }

        int count = questionBankMapper.deleteBatchIds(ids);
        log.info("批量删除题目成功，删除数量: {}", count);
    }

    @Override
    public List<String> getAllCategories() {
        LambdaQueryWrapper<QuestionBank> wrapper = new LambdaQueryWrapper<>();
        wrapper.select(QuestionBank::getCategory)
               .groupBy(QuestionBank::getCategory);

        List<QuestionBank> questions = questionBankMapper.selectList(wrapper);
        return questions.stream()
                .map(QuestionBank::getCategory)
                .distinct()
                .collect(Collectors.toList());
    }
}
