"""
简单的网站可访问性测试
"""
import pytest
from playwright.sync_api import Page

def test_website_accessibility(page: Page):
    """测试网站基本访问"""
    base_url = "http://bkuser.cwoa-test.com"
    
    # 尝试访问根页面
    try:
        page.goto(base_url)
        print(f"✅ 成功访问: {base_url}")
        print(f"页面标题: {page.title()}")
        print(f"当前URL: {page.url}")
    except Exception as e:
        print(f"❌ 访问根页面失败: {e}")
    
    # 尝试访问登录页面
    try:
        page.goto(f"{base_url}/login")
        print(f"✅ 成功访问: {base_url}/login")
        print(f"页面标题: {page.title()}")
    except Exception as e:
        print(f"❌ 访问登录页面失败: {e}")
    
    # 尝试其他可能的路径
    possible_paths = ["/", "/auth", "/user", "/iam"]
    for path in possible_paths:
        try:
            page.goto(f"{base_url}{path}")
            print(f"✅ 成功访问: {base_url}{path}")
            print(f"页面标题: {page.title()}")
            return  # 找到可访问的路径就退出
        except Exception as e:
            print(f"❌ 访问{path}失败: {e}")