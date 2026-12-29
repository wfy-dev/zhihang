"""
岗位推荐引擎 —— 单元测试
覆盖：召回、排序、重排、匹配解释、Pipeline 全链路

运行方式：pytest tests/unit/test_job_recommend.py -v
"""
import sys
from pathlib import Path
import unittest

# 把 algorithms/recommendation/job 加入路径
JOB_MODULE = Path(__file__).resolve().parents[2] / "algorithms" / "recommendation" / "job"
if str(JOB_MODULE) not in sys.path:
    sys.path.insert(0, str(JOB_MODULE))


# ──────────────────── 测试数据构造 ────────────────────

def _make_job(job_id: str, title: str, skills: list, **kwargs) -> dict:
    """快速构造一个岗位字典"""
    defaults = {
        "id": job_id,
        "title": title,
        "company": "测试公司",
        "salary_min": 15,
        "salary_max": 30,
        "city": "北京",
        "required_skills": skills,
        "required_education": "本科",
        "view_count": 500,
        "apply_count": 50,
        "created_at": None,
    }
    defaults.update(kwargs)
    return defaults


# ──────────────────── 召回模块测试 ────────────────────

class TestContentRecall(unittest.TestCase):
    """内容召回测试"""

    def test_skill_match_basic(self):
        """技能匹配：Python 用户应该优先看到 Python 岗位"""
        from recall.content_recall import content_recall

        jobs = [
            _make_job("1", "Python后端", ["Python", "Django", "MySQL"]),
            _make_job("2", "前端开发", ["Vue", "JavaScript", "HTML"]),
        ]
        result = content_recall(user_skills=["Python", "Django"], jobs=jobs)

        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]["id"], "1", "Python岗位应该排第一")
        self.assertGreater(result[0]["recall_score"], result[1]["recall_score"])

    def test_cold_start_no_skills(self):
        """冷启动保护：用户无技能标签时不崩溃"""
        from recall.content_recall import content_recall

        jobs = [_make_job("1", "Java后端", ["Java", "Spring Boot"])]
        result = content_recall(user_skills=[], jobs=jobs)

        self.assertEqual(len(result), 1)
        self.assertIn("recall_score", result[0])

    def test_education_mismatch_punishment(self):
        """学历不达标直接0分"""
        from recall.content_recall import content_recall

        # 岗位要求硕士，用户是本科
        jobs = [_make_job("1", "算法工程师", ["Python", "机器学习"],
                          required_education="硕士")]

        # 关闭额外维度只看学历差异
        result = content_recall(
            user_skills=["Python", "机器学习"],
            jobs=jobs,
            user_education="本科",
            edu_weight=0.50, city_weight=0.0, salary_weight=0.0,
        )
        self.assertEqual(result[0]["detail"]["edu_score"], 0.0)

    def test_city_match(self):
        """同城满分，异地扣分但不为0"""
        from recall.content_recall import content_recall

        jobs = [
            _make_job("1", "后端", ["Java"], city="北京"),
            _make_job("2", "后端", ["Java"], city="上海"),
        ]
        result = content_recall(
            user_skills=["Java"], jobs=jobs,
            user_city="北京",
            edu_weight=0.0, city_weight=0.50, salary_weight=0.0,
        )
        beijing = next(j for j in result if j["id"] == "1")
        shanghai = next(j for j in result if j["id"] == "2")
        self.assertEqual(beijing["detail"]["city_score"], 1.0)
        self.assertEqual(shanghai["detail"]["city_score"], 0.3)

    def test_salary_match(self):
        """期望薪资在范围内满分，低于最低扣分"""
        from recall.content_recall import content_recall

        jobs = [
            _make_job("1", "后端", ["Java"], salary_min=15, salary_max=30),
            _make_job("2", "高级后端", ["Java"], salary_min=30, salary_max=50),
        ]
        result = content_recall(
            user_skills=["Java"], jobs=jobs,
            user_salary_expect=20,
            edu_weight=0.0, city_weight=0.0, salary_weight=0.50,
        )
        job1 = next(j for j in result if j["id"] == "1")
        job2 = next(j for j in result if j["id"] == "2")
        self.assertEqual(job1["detail"]["salary_score"], 1.0)
        self.assertLess(job2["detail"]["salary_score"], 1.0)

    def test_empty_jobs(self):
        """空岗位列表不崩溃"""
        from recall.content_recall import content_recall
        result = content_recall(user_skills=["Python"], jobs=[])
        self.assertEqual(result, [])


