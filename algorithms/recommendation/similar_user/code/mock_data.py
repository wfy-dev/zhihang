# algorithms/recommendation/similar-user/mock_data.py
# 模拟从数据库读取的用户画像与行为数据
# 后续联调时替换为真实数据库查询
# 负责人：fky
# 创建时间:2026-5-24

MOCK_USERS = [
    {
        "user_id": 101,
        "real_name": "张三",
        "ability_scores": {
            "skill": 85.0,
            "project": 70.0,
            "communication": 60.0,
            "learning": 80.0,
            "pressure": 65.0
        },
        "skills": ["Java", "Spring Boot", "MySQL", "Redis", "Python"],
        "education": "本科",
        "desired_job": "后端开发工程师",
        "desired_city": "北京"
    },
    {
        "user_id": 102,
        "real_name": "李四",
        "ability_scores": {
            "skill": 80.0,
            "project": 75.0,
            "communication": 55.0,
            "learning": 85.0,
            "pressure": 70.0
        },
        "skills": ["Java", "Spring Cloud", "MySQL", "Docker", "微服务"],
        "education": "硕士",
        "desired_job": "后端开发工程师",
        "desired_city": "上海"
    },
    {
        "user_id": 103,
        "real_name": "王五",
        "ability_scores": {
            "skill": 55.0,
            "project": 50.0,
            "communication": 65.0,
            "learning": 70.0,
            "pressure": 60.0
        },
        "skills": ["JavaScript", "Vue", "React", "CSS", "TypeScript"],
        "education": "本科",
        "desired_job": "前端开发工程师",
        "desired_city": "深圳"
    },
    {
        "user_id": 104,
        "real_name": "赵六",
        "ability_scores": {
            "skill": 82.0,
            "project": 72.0,
            "communication": 58.0,
            "learning": 78.0,
            "pressure": 68.0
        },
        "skills": ["Java", "Spring Boot", "MySQL", "Redis", "MyBatis"],
        "education": "本科",
        "desired_job": "后端开发工程师",
        "desired_city": "北京"
    },
    {
        "user_id": 105,
        "real_name": "孙七",
        "ability_scores": {
            "skill": 90.0,
            "project": 85.0,
            "communication": 70.0,
            "learning": 90.0,
            "pressure": 75.0
        },
        "skills": ["Python", "PyTorch", "TensorFlow", "机器学习", "深度学习"],
        "education": "硕士",
        "desired_job": "算法工程师",
        "desired_city": "杭州"
    },
    {
        "user_id": 106,
        "real_name": "钱八",
        "ability_scores": {
            "skill": 78.0,
            "project": 68.0,
            "communication": 62.0,
            "learning": 75.0,
            "pressure": 72.0
        },
        "skills": ["Java", "Spring Boot", "MySQL", "Redis", "Linux"],
        "education": "本科",
        "desired_job": "后端开发工程师",
        "desired_city": "广州"
    },
    {
        "user_id": 107,
        "real_name": "周九",
        "ability_scores": {
            "skill": 50.0,
            "project": 45.0,
            "communication": 70.0,
            "learning": 65.0,
            "pressure": 55.0
        },
        "skills": ["JavaScript", "Vue", "HTML", "CSS", "Node.js"],
        "education": "本科",
        "desired_job": "前端开发工程师",
        "desired_city": "北京"
    },
    {
        "user_id": 108,
        "real_name": "吴十",
        "ability_scores": {
            "skill": 30.0,
            "project": 35.0,
            "communication": 85.0,
            "learning": 60.0,
            "pressure": 50.0
        },
        "skills": ["产品设计", "Figma", "数据分析", "SQL", "用户研究"],
        "education": "硕士",
        "desired_job": "产品经理",
        "desired_city": "上海"
    },
    {
        "user_id": 109,
        "real_name": "郑十一",
        "ability_scores": {
            "skill": 83.0,
            "project": 71.0,
            "communication": 59.0,
            "learning": 82.0,
            "pressure": 66.0
        },
        "skills": ["Java", "Spring Boot", "MySQL", "Redis", "Kafka"],
        "education": "本科",
        "desired_job": "后端开发工程师",
        "desired_city": "深圳"
    },
    {
        "user_id": 110,
        "real_name": "马十二",
        "ability_scores": {
            "skill": 88.0,
            "project": 82.0,
            "communication": 72.0,
            "learning": 88.0,
            "pressure": 78.0
        },
        "skills": ["Python", "PyTorch", "机器学习", "深度学习", "推荐系统"],
        "education": "硕士",
        "desired_job": "算法工程师",
        "desired_city": "北京"
    },
    {
        "user_id": 111,
        "real_name": "黄十三",
        "ability_scores": {
            "skill": 45.0,
            "project": 40.0,
            "communication": 60.0,
            "learning": 55.0,
            "pressure": 52.0
        },
        "skills": ["Python", "Selenium", "测试用例设计", "JMeter", "自动化测试"],
        "education": "本科",
        "desired_job": "测试工程师",
        "desired_city": "成都"
    },
    {
        "user_id": 112,
        "real_name": "陈十四",
        "ability_scores": {
            "skill": 84.0,
            "project": 73.0,
            "communication": 61.0,
            "learning": 79.0,
            "pressure": 67.0
        },
        "skills": ["Java", "Spring Boot", "MySQL", "Redis", "Python"],
        "education": "本科",
        "desired_job": "后端开发工程师",
        "desired_city": "北京"
    },
    {
        "user_id": 113,
        "real_name": "杨十五",
        "ability_scores": {
            "skill": 52.0,
            "project": 48.0,
            "communication": 68.0,
            "learning": 72.0,
            "pressure": 58.0
        },
        "skills": ["JavaScript", "React", "Vue", "CSS", "TypeScript"],
        "education": "本科",
        "desired_job": "前端开发工程师",
        "desired_city": "杭州"
    },
    {
        "user_id": 114,
        "real_name": "刘十六",
        "ability_scores": {
            "skill": 81.0,
            "project": 74.0,
            "communication": 57.0,
            "learning": 83.0,
            "pressure": 69.0
        },
        "skills": ["Java", "Spring Cloud", "MySQL", "Docker", "K8s"],
        "education": "硕士",
        "desired_job": "后端开发工程师",
        "desired_city": "上海"
    },
    {
        "user_id": 115,
        "real_name": "徐十七",
        "ability_scores": {
            "skill": 28.0,
            "project": 32.0,
            "communication": 88.0,
            "learning": 58.0,
            "pressure": 48.0
        },
        "skills": ["产品设计", "Axure", "SQL", "项目管理", "敏捷开发"],
        "education": "硕士",
        "desired_job": "产品经理",
        "desired_city": "深圳"
    }
]

