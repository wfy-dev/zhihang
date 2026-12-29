package gzu.org.zhihangmanager.service;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import gzu.org.zhihangmanager.controller.admin.dto.QuestionDTO;
import gzu.org.zhihangmanager.controller.admin.dto.QuestionQueryDTO;
import gzu.org.zhihangmanager.domain.QuestionBank;

import java.util.List;

/**
 * 题库服务接口
 */
public interface QuestionBankService {

    /**
     * 分页查询题目列表
     */
    Page<QuestionBank> getQuestionList(QuestionQueryDTO queryDTO);

    /**
     * 根据ID获取题目详情
     */
    QuestionBank getQuestionById(Long questionId);

    /**
     * 新增题目
     */
    void addQuestion(QuestionDTO dto);

    /**
     * 更新题目
     */
    void updateQuestion(Long questionId, QuestionDTO dto);

    /**
     * 删除题目
     */
    void deleteQuestion(Long questionId);

    /**
     * 批量删除题目
     */
    void batchDeleteQuestions(List<Long> ids);

    /**
     * 获取所有分类列表
     */
    List<String> getAllCategories();
}