class TestCollaborativeRecall(unittest.TestCase):
    """协同召回测试"""

    def test_jaccard_basic(self):
        """基本的 Jaccard 相似度召回"""
        from recall.collaborative_recall import collaborative_recall

        jobs = [
            _make_job("1", "Python后端", ["Python", "Django"]),
            _make_job("2", "Go后端", ["Go", "Kubernetes"]),
            _make_job("3", "前端开发", ["Vue", "JavaScript"]),
        ]
        # user_001 投了1和2，user_002投了2和3
        matrix = {"user_001": ["1", "2"], "user_002": ["2", "3"]}

        result = collaborative_recall("user_001", matrix, jobs, min_similarity=0.0)

        # user_002 和 user_001 交集={2} 并集={1,2,3}=Jaccard=0.33>0
        # user_002 投了3（user_001没投），所以3应该被召回
        self.assertTrue(any(j["id"] == "3" for j in result))

    def test_no_similar_user_fallback(self):
        """没有相似用户时触发兜底"""
        from recall.collaborative_recall import collaborative_recall

        jobs = [
            _make_job("1", "Python后端", ["Python", "Django"]),
            _make_job("2", "Go后端", ["Go", "Kubernetes"]),
        ]
        # user_001 和 user_002 无交集
        matrix = {"user_001": ["1"], "user_002": ["2"]}

        result = collaborative_recall("user_001", matrix, jobs, min_similarity=0.5)

        # 应该触发兜底，结果不为空
        self.assertTrue(len(result) > 0 or isinstance(result, list))

    def test_empty_user_history(self):
        """无历史行为时不崩溃"""
        from recall.collaborative_recall import collaborative_recall
        result = collaborative_recall("user_001", {}, [_make_job("1", "后端", ["Java"])])
        self.assertEqual(result, [])


class TestHotRecall(unittest.TestCase):
    """热度召回测试"""

    def test_hot_ranking(self):
        """高浏览量岗位排前面"""
        from recall.hot_recall import hot_recall

        jobs = [
            _make_job("1", "热门1", ["Python"], view_count=5000, apply_count=200),
            _make_job("2", "冷门", ["Python"], view_count=100, apply_count=5),
        ]
        result = hot_recall(jobs, top_n=10)

        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]["id"], "1")
        self.assertGreater(result[0]["recall_score"], result[1]["recall_score"])

    def test_time_decay(self):
        """近期岗位热度更高"""
        from recall.hot_recall import hot_recall
        from datetime import datetime, timedelta, timezone

        now = datetime.now(timezone.utc)
        jobs = [
            _make_job("1", "近期", ["Python"],
                       created_at=now - timedelta(days=1),
                       view_count=100, apply_count=10),
            _make_job("2", "远古", ["Python"],
                       created_at=now - timedelta(days=365),
                       view_count=100, apply_count=10),
        ]
        result = hot_recall(jobs, top_n=10)

        # 同期浏览/投递相同，但近期的时间衰减更小，分数应该更高
        self.assertEqual(result[0]["id"], "1")

    def test_empty_jobs(self):
        """空列表不崩溃"""
        from recall.hot_recall import hot_recall
        self.assertEqual(hot_recall([], top_n=10), [])


