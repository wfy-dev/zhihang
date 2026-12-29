import os
import psycopg2


class CompanyRecommender:
    """
    公司维度推荐引擎核心业务逻辑
    基于多维度加权模型评估并推荐公司
    """

    def __init__(self):
        # 加载数据库连接配置，优先从环境变量读取
        self.db_url = os.getenv("POSTGRES_DSN", "postgresql://zhihang:change_me@127.0.0.1:5432/zhihang")

        # 推荐模型五维度权重配置
        self.weights = {
            "weight_salary": 0.30,  # 薪资匹配度 (30%)
            "weight_industry": 0.20,  # 行业匹配度 (20%)
            "weight_potential": 0.20,  # 发展潜力 (20%)
            "weight_culture": 0.15,  # 文化匹配度 (15%)
            "weight_active": 0.15  # 招聘活跃度 (15%)
        }
        self.company_list = self._fetch_company_data()

    def _get_db_connection(self):
        """建立数据库连接"""
        return psycopg2.connect(self.db_url)

    def _get_mock_data(self):
        """
        获取本地 Mock 数据
        用于开发环境测试或数据库连接异常时的服务降级处理
        字段命名严格对齐数据库 snake_case 规范
        """
        return [
            {'company_name': '智谱AI', 'average_salary': 30000, 'industry_score': 95, 'potential_score': 95,
             'culture_score': 85, 'active_score': 90},
            {'company_name': '某创业公司', 'average_salary': 15000, 'industry_score': 70, 'potential_score': 80,
             'culture_score': 75, 'active_score': 95},
            {'company_name': '大厂外包', 'average_salary': 20000, 'industry_score': 60, 'potential_score': 60,
             'culture_score': 60, 'active_score': 80},
            {'company_name': '字节跳动', 'average_salary': 35000, 'industry_score': 95, 'potential_score': 98,
             'culture_score': 80, 'active_score': 99},
            {'company_name': '小红书', 'average_salary': 25000, 'industry_score': 85, 'potential_score': 90,
             'culture_score': 90, 'active_score': 88},
            {'company_name': '商汤科技', 'average_salary': 28000, 'industry_score': 90, 'potential_score': 85,
             'culture_score': 80, 'active_score': 85}
        ]

    def _fetch_company_data(self):
        """
        从数据库拉取公司基础数据
        包含异常捕获与降级处理机制
        """
        try:
            conn = self._get_db_connection()
            cur = conn.cursor()

            # 严谨的 SQL：查 name 和 credit_score，并过滤掉已经被软删除的数据
            sql_query = """
                SELECT name, credit_score
                FROM companies
                WHERE deleted_at IS NULL;
            """

            cur.execute(sql_query)
            rows = cur.fetchall()
            cur.close()
            conn.close()

            data_list = []
            for row in rows:
                data_list.append({
                    'company_name': row[0],
                    'average_salary': 20000,  # 暂无字段，保留缺省值
                    'industry_score': 80,  # 暂无字段，保留缺省值
                    'potential_score': row[1] if row[1] else 80,  # 完美对接！使用真实的 credit_score
                    'culture_score': 80,  # 暂无字段，保留缺省值
                    'active_score': 80  # 暂无字段，保留缺省值
                })

            print(f"SUCCESS: 成功从真实数据库拉取了 {len(data_list)} 家公司数据！")
            return data_list

        except Exception as e:
            # 记录异常日志并触发服务降级
            print(f"ERROR: 数据库访问异常，已降级至 Mock 数据模式。错误详情: {e}")
            return self._get_mock_data()

    def get_recommendations(self, user_expected_salary):
        """
        计算并获取公司推荐列表
        :param user_expected_salary: 用户期望薪资
        :return: 排序后的 Top 10 公司推荐结果
        """
        recommendation_results = []
        for company in self.company_list:
            # 计算薪资匹配度 (归一化至 0-100)
            salary_match_score = max(0, 100 - abs(company['average_salary'] - user_expected_salary) / 200)

            # 计算多维度加权总分
            comprehensive_score = (
                salary_match_score * self.weights['weight_salary'] +
                company['industry_score'] * self.weights['weight_industry'] +
                company['potential_score'] * self.weights['weight_potential'] +
                company['culture_score'] * self.weights['weight_culture'] +
                company['active_score'] * self.weights['weight_active']
            )
            recommendation_results.append({
                'company_name': company['company_name'],
                'recommendation_score': round(comprehensive_score, 2)
            })

        # 按综合分数降序排列，截取 Top 10 结果集
        sorted_results = sorted(recommendation_results, key=lambda item: item['recommendation_score'], reverse=True)
        return sorted_results[:10]


if __name__ == "__main__":
    # --- 仅用于本地单文件测试，自动向父级目录寻找 .env ---
    from dotenv import load_dotenv, find_dotenv
    # find_dotenv() 会自动往上层目录找 .env 文件
    load_dotenv(find_dotenv())
    # -------------------------------------------------------------

    # 模块独立测试入口
    recommender = CompanyRecommender()
    print("--- 公司推荐引擎测试输出 (Top 10) ---")
    for result in recommender.get_recommendations(25000):
        print(f"公司名称: {result['company_name']}, 综合推荐评分: {result['recommendation_score']}")