# 模拟岗位数据（用于协同推荐时展示岗位名称）
MOCK_JOBS = {
    1: {"title": "Java后端开发工程师", "company": "字节跳动"},
    2: {"title": "后端开发工程师",     "company": "阿里巴巴"},
    3: {"title": "Java高级工程师",     "company": "腾讯"},
    4: {"title": "初级后端工程师",     "company": "美团"},
    5: {"title": "中间件开发工程师",   "company": "京东"},
    6: {"title": "算法工程师-推荐",    "company": "小红书"},
}

# 模拟面经数据（用于协同推荐时展示面经标题）
MOCK_EXPERIENCES = {
    1: {"title": "字节Java后端二面面经",   "company": "字节跳动", "category": "后端"},
    2: {"title": "阿里后端开发面经汇总",   "company": "阿里巴巴", "category": "后端"},
    3: {"title": "腾讯Java社招面经",      "company": "腾讯",     "category": "后端"},
    4: {"title": "美团后端实习面经",      "company": "美团",     "category": "后端"},
    5: {"title": "小红书算法岗面经",      "company": "小红书",   "category": "算法"},
}

# 模拟用户行为日志（投递、收藏）
MOCK_BEHAVIORS = [
    # 张三(101)：投递岗位1,2  收藏面经1,2
    {"user_id": 101, "action": "apply",   "target_type": "job", "target_id": 1},
    {"user_id": 101, "action": "apply",   "target_type": "job", "target_id": 2},
    {"user_id": 101, "action": "collect", "target_type": "exp", "target_id": 1},
    {"user_id": 101, "action": "collect", "target_type": "exp", "target_id": 2},

    # 李四(102)：投递岗位1,3  收藏面经1,3
    {"user_id": 102, "action": "apply",   "target_type": "job", "target_id": 1},
    {"user_id": 102, "action": "apply",   "target_type": "job", "target_id": 3},
    {"user_id": 102, "action": "collect", "target_type": "exp", "target_id": 1},
    {"user_id": 102, "action": "collect", "target_type": "exp", "target_id": 3},

    # 王五(103)：投递岗位2  收藏面经2
    {"user_id": 103, "action": "apply",   "target_type": "job", "target_id": 2},
    {"user_id": 103, "action": "collect", "target_type": "exp", "target_id": 2},

    # 赵六(104)：投递岗位1,2,4  收藏面经2,4
    {"user_id": 104, "action": "apply",   "target_type": "job", "target_id": 1},
    {"user_id": 104, "action": "apply",   "target_type": "job", "target_id": 2},
    {"user_id": 104, "action": "apply",   "target_type": "job", "target_id": 4},
    {"user_id": 104, "action": "collect", "target_type": "exp", "target_id": 2},
    {"user_id": 104, "action": "collect", "target_type": "exp", "target_id": 4},

    # 孙七(105)：投递岗位6  收藏面经5
    {"user_id": 105, "action": "apply",   "target_type": "job", "target_id": 6},
    {"user_id": 105, "action": "collect", "target_type": "exp", "target_id": 5},

    # 钱八(106)：投递岗位1,2  收藏面经1
    {"user_id": 106, "action": "apply",   "target_type": "job", "target_id": 1},
    {"user_id": 106, "action": "apply",   "target_type": "job", "target_id": 2},
    {"user_id": 106, "action": "collect", "target_type": "exp", "target_id": 1},

    # 周九(107)：投递岗位2  收藏面经2
    {"user_id": 107, "action": "apply",   "target_type": "job", "target_id": 2},
    {"user_id": 107, "action": "collect", "target_type": "exp", "target_id": 2},

    # 吴十(108)：投递岗位2  收藏面经2
    {"user_id": 108, "action": "apply",   "target_type": "job", "target_id": 2},
    {"user_id": 108, "action": "collect", "target_type": "exp", "target_id": 2},

    # 郑十一(109)：投递岗位1,2,5  收藏面经2
    {"user_id": 109, "action": "apply",   "target_type": "job", "target_id": 1},
    {"user_id": 109, "action": "apply",   "target_type": "job", "target_id": 2},
    {"user_id": 109, "action": "apply",   "target_type": "job", "target_id": 5},
    {"user_id": 109, "action": "collect", "target_type": "exp", "target_id": 2},

    # 马十二(110)：投递岗位6  收藏面经5
    {"user_id": 110, "action": "apply",   "target_type": "job", "target_id": 6},
    {"user_id": 110, "action": "collect", "target_type": "exp", "target_id": 5},

    # 黄十三(111)：投递岗位4  收藏面经4
    {"user_id": 111, "action": "apply",   "target_type": "job", "target_id": 4},
    {"user_id": 111, "action": "collect", "target_type": "exp", "target_id": 4},

    # 陈十四(112)：投递岗位2  收藏面经1,2
    {"user_id": 112, "action": "apply",   "target_type": "job", "target_id": 2},
    {"user_id": 112, "action": "collect", "target_type": "exp", "target_id": 1},
    {"user_id": 112, "action": "collect", "target_type": "exp", "target_id": 2},

    # 杨十五(113)：投递岗位2  收藏面经2
    {"user_id": 113, "action": "apply",   "target_type": "job", "target_id": 2},
    {"user_id": 113, "action": "collect", "target_type": "exp", "target_id": 2},

    # 刘十六(114)：投递岗位1,3  收藏面经1
    {"user_id": 114, "action": "apply",   "target_type": "job", "target_id": 1},
    {"user_id": 114, "action": "apply",   "target_type": "job", "target_id": 3},
    {"user_id": 114, "action": "collect", "target_type": "exp", "target_id": 1},

    # 徐十七(115)：投递岗位2  收藏面经2
    {"user_id": 115, "action": "apply",   "target_type": "job", "target_id": 2},
    {"user_id": 115, "action": "collect", "target_type": "exp", "target_id": 2},
]