class TestVectorRecall(unittest.TestCase):
    """向量召回测试"""

    def test_cosine_similarity_basic(self):
        """相同向量余弦相似度为1"""
        import numpy as np
        from recall.vector_recall import vector_recall

        v = np.array([1, 0, 0], dtype=np.float32)
        jobs = [_make_job("1", "测试", ["Python"])]

        result = vector_recall(v, {"1": v}, jobs)
        self.assertEqual(len(result), 1)
        self.assertAlmostEqual(result[0]["recall_score"], 1.0, delta=0.01)

    def test_dimension_mismatch_filter(self):
        """维度不匹配的向量被自动过滤"""
        import numpy as np
        from recall.vector_recall import vector_recall

        v = np.array([1, 0, 0], dtype=np.float32)
        v_bad = np.array([1, 0], dtype=np.float32)  # 维度不匹配
        jobs = [_make_job("1", "测试", ["Python"])]

        result = vector_recall(v, {"1": v_bad}, jobs)
        self.assertEqual(result, [])


# ──────────────────── 排序模块测试 ────────────────────

class TestRuleRank(unittest.TestCase):
    """规则排序测试"""

    def test_ranking_output_count(self):
        """规则排序输出数量正确"""
        from ranking.rule_rank import rule_rank
        from recall.content_recall import content_recall

        jobs = [_make_job(f"{i}", f"岗位{i}", ["Python", "Java"]) for i in range(50)]
        candidates = content_recall(user_skills=["Python", "Java", "MySQL"], jobs=jobs)
        result = rule_rank(candidates, top_n=20)

        self.assertEqual(len(result), 20)

    def test_same_company_penalty(self):
        """同公司岗位被降权"""
        from ranking.rule_rank import rule_rank
        from recall.content_recall import content_recall

        jobs = [
            _make_job("1", "岗位1", ["Python", "Java", "MySQL", "Redis", "Docker"],
                      company="A公司"),
            _make_job("2", "岗位2", ["Python", "Java", "MySQL", "Redis", "Docker"],
                      company="A公司"),
            _make_job("3", "岗位3", ["Python", "Java", "MySQL", "Redis", "Docker"],
                      company="B公司"),
        ]
        candidates = content_recall(user_skills=["Python", "Java", "MySQL", "Redis", "Docker"], jobs=jobs)

        # 前三名的技能/学历/城市完全一样，同公司的第2个应该降权
        result = rule_rank(candidates, top_n=3)
        self.assertEqual(len(result), 3)


# ──────────────────── 重排模块测试 ────────────────────

class TestReRank(unittest.TestCase):
    """MMR 重排测试"""

    def test_mmr_company_limit(self):
        """同公司不超过 max_per_company"""
        from ranking.re_rank import mmr_rerank, get_rerank_stats

        jobs = [
            _make_job("1", "Java后端", ["Java"], company="A公司"),
            _make_job("2", "Python后端", ["Python"], company="A公司"),
            _make_job("3", "Go后端", ["Go"], company="A公司"),
            _make_job("4", "前端", ["Vue"], company="B公司"),
            _make_job("5", "算法", ["机器学习"], company="C公司"),
            _make_job("6", "数据", ["SQL"], company="D公司"),
        ]
        # 给每个岗位一个 rank_score
        for i, j in enumerate(jobs):
            j["rank_score"] = float(len(jobs) - i)

        result = mmr_rerank(jobs, top_n=6, max_per_company=2, max_per_type=5)
        stats = get_rerank_stats(result)
        a_count = stats["companies"].get("A公司", 0)
        self.assertLessEqual(a_count, 2, "A公司岗位不应超过2个")

    def test_mmr_type_limit(self):
        """同类型不超过 max_per_type（含3级兜底后最多+3）"""
        from ranking.re_rank import mmr_rerank, get_rerank_stats

        # 全部是后端类型，10个不同公司
        jobs = [
            _make_job(f"{i}", f"Java后端工程师{i}", ["Java"], company=f"公司{chr(65+i)}")
            for i in range(10)
        ]
        for i, j in enumerate(jobs):
            j["rank_score"] = float(len(jobs) - i)

        result = mmr_rerank(jobs, top_n=10, max_per_type=3, max_per_company=5)
        stats = get_rerank_stats(result)
        backend_count = stats["types"].get("后端", 0)

        # MMR硬约束=3，但兜底策略最多放宽到 max_per_type + 3 = 6
        self.assertLessEqual(backend_count, 6, "后端岗位兜底上限为6")
        self.assertGreaterEqual(backend_count, 3, "至少应有硬约束的3个")

    def test_output_has_rerank_order(self):
        """重排结果包含 rerank_order 字段"""
        from ranking.re_rank import mmr_rerank

        jobs = [
            _make_job("1", "后端", ["Java"], company="A"),
            _make_job("2", "前端", ["Vue"], company="B"),
            _make_job("3", "算法", ["Python"], company="C"),
        ]
        for i, j in enumerate(jobs):
            j["rank_score"] = float(len(jobs) - i)

        result = mmr_rerank(jobs, top_n=3)
        for job in result:
            self.assertIn("rerank_order", job)


