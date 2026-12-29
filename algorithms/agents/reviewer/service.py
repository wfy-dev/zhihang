"""
面试评审Agent - 严格的四维度扣分制评分系统

核心原则：
1. 绝对零容忍无意义字符、乱输、敷衍回答
2. 采取扣分制而非加分制（默认0分，只有答对考点才给分）
3. 字数多不代表高分，如果全是废话应给予极低评价
4. 必须指出缺失的核心概念
"""
from __future__ import annotations

import logging
from typing import Any, List, Optional
from datetime import datetime, timezone

from .models import (
    DimensionScore,
    InterviewReport,
    QuestionEvaluation,
)

logger = logging.getLogger(__name__)


# 核心技术关键词映射表（岗位 -> 技能 -> 关键词列表）
TECH_KEYWORDS_MAP = {
    "后端开发": {
        "python": ["django", "flask", "fastapi", "asyncio", "装饰器", "生成器", "GIL"],
        "java": ["spring", "mybatis", "jvm", "多线程", "并发", "gc", "反射"],
        "mysql": ["索引", "事务", "隔离级别", "慢查询", "explain", "联合索引"],
        "redis": ["缓存穿透", "雪崩", "击穿", "持久化", "集群", "哨兵"],
        "docker": ["镜像", "容器", "compose", "kubernetes", "部署"],
    },
    "前端开发": {
        "vue": ["响应式", "双向绑定", "虚拟dom", "组件通信", "vuex", "生命周期"],
        "react": ["hooks", "jsx", "状态管理", "redux", "fiber", "diff算法"],
        "javascript": ["闭包", "原型链", "事件循环", "promise", "async/await"],
        "css": ["flexbox", "grid", "盒模型", "选择器优先级", "动画"],
    },
    "算法工程师": {
        "机器学习": ["过拟合", "正则化", "梯度下降", "损失函数", "交叉验证"],
        "深度学习": ["反向传播", "激活函数", "dropout", "batchnorm", "优化器"],
        "nlp": ["transformer", "attention", "bert", "词向量", "seq2seq"],
        "pytorch": ["autograd", "tensor", "dataloader", "module", "optimizer"],
    },
}


