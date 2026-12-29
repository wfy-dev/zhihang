"""
模拟数据生成器：为本地开发和测试提供假数据。
等后端接口定好后，可以直接替换为真实数据源。
"""
from datetime import datetime, timedelta, timezone
import numpy as np
from typing import List, Dict, Tuple


def get_mock_user_skills() -> List[str]:
    """模拟用户技能标签"""
    return ["Python", "Java", "Spring Boot", "MySQL", "Redis", "Docker", "Linux"]


def get_mock_user_education() -> str:
    """模拟用户学历"""
    return "本科"


def get_mock_user_city() -> str:
    """模拟用户期望城市"""
    return "北京"


def get_mock_user_salary() -> int:
    """模拟用户期望薪资 (K)"""
    return 20


def get_mock_user_id() -> str:
    """模拟用户 ID"""
    return "user_001"


def get_mock_jobs(count: int = 500) -> List[Dict]:
    """模拟岗位数据，生成 count 条"""
    now = datetime.now(timezone.utc)
    np.random.seed(42)
    job_templates = [
        # === 后端（用户技能匹配度高） ===
        {"title": "Java后端开发", "skills": ["Java", "Spring Boot", "MySQL", "Redis"], "edu": "本科"},
        {"title": "Python后端开发", "skills": ["Python", "Django", "PostgreSQL", "Docker"], "edu": "本科"},
        {"title": "Go后端开发", "skills": ["Go", "Kubernetes", "Docker", "MySQL", "Redis"], "edu": "本科"},
        {"title": "全栈开发工程师", "skills": ["Java", "Vue", "JavaScript", "MySQL", "Docker"], "edu": "本科"},
        {"title": "测试开发工程师", "skills": ["Python", "Java", "Linux", "Docker"], "edu": "本科"},
        # === 后端·用户技能不全 ===
        {"title": "Ruby开发工程师", "skills": ["Ruby", "Rails", "PostgreSQL", "Redis"], "edu": "本科"},
        {"title": "PHP开发工程师", "skills": ["PHP", "Laravel", "MySQL", "JavaScript"], "edu": "本科"},
        {"title": "Node.js后端开发", "skills": ["Node.js", "Express", "MongoDB", "Redis"], "edu": "本科"},
        {"title": ".NET开发工程师", "skills": ["C#", ".NET", "SQL Server", "Azure"], "edu": "本科"},
        {"title": "Scala开发工程师", "skills": ["Scala", "Spark", "Kafka", "Hadoop"], "edu": "硕士"},
        # === 前端（用户技能不全） ===
        {"title": "前端开发工程师", "skills": ["Vue", "JavaScript", "TypeScript", "HTML", "CSS"], "edu": "本科"},
        {"title": "React前端开发", "skills": ["React", "JavaScript", "HTML", "CSS", "Webpack"], "edu": "本科"},
        {"title": "移动端H5开发", "skills": ["JavaScript", "HTML", "CSS", "小程序", "UniApp"], "edu": "本科"},
        {"title": "前端架构师", "skills": ["Vue", "React", "TypeScript", "Webpack", "Node.js"], "edu": "本科"},
        {"title": "iOS开发工程师", "skills": ["Swift", "Objective-C", "Xcode", "iOS"], "edu": "本科"},
        {"title": "Android开发工程师", "skills": ["Kotlin", "Java", "Android", "Jetpack"], "edu": "本科"},
        # === 算法/数据（少量匹配） ===
        {"title": "算法工程师", "skills": ["Python", "机器学习", "深度学习", "PyTorch"], "edu": "硕士"},
        {"title": "自然语言处理工程师", "skills": ["Python", "NLP", "Transformer", "PyTorch"], "edu": "硕士"},
        {"title": "计算机视觉工程师", "skills": ["Python", "CV", "OpenCV", "PyTorch"], "edu": "硕士"},
        {"title": "数据分析师", "skills": ["Python", "SQL", "机器学习", "pandas"], "edu": "本科"},
        {"title": "数据工程师", "skills": ["Python", "SQL", "Spark", "Hadoop"], "edu": "本科"},
        {"title": "大数据开发工程师", "skills": ["Java", "Spark", "Hadoop", "Kafka", "Flink"], "edu": "本科"},
        # === 运维/SRE（部分匹配） ===
        {"title": "运维工程师", "skills": ["Linux", "Docker", "Kubernetes", "Python"], "edu": "大专"},
        {"title": "DevOps工程师", "skills": ["Docker", "Kubernetes", "Jenkins", "Linux", "Python"], "edu": "本科"},
        {"title": "安全工程师", "skills": ["网络安全", "渗透测试", "Linux", "Python"], "edu": "本科"},
        {"title": "数据库管理员", "skills": ["MySQL", "Redis", "SQL", "Linux"], "edu": "本科"},
        # === 底层/嵌入式（不匹配） ===
        {"title": "C++开发工程师", "skills": ["C++", "Linux", "数据结构", "算法"], "edu": "本科"},
        {"title": "嵌入式开发工程师", "skills": ["C", "C++", "Linux", "RTOS"], "edu": "本科"},
        # === 管理/产品（不匹配） ===
        {"title": "产品经理", "skills": ["数据分析", "Axure", "项目管理"], "edu": "本科"},
        {"title": "技术经理", "skills": ["项目管理", "系统架构", "Java", "团队管理"], "edu": "本科"},
    ]

    # 真实风格的公司名（按行业分组）
    companies = {
        "互联网大厂": ["字节跳动", "阿里巴巴", "腾讯", "美团", "拼多多", "京东", "百度", "网易", "快手", "小红书"],
        "金融科技": ["蚂蚁集团", "微众银行", "京东科技", "度小满", "陆金所"],
        "人工智能": ["商汤科技", "旷视科技", "科大讯飞", "云从科技", "第四范式"],
        "企业服务": ["用友网络", "金蝶国际", "广联达", "深信服", "石基信息"],
        "电商/消费": ["得物", "唯品会", "叮咚买菜", "什么值得买", "返利科技"],
        "游戏/文娱": ["米哈游", "莉莉丝", "三七互娱", "完美世界", "哔哩哔哩"],
        "硬件/通信": ["华为", "中兴通讯", "OPPO", "vivo", "小米"],
        "汽车/出行": ["蔚来", "小鹏汽车", "理想汽车", "滴滴", "哈啰"],
        "本地生活": ["贝壳找房", "携程", "同程旅行", "美菜网", "58同城"],
        "安全/工具": ["奇安信", "360", "启明星辰", "绿盟科技", "天融信"],
    }
    all_companies = [c for group in companies.values() for c in group]

    # 城市扩展
    cities = [
        "北京", "上海", "深圳", "杭州", "广州",
        "成都", "南京", "武汉", "西安", "苏州",
    ]

    jobs = []
    for i in range(count):
        tpl = job_templates[i % len(job_templates)]
        days_ago = np.random.randint(0, 60)
        s_min = 10 + np.random.randint(0, 15)
        s_max = s_min + np.random.randint(5, 25)
        jobs.append({
            "id": f"job_{i+1:04d}",
            "title": tpl["title"],
            "company": all_companies[i % len(all_companies)],
            "salary_min": s_min,
            "salary_max": s_max,
            "city": np.random.choice(cities),
            "required_skills": tpl["skills"],
            "required_education": tpl["edu"],
            "view_count": np.random.randint(100, 5000),
            "apply_count": np.random.randint(5, 200),
            "created_at": now - timedelta(days=int(days_ago)),
        })
    return jobs