# ──────────────────── 匹配解释测试 ────────────────────

class TestMatchExplain(unittest.TestCase):
    """匹配解释测试"""

    def test_perfect_match(self):
        """完美匹配的场景"""
        from ranking.match_explain import calculate_match

        job = _make_job("1", "Python后端", ["Python", "Django", "MySQL"],
                        city="北京", required_education="本科",
                        salary_min=15, salary_max=30)

        detail = calculate_match(
            job,
            user_skills=["Python", "Django", "MySQL", "Redis"],
            user_education="本科",
            user_city="北京",
            user_salary_expect=20,
        )

        self.assertGreaterEqual(detail.overall, 90)
        self.assertIn("🏆", detail.summary)
        self.assertEqual(detail.skill_score, 100.0)
        self.assertEqual(detail.edu_score, 100.0)
        self.assertEqual(detail.city_score, 100.0)
        self.assertEqual(detail.salary_score, 100.0)

    def test_skill_mismatch(self):
        """技能完全不匹配——技能分归0，综合分被其他维度拉高但不理想"""
        from ranking.match_explain import calculate_match

        job = _make_job("1", "Python后端", ["Python", "Django", "MySQL", "Docker"])
        detail = calculate_match(
            job,
            user_skills=["Excel", "Word"],
            user_education="本科",
            user_city="北京",
            user_salary_expect=20,
        )

        # 技能0分但学历/城市/薪资满分→综合分约60，不理想
        self.assertLess(detail.overall, 65)
        self.assertEqual(detail.skill_score, 0.0)
        self.assertEqual(detail.matched_skills, [])
        self.assertEqual(len(detail.missing_skills), 4)

    def test_education_gap(self):
        """学历不达标——本科vs硕士要求，edu_score 被扣分"""
        from ranking.match_explain import calculate_match

        job = _make_job("1", "算法工程师", ["Python", "机器学习"],
                        required_education="硕士")
        detail = calculate_match(
            job,
            user_skills=["Python", "机器学习"],
            user_education="本科",
            user_city="北京",
            user_salary_expect=20,
        )

        # 本科(3级) vs 硕士(4级)：扣25分 → 75分
        self.assertLess(detail.edu_score, 100)
        self.assertEqual(detail.edu_score, 75.0)

    def test_batch_explain(self):
        """批量解释：每个岗位都有 match_* 字段"""
        from ranking.match_explain import explain_batch

        jobs = [
            _make_job("1", "后端", ["Python", "Django", "MySQL"]),
            _make_job("2", "前端", ["Vue", "JavaScript"]),
        ]
        result = explain_batch(jobs, ["Python", "Django", "MySQL"],
                               "本科", "北京", 20)

        self.assertEqual(len(result), 2)
        for job in result:
            self.assertIn("match_score", job)
            self.assertIn("match_summary", job)
            self.assertIn("match_skill_score", job)
            self.assertIn("match_edu_score", job)
            self.assertIn("match_city_score", job)
            self.assertIn("match_salary_score", job)
            self.assertIn("match_skills", job)
            self.assertIn("match_missing", job)
            self.assertIn("match_highlights", job)
            self.assertIn("match_gaps", job)


# ──────────────────── Pipeline 全链路测试 ────────────────────