class ReviewAgent:
    """
    面试评审Agent - 负责严格打分
    
    使用LLM + NLP技术进行多维度评分
    """

    def __init__(self):
        self._llm_client = None

    async def evaluate_answer(
        self,
        question: str,
        user_answer: str,
        job_title: str,
        expected_keywords: Optional[List[str]] = None,
    ) -> InterviewReport:
        """
        评估单个问题的回答
        
        Args:
            question: 面试问题
            user_answer: 用户回答
            job_title: 目标岗位
            expected_keywords: 期望的核心关键词列表
            
        Returns:
            详细的评分报告
        """
        # 1. 预处理：检测无效回答
        if self._is_invalid_answer(user_answer):
            return self._generate_zero_score_report("回答内容无效或过于简短")

        # 2. 提取岗位相关关键词
        job_keywords = self._extract_job_keywords(job_title)
        all_keywords = set(job_keywords + (expected_keywords or []))

        # 3. 计算语义相似度（TODO: 集成Embedding模型）
        semantic_similarity = await self._calculate_semantic_similarity(
            question, user_answer
        )

        # 4. 关键词匹配分析
        keywords_found, keywords_missing = self._analyze_keywords(
            user_answer, all_keywords
        )
        keyword_coverage = len(keywords_found) / len(all_keywords) if all_keywords else 0.0

        # 5. 四维度评分
        relevance_score = self._score_relevance(question, user_answer, semantic_similarity)
        professionalism_score = self._score_professionalism(
            user_answer, keywords_found, keywords_missing, keyword_coverage
        )
        structure_score = self._score_structure(user_answer)
        completeness_score = self._score_completeness(
            user_answer, keywords_found, all_keywords
        )

        # 6. 计算总分
        total_score = round(
            relevance_score.score
            + professionalism_score.score
            + structure_score.score
            + completeness_score.score,
            1,
        )

        # 7. 熔断机制：如果语义相似度过低或关键词覆盖率为0，强制降分
        if semantic_similarity < 0.15:
            # 语义相似度极低，判定为答非所问，直接归零
            logger.warning(
                f"熔断触发：语义相似度过低 ({semantic_similarity:.3f} < 0.15)，分数归零"
            )
            total_score = 0.0
        elif keyword_coverage == 0.0 and len(all_keywords) > 5 and len(keywords_found) == 0:
            # 完全没有命中任何核心技术关键词（且期望关键词>5个），最高不超过15分
            logger.warning(
                f"熔断触发：关键词覆盖率0%，限制最高15分 (缺失关键词: {keywords_missing[:5]})"
            )
            total_score = min(total_score, 15.0)
        elif semantic_similarity < 0.25 and keyword_coverage < 0.1 and len(keywords_found) <= 1:
            # 双重低分：相似度低且关键词极少，最高不超过20分
            logger.warning(
                f"熔断触发：相似度({semantic_similarity:.3f})和关键词覆盖率({keyword_coverage:.2f})双低，限制最高20分"
            )
            total_score = min(total_score, 20.0)

        # 8. 生成总结和改进建议
        summary = self._generate_summary(
            total_score,
            [relevance_score, professionalism_score, structure_score, completeness_score],
        )
        suggestions = self._generate_suggestions(
            keywords_missing,
            [relevance_score, professionalism_score, structure_score, completeness_score],
        )

        return InterviewReport(
            relevance=relevance_score,
            professionalism=professionalism_score,
            structure=structure_score,
            completeness=completeness_score,
            total_score=total_score,
            summary=summary,
            improvement_suggestions=suggestions,
            semantic_similarity=semantic_similarity,
            keyword_coverage=keyword_coverage,
        )

    def _is_invalid_answer(self, answer: str) -> bool:
        """检测无效回答（乱输、过于简短、无意义字符）
        
        严格检测规则：
        1. 长度不足（<10字符）
        2. 重复字符过多（如"把把把把把"、"aaaaaa"）
        3. 纯数字序列（如"4444"、"123456789"）
        4. 纯语气词/无意义词（如"哈哈"、"呵呵"）
        5. 重复模式检测（如"题把题把题把"）
        """
        if not answer or not isinstance(answer, str):
            return True

        # 去除空白后长度不足
        cleaned = answer.strip()
        if len(cleaned) < 10:
            logger.debug(f"无效回答检测：长度不足 (<10字符): '{cleaned}'")
            return True

        # 检测重复字符过多（如"aaaaaa"、"把把把把把"）
        unique_chars = len(set(cleaned))
        repetition_ratio = unique_chars / len(cleaned) if len(cleaned) > 0 else 0
        if repetition_ratio < 0.2:
            logger.debug(f"无效回答检测：重复字符过多 (独特字符比例={repetition_ratio:.2f}): '{cleaned}'")
            return True

        # 检测纯数字序列（如"4444"、"123456789"）
        import re
        digits_only = re.sub(r'[\d\s]+', '', cleaned)
        if len(digits_only) < 5:
            logger.debug(f"无效回答检测：纯数字序列: '{cleaned}'")
            return True

        # 检测无意义内容（纯标点、纯语气词等）
        meaningful = re.sub(r'[\s\W\d]', '', cleaned)
        if len(meaningful) < 5:
            logger.debug(f"无效回答检测：无实质内容: '{cleaned}'")
            return True

        # 检测常见无意义词汇
        meaningless_words = [
            '哈哈', '呵呵', '嗯嗯', '啊啊', '好的', '不知道', '随便',
            'hhh', 'xxx', 'aaa', 'bbb', '111', '000',
        ]
        if cleaned in meaningless_words:
            logger.debug(f"无效回答检测：无意义词汇: '{cleaned}'")
            return True

        # 检测重复模式（仅对短文本生效，长文本允许技术术语重复）
        if len(cleaned) < 100:
            # 只对短文本（<100字符）进行严格的重复模式检测
            for pattern_len in range(2, min(11, len(cleaned) // 2)):
                for start_idx in range(len(cleaned) - pattern_len * 2 + 1):
                    pattern = cleaned[start_idx:start_idx + pattern_len]
                    # 计算该模式在文本中出现的次数
                    occurrences = cleaned.count(pattern)
                    # 如果某个短模式出现4次以上（提高阈值），判定为重复
                    if occurrences >= 4 and len(pattern) <= 8:
                        logger.debug(f"无效回答检测：重复模式 '{pattern}' (出现{occurrences}次): '{cleaned}'")
                        return True
        else:
            # 对长文本（>=100字符），只检测极端重复情况
            unique_chars = len(set(cleaned))
            if unique_chars / len(cleaned) < 0.1:
                # 独特字符比例极低，说明是大量重复
                logger.debug(f"无效回答检测：长文本但独特字符比例极低: {unique_chars}/{len(cleaned)}")
                return True

        return False

    def _generate_zero_score_report(self, reason: str) -> InterviewReport:
        """生成零分报告"""
        zero_dimension = DimensionScore(
            score=0.0,
            reason=reason,
            keywords_found=[],
            keywords_missing=["所有核心技术点均未覆盖"],
        )

        return InterviewReport(
            relevance=zero_dimension,
            professionalism=zero_dimension,
            structure=zero_dimension,
            completeness=zero_dimension,
            total_score=0.0,
            summary=f"回答无效：{reason}。请认真作答，提供具体的技术细节和项目经验。",
            improvement_suggestions=[
                "仔细阅读问题，确保理解题意后再作答",
                "提供具体的技术实现细节，避免空泛描述",
                "使用STAR原则组织回答：情境(Situation)、任务(Task)、行动(Action)、结果(Result)",
            ],
            semantic_similarity=0.0,
            keyword_coverage=0.0,
        )

    def _extract_job_keywords(self, job_title: str) -> List[str]:
        """提取岗位相关的核心技术关键词
        
        支持多语言技术栈和等价技术概念
        """
        title_lower = job_title.lower()
        keywords = []

        # 后端开发 - 支持多种技术栈
        if "后端" in title_lower or "backend" in title_lower or "python" in title_lower or "java" in title_lower:
            # Java技术栈
            keywords.extend([
                "spring", "springboot", "mybatis", "jvm", "多线程", "并发", 
                "mysql", "索引", "事务", "redis", "缓存", "分布式"
            ])
            # Python技术栈
            keywords.extend([
                "django", "flask", "fastapi", "asyncio", "装饰器", "生成器"
            ])
            # 通用后端概念
            keywords.extend([
                "api", "微服务", "消息队列", "docker", "kubernetes", "性能优化"
            ])
        
        # 前端开发
        elif "前端" in title_lower or "frontend" in title_lower or "react" in title_lower or "vue" in title_lower:
            keywords.extend([
                "vue", "react", "angular", "javascript", "typescript", "html", "css",
                "响应式", "组件化", "状态管理", "webpack", "vite"
            ])
        
        # 算法工程师
        elif "算法" in title_lower or "ai" in title_lower or "ml" in title_lower:
            keywords.extend([
                "机器学习", "深度学习", "pytorch", "tensorflow", "transformer",
                "nlp", "cv", "推荐系统", "特征工程", "模型训练"
            ])
        
        # 如果没有匹配到特定岗位，返回通用关键词
        if not keywords:
            keywords = ["需求分析", "技术方案", "代码实现", "测试验证", "性能优化"]

        # 去重并限制数量
        return list(set(keywords))[:20]

    async def _calculate_semantic_similarity(
        self, question: str, answer: str
    ) -> float:
        """
        计算问题与回答的语义相似度
        
        使用sentence-transformers的预训练多语言模型进行向量化，
        然后计算余弦相似度。
        
        Args:
            question: 面试问题
            answer: 用户回答
            
        Returns:
            相似度分数 [0, 1]
        """
        try:
            from algorithms.agents.common.embedding_service import compute_text_similarity
            
            # 使用真实的Embedding模型计算相似度
            similarity = compute_text_similarity(question, answer)
            
            logger.debug(f"语义相似度计算: question='{question[:30]}...', similarity={similarity:.3f}")
            return similarity
            
        except Exception as e:
            logger.warning(f"Embedding相似度计算失败，使用默认值0.5: {e}")
            # 降级处理：返回中等相似度
            return 0.5

    def _analyze_keywords(
        self, answer: str, expected_keywords: set
    ) -> tuple[List[str], List[str]]:
        """分析回答中出现的和缺失的关键词
        
        支持同义词和等价技术概念的匹配
        """
        answer_lower = answer.lower()
        found = []
        missing = []

        # 定义技术同义词映射表（用于识别等价概念）
        synonym_map = {
            # Spring生态等价词
            "spring": ["spring", "springboot", "spring boot", "spring cloud"],
            "springboot": ["spring", "springboot", "spring boot"],
            
            # ORM框架等价词
            "mybatis": ["mybatis", "mybatis-plus", "orm", "持久层"],
            
            # 缓存相关
            "redis": ["redis", "缓存", "cache", "分布式缓存"],
            "缓存": ["redis", "缓存", "cache", "本地缓存", "分布式缓存"],
            
            # AOP/装饰器模式
            "装饰器": ["装饰器", "aop", "切面", "拦截器", "filter"],
            "aop": ["装饰器", "aop", "切面", "面向切面"],
            
            # 性能优化相关
            "性能优化": ["性能优化", "qps", "tps", "吞吐量", "响应时间", "延迟"],
            "qps": ["qps", "tps", "并发量", "吞吐量"],
            
            # 数据库相关
            "索引": ["索引", "index", "联合索引", "覆盖索引"],
            "事务": ["事务", "transaction", "隔离级别", "acid"],
            
            # 微服务相关
            "微服务": ["微服务", "microservice", "dubbo", "spring cloud"],
            "分布式": ["分布式", "集群", "高可用", "负载均衡"],
            
            # 容器化
            "docker": ["docker", "容器", "container", "镜像"],
            "kubernetes": ["kubernetes", "k8s", "编排", "pod"],
        }

        for keyword in expected_keywords:
            # 直接匹配
            if keyword.lower() in answer_lower:
                found.append(keyword)
                continue
            
            # 同义词匹配
            synonyms = synonym_map.get(keyword.lower(), [])
            matched_synonym = None
            for synonym in synonyms:
                if synonym in answer_lower:
                    matched_synonym = synonym
                    break
            
            if matched_synonym:
                found.append(f"{keyword} (via '{matched_synonym}')")
            else:
                missing.append(keyword)

        return found, missing

    def _score_relevance(
        self, question: str, answer: str, semantic_similarity: float
    ) -> DimensionScore:
        """
        相关性评分 (0-25分)
        
        基于语义相似度和回答与问题的关联程度
        """
        base_score = semantic_similarity * 25.0

        # 扣分项
        deductions = []
        reasons = []

        # 检查是否答非所问
        if semantic_similarity < 0.3:
            deductions.append(15.0)
            reasons.append("回答与问题关联性极弱，疑似答非所问")

        if semantic_similarity < 0.5:
            deductions.append(8.0)
            reasons.append("回答偏离问题核心，未抓住关键点")

        # 计算最终得分
        final_score = max(0.0, base_score - sum(deductions))

        reason_text = f"语义相似度{semantic_similarity:.2f}。"
        if reasons:
            reason_text += "；".join(reasons)
        else:
            reason_text += "回答基本切题。"

        return DimensionScore(
            score=round(final_score, 1),
            reason=reason_text,
            keywords_found=[],
            keywords_missing=[],
        )

    def _score_professionalism(
        self,
        answer: str,
        keywords_found: List[str],
        keywords_missing: List[str],
        keyword_coverage: float,
    ) -> DimensionScore:
        """
        专业度评分 (0-25分)
        
        基于核心技术关键词的覆盖率和回答质量
        """
        # 基础分：每个关键词5分，最多25分
        base_score = min(len(keywords_found) * 5, 25.0)

        # 加分项：检测到量化数据、具体案例等
        bonus = 0.0
        import re
        if re.search(r'\d+%', answer) or re.search(r'\d+\s*(倍|倍率|提升|降低)', answer):
            bonus += 3.0  # 有量化数据
        if any(word in answer for word in ['项目', '案例', '实战', '落地', '实施']):
            bonus += 2.0  # 有实际案例
        
        # 扣分项（适度放宽）
        deductions = []
        reasons = []

        if keyword_coverage < 0.1 and len(keywords_found) == 0:
            # 完全没有命中任何关键词才扣分
            deductions.append(10.0)
            reasons.append("未检测到核心技术关键词")
        elif keyword_coverage < 0.2 and len(keywords_found) < 3:
            # 覆盖率低且关键词少于3个
            deductions.append(5.0)
            reasons.append(f"核心技术点覆盖不足({len(keywords_found)}个)")

        # 计算最终得分（基础分 + 加分 - 扣分）
        final_score = max(0.0, min(25.0, base_score + bonus - sum(deductions)))

        reason_text = f"检测到{len(keywords_found)}个核心关键词"
        if keywords_found[:3]:
            reason_text += f"({', '.join(keywords_found[:3])})"
        if bonus > 0:
            reason_text += f"，获得{bonus}分加分（量化数据/实际案例）"
        if reasons:
            reason_text += "；" + "；".join(reasons)

        return DimensionScore(
            score=round(final_score, 1),
            reason=reason_text,
            keywords_found=keywords_found,
            keywords_missing=keywords_missing,
        )

    def _score_structure(self, answer: str) -> DimensionScore:
        """
        逻辑结构评分 (0-25分)
        
        基于回答的组织结构和逻辑性
        """
        base_score = 15.0  # 默认中等分
        deductions = []
        additions = []
        reasons = []

        # 检测逻辑连接词
        logic_words = ["首先", "其次", "然后", "最后", "因此", "所以", "然而", "但是"]
        found_logic = sum(1 for word in logic_words if word in answer)

        if found_logic >= 3:
            additions.append(5.0)
            reasons.append("使用了清晰的逻辑连接词")
        elif found_logic == 0:
            deductions.append(5.0)
            reasons.append("缺乏逻辑连接词，表述松散")

        # 检测段落结构
        paragraphs = [p.strip() for p in answer.split('\n\n') if p.strip()]
        if len(paragraphs) >= 2:
            additions.append(3.0)
            reasons.append("回答有清晰的段落划分")

        # 检测STAR原则要素
        star_elements = {
            'situation': ['背景', '场景', '当时', '面临'],
            'task': ['任务', '目标', '需要', '负责'],
            'action': ['采取', '实施', '使用', '通过'],
            'result': ['结果', '效果', '提升', '降低', '优化']
        }

        found_star = 0
        for element, keywords in star_elements.items():
            if any(kw in answer for kw in keywords):
                found_star += 1

        if found_star >= 3:
            additions.append(5.0)
            reasons.append("采用了STAR原则组织回答")
        elif found_star <= 1:
            deductions.append(5.0)
            reasons.append("未采用结构化表达方式")

        # 计算最终得分
        final_score = max(0.0, min(25.0, base_score - sum(deductions) + sum(additions)))

        reason_text = f"逻辑连接词{found_logic}个，STAR要素{found_star}/4。"
        if reasons:
            reason_text += "；".join(reasons)

        return DimensionScore(
            score=round(final_score, 1),
            reason=reason_text,
            keywords_found=[],
            keywords_missing=[],
        )

    def _score_completeness(
        self, answer: str, keywords_found: List[str], all_keywords: set
    ) -> DimensionScore:
        """
        完整度评分 (0-25分)
        
        基于考点覆盖情况
        """
        coverage = len(keywords_found) / len(all_keywords) if all_keywords else 0.0
        base_score = coverage * 25.0

        # 扣分项
        deductions = []
        reasons = []

        if coverage < 0.3:
            deductions.append(12.0)
            reasons.append("回答过于简略，核心考点覆盖率不足30%")
        elif coverage < 0.5:
            deductions.append(6.0)
            reasons.append("部分关键点未展开说明")

        # 检查是否有具体案例/数据支撑
        import re
        has_numbers = bool(re.search(r'\d+%', answer) or re.search(r'\d+\s*(倍|倍率|倍增长)', answer))
        if not has_numbers:
            deductions.append(3.0)
            reasons.append("缺少量化数据支撑")

        # 计算最终得分
        final_score = max(0.0, base_score - sum(deductions))

        reason_text = f"考点覆盖率{coverage*100:.0f}%。"
        if reasons:
            reason_text += "；".join(reasons)
        else:
            reason_text += "回答较为完整。"

        return DimensionScore(
            score=round(final_score, 1),
            reason=reason_text,
            keywords_found=keywords_found,
            keywords_missing=list(all_keywords - set(keywords_found)),
        )

    def _generate_summary(
        self, total_score: float, dimensions: List[DimensionScore]
    ) -> str:
        """生成整体评价总结"""
        if total_score >= 80:
            level = "优秀"
        elif total_score >= 60:
            level = "合格"
        elif total_score >= 40:
            level = "待提升"
        else:
            level = "不合格"

        summary = f"综合评分{total_score}分（{level}）。"

        # 找出最弱维度
        weakest = min(dimensions, key=lambda d: d.score)
        summary += f"最薄弱环节：{weakest.reason}"

        return summary

    def _generate_suggestions(
        self, keywords_missing: List[str], dimensions: List[DimensionScore]
    ) -> List[str]:
        """生成改进建议"""
        suggestions = []

        # 基于缺失关键词的建议
        if keywords_missing:
            suggestions.append(
                f"建议深入学习以下技术点：{', '.join(keywords_missing[:5])}"
            )

        # 基于维度的建议
        for dim in dimensions:
            if dim.score < 12:  # 低于50%的维度需要改进
                if "语义相似度" in dim.reason:
                    suggestions.append("仔细审题，确保回答紧扣问题核心")
                elif "关键词" in dim.reason:
                    suggestions.append("加强专业技术知识学习，掌握核心概念和术语")
                elif "逻辑" in dim.reason:
                    suggestions.append("使用STAR原则组织回答，增强逻辑性和条理性")
                elif "覆盖率" in dim.reason:
                    suggestions.append("扩展回答深度，提供更多技术细节和实战案例")

        return list(set(suggestions))[:5]  # 去重并限制数量


# 全局单例
_review_agent: Optional[ReviewAgent] = None


def get_review_agent() -> ReviewAgent:
    """获取全局评审Agent实例"""
    global _review_agent
    if _review_agent is None:
        _review_agent = ReviewAgent()
    return _review_agent
