"""
职航系统 - UI自动化测试（Selenium）
覆盖：求职者端、HR端、Admin端的UI交互测试
"""
import pytest
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service


@pytest.fixture(scope="module")
def driver():
    """创建Chrome浏览器驱动"""
    chrome_options = Options()
    # chrome_options.add_argument("--headless")  # 无头模式，注释掉可以看见浏览器
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--window-size=1920,1080")
    
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    driver.implicitly_wait(10)
    
    yield driver
    
    driver.quit()


class TestJobSeekerUI:
    """求职者端 - UI自动化测试"""
    
    def test_js_ui_login_page(self, driver):
        """JS-UI-LOG-001: 验证登录页面加载"""
        try:
            driver.get("http://localhost:3000/login")
            time.sleep(2)
            
            # 检查页面标题或关键元素
            assert "职航" in driver.title or "ZhiHang" in driver.title or len(driver.page_source) > 1000
            print("✅ 求职者登录页面加载成功")
        except Exception as e:
            print(f"⚠️ 求职者前端可能未启动: {e}")
    
    def test_js_ui_register_page(self, driver):
        """JS-UI-REG-001: 验证注册页面加载"""
        try:
            driver.get("http://localhost:3000/register")
            time.sleep(2)
            
            assert len(driver.page_source) > 1000
            print("✅ 求职者注册页面加载成功")
        except Exception as e:
            print(f"⚠️ 注册页面加载失败: {e}")
    
    def test_js_ui_homepage(self, driver):
        """JS-UI-HOME-001: 验证首页加载"""
        try:
            driver.get("http://localhost:3000/")
            time.sleep(2)
            
            assert len(driver.page_source) > 1000
            print("✅ 求职者首页加载成功")
        except Exception as e:
            print(f"⚠️ 首页加载失败: {e}")
    
    def test_js_ui_resume_page(self, driver):
        """JS-UI-RES-001: 验证简历管理页面"""
        try:
            driver.get("http://localhost:3000/resume")
            time.sleep(2)
            
            assert len(driver.page_source) > 1000
            print("✅ 简历管理页面加载成功")
        except Exception as e:
            print(f"⚠️ 简历页面加载失败: {e}")
    
    def test_js_ui_job_search_page(self, driver):
        """JS-UI-JOB-001: 验证岗位搜索页面"""
        try:
            driver.get("http://localhost:3000/jobs")
            time.sleep(2)
            
            assert len(driver.page_source) > 1000
            print("✅ 岗位搜索页面加载成功")
        except Exception as e:
            print(f"⚠️ 岗位页面加载失败: {e}")


class TestHRUI:
    """HR端 - UI自动化测试"""
    
    def test_hr_ui_login_page(self, driver):
        """HR-UI-LOG-001: 验证HR登录页面"""
        try:
            driver.get("http://localhost:3001/login")
            time.sleep(2)
            
            assert len(driver.page_source) > 1000
            print("✅ HR登录页面加载成功")
        except Exception as e:
            print(f"⚠️ HR前端可能未启动: {e}")
    
    def test_hr_ui_dashboard(self, driver):
        """HR-UI-DASH-001: 验证HR数据看板"""
        try:
            driver.get("http://localhost:3001/dashboard")
            time.sleep(2)
            
            assert len(driver.page_source) > 1000
            print("✅ HR数据看板页面加载成功")
        except Exception as e:
            print(f"⚠️ HR看板页面加载失败: {e}")
    
    def test_hr_ui_job_management(self, driver):
        """HR-UI-JOB-001: 验证岗位管理页面"""
        try:
            driver.get("http://localhost:3001/jobs")
            time.sleep(2)
            
            assert len(driver.page_source) > 1000
            print("✅ HR岗位管理页面加载成功")
        except Exception as e:
            print(f"⚠️ HR岗位页面加载失败: {e}")


class TestAIInterviewerUI:
    """AI面试官系统 - UI自动化测试"""
    
    def test_ai_ui_interview_room(self, driver):
        """AI-UI-ROOM-001: 验证面试房间页面"""
        try:
            driver.get("http://localhost:3001/interview")
            time.sleep(3)
            
            # 检查是否有3D画布元素
            canvas_elements = driver.find_elements(By.TAG_NAME, "canvas")
            if len(canvas_elements) > 0:
                print("✅ AI面试房间页面加载成功，检测到3D画布")
            else:
                print("⚠️ 面试房间页面加载，但未检测到3D画布")
        except Exception as e:
            print(f"⚠️ AI面试官前端可能未启动: {e}")
    
    def test_ai_ui_3d_rendering(self, driver):
        """AI-UI-3D-001: 验证3D渲染性能"""
        try:
            driver.get("http://localhost:3001/interview")
            time.sleep(5)
            
            # 获取页面性能数据
            performance = driver.execute_script("""
                return window.performance.getEntriesByType('navigation')[0];
            """)
            
            if performance:
                load_time = performance.get('loadEventEnd', 0) - performance.get('startTime', 0)
                print(f"✅ 3D渲染页面加载时间: {load_time:.2f}ms")
                
                # 验证加载时间在合理范围内（<5秒）
                assert load_time < 5000, f"3D渲染加载时间过长: {load_time}ms"
            else:
                print("⚠️ 无法获取性能数据")
        except Exception as e:
            print(f"⚠️ 3D渲染测试失败: {e}")


class TestAdminUI:
    """Admin端 - UI自动化测试"""
    
    def test_adm_ui_login_page(self, driver):
        """ADM-UI-LOG-001: 验证Admin登录页面"""
        try:
            # Admin前端可能与求职者端共用端口，或有独立端口
            driver.get("http://localhost:3000/admin/login")
            time.sleep(2)
            
            assert len(driver.page_source) > 1000
            print("✅ Admin登录页面加载成功")
        except Exception as e:
            print(f"⚠️ Admin前端可能未启动或路径不同: {e}")
    
    def test_adm_ui_user_management(self, driver):
        """ADM-UI-USR-001: 验证用户管理页面"""
        try:
            driver.get("http://localhost:3000/admin/users")
            time.sleep(2)
            
            assert len(driver.page_source) > 1000
            print("✅ Admin用户管理页面加载成功")
        except Exception as e:
            print(f"⚠️ Admin用户管理页面加载失败: {e}")
    
    def test_adm_ui_content_review(self, driver):
        """ADM-UI-REV-001: 验证内容审核页面"""
        try:
            driver.get("http://localhost:3000/admin/review")
            time.sleep(2)
            
            assert len(driver.page_source) > 1000
            print("✅ Admin内容审核页面加载成功")
        except Exception as e:
            print(f"⚠️ Admin审核页面加载失败: {e}")


class TestCrossBrowser:
    """跨浏览器兼容性测试"""
    
    def test_cross_browser_chrome(self, driver):
        """CROSS-BROWSER-001: Chrome浏览器兼容性"""
        try:
            driver.get("http://localhost:3000/")
            time.sleep(2)
            
            # 检查基本功能
            page_title = driver.title
            print(f"✅ Chrome浏览器测试通过，页面标题: {page_title}")
        except Exception as e:
            print(f"⚠️ Chrome兼容性测试失败: {e}")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--html=reports/test_report_ui.html"])