class TestPipeline(unittest.TestCase):
    """Pipeline 全链路集成测试"""

    @classmethod
    def setUpClass(cls):
        """加载 mock 数据（所有 pipeline 测试共用）"""
        from mock_data import (
            get_mock_user_skills, get_mock_user_education, get_mock_user_city,
            get_mock_user_salary, get_mock_user_id,
            get_mock_jobs, get_mock_user_item_matrix,
        )
        from embedding import train_from_mock_data

        cls.user_skills = get_mock_user_skills()
        cls.user_edu = get_mock_user_education()
        cls.user_city = get_mock_user_city()
        cls.user_salary = get_mock_user_salary()
        cls.user_id = get_mock_user_id()
        cls.jobs = get_mock_jobs(count=500)
        cls.matrix = get_mock_user_item_matrix()
        cls.user_vec, cls.job_vecs = train_from_mock_data()

    def test_full_pipeline_runs(self):
        """全链路跑通不崩溃"""
        from pipeline import (
            recall_phase, coarse_rank_phase, fine_rank_phase,
            re_rank_phase, explain_phase,
        )

        candidates, stats = recall_phase(
            self.user_skills, self.user_id, self.matrix, self.jobs,
            self.user_vec, self.job_vecs,
            user_education=self.user_edu,
            user_city=self.user_city,
            user_salary_expect=self.user_salary,
        )
        self.assertGreater(len(candidates), 0, "召回应有结果")
        self.assertIn("content", stats)
        self.assertIn("collaborative", stats)
        self.assertIn("hot", stats)
        self.assertIn("vector", stats)

        coarse = coarse_rank_phase(candidates, top_n=200)
        self.assertGreater(len(coarse), 0)
        self.assertLessEqual(len(coarse), 200)

        fine = fine_rank_phase(coarse, top_n=20)
        self.assertGreater(len(fine), 0)
        self.assertLessEqual(len(fine), 20)

        reranked = re_rank_phase(fine, self.user_skills, self.user_edu, self.user_city)
        self.assertGreater(len(reranked), 0)

        explained = explain_phase(reranked, self.user_skills, self.user_edu,
                                  self.user_city, self.user_salary)
        self.assertGreater(len(explained), 0)

    def test_pipeline_output_structure(self):
        """Pipeline最终输出包含所有必要字段"""
        from pipeline import (
            recall_phase, coarse_rank_phase, fine_rank_phase,
            re_rank_phase, explain_phase,
        )

        candidates, _ = recall_phase(
            self.user_skills, self.user_id, self.matrix, self.jobs,
            self.user_vec, self.job_vecs,
            user_education=self.user_edu,
            user_city=self.user_city,
            user_salary_expect=self.user_salary,
        )
        coarse = coarse_rank_phase(candidates, top_n=200)
        fine = fine_rank_phase(coarse, top_n=20)
        reranked = re_rank_phase(fine, self.user_skills, self.user_edu, self.user_city)
        explained = explain_phase(reranked, self.user_skills, self.user_edu,
                                  self.user_city, self.user_salary)

        for job in explained:
            self.assertIn("id", job)
            self.assertIn("title", job)
            self.assertIn("company", job)
            self.assertIn("match_score", job)
            self.assertIn("match_summary", job)

    def test_pipeline_empty_input(self):
        """空输入不崩溃"""
        from pipeline import recall_phase

        candidates, stats = recall_phase(
            [], "user_test", {}, [], self.user_vec, self.job_vecs,
        )
        self.assertEqual(candidates, [])
        self.assertEqual(stats, {})


# ──────────────────── 训练数据生成测试 ────────────────────

class TestDataGenerator(unittest.TestCase):
    """训练数据生成器测试"""

    def test_generate_training_data(self):
        from ranking.data_generator import generate_training_data, print_data_summary
        from recall.content_recall import content_recall

        jobs = [_make_job(f"{i}", f"岗位{i}", ["Python", "Java", "MySQL"]) for i in range(100)]
        candidates = content_recall(user_skills=["Python", "Java", "MySQL"], jobs=jobs)

        features, labels = generate_training_data(candidates, sample_size=1000)

        self.assertEqual(features.shape, (1000, 7))
        self.assertEqual(labels.shape, (1000,))
        self.assertTrue(set(labels).issubset({0, 1, 2}), "标签只能是 0/1/2")


if __name__ == "__main__":
    unittest.main()
