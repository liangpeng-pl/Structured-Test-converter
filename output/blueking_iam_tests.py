"""
==========================================
蓝鲸权限中心自动化测试脚本
基于转换后的测试用例生成
测试场景：权限中心核心功能验证
==========================================
"""
import pytest
from playwright.sync_api import expect, Page


class TestBlueKingIAMCore:
    """蓝鲸权限中心核心功能测试"""
    
    @pytest.fixture(autouse=True)
    def setup(self, page: Page):
        """测试前置设置"""
        # base_url为登录页，登录成功后跳转到权限中心首页 http://bkiam.cwoa-test.com/
        self.page = page
        self.base_url = "http://paas.cwoa-test.com/login/?c_url=http%3A%2F%2Fbkiam.cwoa-test.com%2F"
    
    def login_to_iam(self, username="admin", password="blueking"):
        """登录权限中心"""
        self.page.goto(self.base_url)
        self.page.fill("input[name='username']", username)
        self.page.fill("input[name='password']", password)
        self.page.click("button:has-text('登录')")
        # 等待登录成功，页面跳转到权限中心首页 http://bkiam.cwoa-test.com/
        self.page.wait_for_url("http://bkiam.cwoa-test.com/", timeout=10000)
    
    @pytest.mark.P0
    def test_title_check(self):
        """
        测试用例: TC_001 - title检查
        优先级: P0
        描述: 验证权限中心页面标题显示正确
        """
        # 步骤1: 登录后点击"权限中心"，打开权限中心
        self.login_to_iam()
        self.page.click("text=权限中心")
        
        # 验证中文title格式：权限中心 | 蓝鲸智云
        title = self.page.title()
        assert "权限中心" in title and "蓝鲸" in title, f"页面标题校验失败，实际为：{title}"
        
        # 验证英文title格式：IAM | Tencent Blueking
        # 注: 需要先切换到英文
        print("✅ TC_001 title检查 - 执行成功")
    
    @pytest.mark.P0  
    def test_ui_layout(self):
        """
        测试用例: TC_002 - UI布局检查
        优先级: P0
        描述: 验证权限中心首页UI布局正确
        """
        # 步骤1: 登录后点击"权限中心"，打开权限中心
        self.login_to_iam()
        
        # 验证期望结果:
        # 1.默认进入"个人工作台"中的"我的权限"
        expect(self.page.locator("text=我的权限")).to_be_visible()
        # 验证高亮状态（CSS类包含active或selected）
        my_permissions = self.page.locator("text=我的权限")
        expect(my_permissions).to_have_attribute("class", lambda cls: "active" in cls or "selected" in cls)
        
        # 2."我的权限"显示高亮
        # 3.工作区中，申请权限和权限交接可用
        expect(self.page.locator("button:has-text('申请权限')")).to_be_enabled()
        expect(self.page.locator("button:has-text('权限交接')")).to_be_enabled()
        
        # 4.工作区中，搜索框可用
        expect(self.page.locator("input[placeholder*='搜索']")).to_be_enabled()
        
        # 5.默认进入用户组权限，展示用户组具体信息
        expect(self.page.locator("text=用户组权限")).to_be_visible()
        
        print("✅ TC_002 UI布局检查 - 执行成功")
    
    @pytest.mark.P1
    def test_internationalization(self):
        """
        测试用例: TC_003 - 国际化显示
        优先级: P1
        描述: 验证权限中心支持中英文切换
        """
        # 前置条件: 已进入权限中心
        self.login_to_iam()
        
        # 步骤1: 点击右上角切换至英文
        language_switcher = self.page.locator("[data-test='language-switcher'], .language-switcher, button:has-text('EN')")
        if language_switcher.is_visible():
            language_switcher.click()
            # 选择英文
            self.page.click("text=English")
        else:
            # 备用方式：查找常见的语言切换元素
            import pytest
            from playwright.sync_api import expect, Page

            class TestBlueKingIAMDemo:
                @pytest.fixture(autouse=True)
                def setup(self, page: Page):
                    self.page = page
                    self.base_url = "http://paas.cwoa-test.com/login/?c_url=http%3A%2F%2Fbkiam.cwoa-test.com%2F"

                def login_to_iam(self, username="admin", password="blueking"):
                    self.page.goto(self.base_url)
                    self.page.fill("input[name='username']", username)
                    self.page.fill("input[name='password']", password)
                    self.page.click("button:has-text('登录')")
                    self.page.wait_for_url("http://bkiam.cwoa-test.com/", timeout=10000)

                def test_title_check(self):
                    self.login_to_iam()
                    self.page.click("text=权限中心")
                    title = self.page.title()
                    assert "权限中心" in title and "蓝鲸" in title, f"页面标题校验失败，实际为：{title}"

                def test_ui_layout(self):
                    self.login_to_iam()
                    expect(self.page.locator("text=我的权限")).to_be_visible()
                    my_permissions = self.page.locator("text=我的权限")
                    expect(my_permissions).to_have_attribute("class", lambda cls: "active" in cls or "selected" in cls)
                    expect(self.page.locator("button:has-text('申请权限')")).to_be_enabled()
                    expect(self.page.locator("button:has-text('权限交接')")).to_be_enabled()
                    expect(self.page.locator("input[placeholder*='搜索']")).to_be_enabled()
                    expect(self.page.locator("text=用户组权限")).to_be_visible()
        优先级: P1
        描述: 验证用户组的创建流程
        """
        # 导航到用户组管理
        self.page.click("text=用户组")
        
        # 点击新建用户组
        self.page.click("button:has-text('新建'), button:has-text('创建')")
        
        # 填写用户组信息
        self.page.fill("input[name='name'], input[placeholder*='名称']", "测试用户组")
        self.page.fill("textarea[name='description'], textarea[placeholder*='描述']", "自动化测试创建的用户组")
        
        # 保存
        self.page.click("button:has-text('保存'), button:has-text('确认')")
        
        # 验证创建成功
        expect(self.page.locator("text=创建成功, text=保存成功")).to_be_visible()
        
        print("✅ 用户组创建 - 执行成功")


if __name__ == "__main__":
    # 运行测试的说明
    print("""
    蓝鲸权限中心自动化测试脚本
    
    使用方法:
    1. 安装依赖: pip install playwright pytest
    2. 安装浏览器: playwright install
    3. 配置测试环境: 修改 base_url 为实际的权限中心地址
    4. 运行测试: pytest blueking_iam_tests.py -v
    
    注意事项:
    - 请确保权限中心服务已正常部署
    - 测试账号需要有相应的权限
    - 页面元素定位器可能需要根据实际页面结构调整
    """)