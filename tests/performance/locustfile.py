"""
职航系统 - 压力测试（Locust）
测试场景：高并发用户访问、API限流验证、性能基准测试
"""
from locust import HttpUser, task, between, events
import time
import json


class JobSeekerUser(HttpUser):
    """求职者端用户行为模拟"""
    
    wait_time = between(1, 3)  # 用户操作间隔1-3秒
    
    @task(3)
    def search_jobs(self):
        """搜索岗位（高频操作）"""
        keywords = ["Python", "Java", "前端", "数据分析", "产品经理"]
        keyword = keywords[hash(str(time.time())) % len(keywords)]
        
        with self.client.get(
            f"/api/jobs/search?keyword={keyword}&page=1&page_size=10",
            name="/api/jobs/search",
            catch_response=True
        ) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"搜索失败: {response.status_code}")
    
    @task(2)
    def view_resume_list(self):
        """查看简历列表"""
        with self.client.get(
            "/api/resume/list",
            name="/api/resume/list",
            catch_response=True
        ) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"获取简历列表失败: {response.status_code}")
    
    @task(1)
    def get_learning_recommendations(self):
        """获取学习推荐"""
        with self.client.get(
            "/api/learning/recommendations",
            name="/api/learning/recommendations",
            catch_response=True
        ) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"获取学习推荐失败: {response.status_code}")


class HRUser(HttpUser):
    """HR端用户行为模拟"""
    
    wait_time = between(2, 5)  # HR操作间隔2-5秒
    
    @task(3)
    def view_job_list(self):
        """查看岗位列表"""
        with self.client.get(
            "/api/hr/jobs?page=1&page_size=10",
            name="/api/hr/jobs",
            catch_response=True
        ) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"获取岗位列表失败: {response.status_code}")
    
    @task(2)
    def view_candidates(self):
        """查看候选人列表"""
        with self.client.get(
            "/api/hr/candidates?page=1&page_size=10",
            name="/api/hr/candidates",
            catch_response=True
        ) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"获取候选人列表失败: {response.status_code}")
    
    @task(1)
    def view_dashboard(self):
        """查看数据看板"""
        with self.client.get(
            "/api/hr/dashboard",
            name="/api/hr/dashboard",
            catch_response=True
        ) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"获取数据看板失败: {response.status_code}")


class AuthUser(HttpUser):
    """认证相关压力测试"""
    
    wait_time = between(0.5, 1.5)
    
    @task(5)
    def login_with_valid_credentials(self):
        """使用有效凭据登录（最高频）"""
        timestamp = int(time.time()) % 1000
        
        with self.client.post(
            "/auth/login",
            json={"account": f"test_user", "password": "Test@123"},
            name="/auth/login",
            catch_response=True
        ) as response:
            if response.status_code == 200:
                response.success()
            elif response.status_code == 401:
                response.failure("认证失败")
            else:
                response.failure(f"登录请求失败: {response.status_code}")
    
    @task(2)
    def login_with_invalid_password(self):
        """使用错误密码登录（异常场景）"""
        with self.client.post(
            "/auth/login",
            json={"account": "test_user", "password": "wrong_password"},
            name="/auth/login (invalid)",
            catch_response=True
        ) as response:
            if response.status_code == 401:
                response.success()  # 预期返回401
            else:
                response.failure(f"预期401但得到: {response.status_code}")
    
    @task(1)
    def access_protected_endpoint_without_token(self):
        """无Token访问受保护端点"""
        with self.client.get(
            "/api/auth/me",
            name="/api/auth/me (no token)",
            catch_response=True
        ) as response:
            if response.status_code in [401, 403]:
                response.success()  # 预期被拒绝
            else:
                response.failure(f"预期401/403但得到: {response.status_code}")


class APIGatewayStressTest(HttpUser):
    """API网关压力测试 - 验证限流机制"""
    
    wait_time = between(0.1, 0.3)  # 极短间隔，触发限流
    
    @task(10)
    def rapid_api_requests(self):
        """快速发送API请求，测试限流"""
        with self.client.get(
            "/api/jobs/search?page=1",
            name="/api/jobs/search (stress)",
            catch_response=True
        ) as response:
            if response.status_code == 200:
                response.success()
            elif response.status_code == 429:
                response.success()  # 限流是预期行为
                print("⚠️ 触发限流保护！")
            else:
                response.failure(f"请求失败: {response.status_code}")


# Locust事件钩子 - 自定义统计
@events.test_start.add_listener
def on_test_start(environment, **kwargs):
    print("=" * 80)
    print("🚀 职航系统压力测试开始")
    print("=" * 80)
    print(f"目标服务器: {environment.host}")
    print(f"测试时间: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)


@events.test_stop.add_listener
def on_test_stop(environment, **kwargs):
    print("\n" + "=" * 80)
    print("✅ 压力测试完成")
    print("=" * 80)
    
    # 输出统计摘要
    stats = environment.runner.stats
    print(f"\n总请求数: {stats.total.num_requests}")
    print(f"失败请求数: {stats.total.num_failures}")
    print(f"成功率: {(1 - stats.total.fail_ratio) * 100:.2f}%")
    print(f"平均响应时间: {stats.total.avg_response_time:.2f}ms")
    print(f"中位数响应时间: {stats.total.median_response_time:.2f}ms")
    print(f"95%响应时间: {stats.total.get_response_time_percentile(0.95):.2f}ms")
    print(f"最大响应时间: {stats.total.max_response_time:.2f}ms")
    print("=" * 80)