def get_mock_user_item_matrix() -> Dict[str, List[str]]:
    """模拟用户-岗位交互矩阵（谁投递/收藏了哪些岗位）"""
    return {
        "user_001": ["job_0001", "job_0003", "job_0005"],
        "user_002": ["job_0001", "job_0002", "job_0004"],
        "user_003": ["job_0001", "job_0005", "job_0007", "job_0009"],
        "user_004": ["job_0002", "job_0006", "job_0008"],
        "user_005": ["job_0003", "job_0007", "job_0010"],
        "user_006": ["job_0001", "job_0004", "job_0005", "job_0006"],
        "user_007": ["job_0002", "job_0008", "job_0010"],
        "user_008": ["job_0003", "job_0005", "job_0009"],
        "user_009": ["job_0001", "job_0002", "job_0003"],
        "user_010": ["job_0004", "job_0006", "job_0008", "job_0010"],
    }


def get_mock_vectors(dim: int = 64, job_count: int = 30) -> Tuple[np.ndarray, Dict[str, np.ndarray]]:
    """模拟用户和岗位的 Embedding 向量"""
    np.random.seed(42)  # 固定种子，保证每次运行结果一致
    user_vector = np.random.randn(dim).astype(np.float32)
    user_vector = user_vector / np.linalg.norm(user_vector)  # 归一化

    job_vectors = {}
    for i in range(1, job_count + 1):
        vec = np.random.randn(dim).astype(np.float32)
        job_vectors[f"job_{i:04d}"] = vec / np.linalg.norm(vec)

    return user_vector, job_vectors
