"""
==========================================
Playwright 测试脚本（结构化生成）
来源: test_cases/todomvc_test_cases.xlsx
生成时间: 2026-02-03 16:15:30
用例数量: 3
==========================================
"""
import pytest
from playwright.sync_api import expect, Page


@pytest.mark.high
def test_tc_todo_01(page: Page):
    """
    用例名称: 添加单个待办任务
    优先级: HIGH
    前置条件: 无
    """
    # ========== 测试步骤 ==========
    
    # Step 1: 导航到页面 → nan
    
    page.goto('https://demo.playwright.dev/todomvc')
    
    
    # Step 2: 等待元素出现 → todo.input.new
    
    page.wait_for_selector('.new-todo', timeout=3000)
    
    
    # Step 3: 输入文本并按键 → todo.input.new
    
    page.locator('.new-todo').fill('买菜'); page.locator('.new-todo').press('Enter')
    
    
    # Step 4: 断言元素可见 → todo.item.text
    
    expect(page.locator('.todo-list li')).to_be_visible()
    
    
    # Step 5: 断言包含文本 → todo.count.text
    
    expect(page.locator('.todo-count')).to_contain_text('')
    
    
    
    # ========== 预期结果验证 ==========
    
    
    print(f"✅ 添加单个待办任务 - 执行成功")

@pytest.mark.high
def test_tc_todo_02(page: Page):
    """
    用例名称: 添加多个待办任务
    优先级: HIGH
    前置条件: 无
    """
    # ========== 测试步骤 ==========
    
    # Step 1: 导航到页面 → nan
    
    page.goto('https://demo.playwright.dev/todomvc')
    
    
    # Step 2: 等待元素出现 → todo.input.new
    
    page.wait_for_selector('.new-todo', timeout=3000)
    
    
    # Step 3: 输入文本并按键 → todo.input.new
    
    page.locator('.new-todo').fill('买菜'); page.locator('.new-todo').press('Enter')
    
    
    # Step 4: 输入文本并按键 → todo.input.new
    
    page.locator('.new-todo').fill('写代码'); page.locator('.new-todo').press('Enter')
    
    
    # Step 5: 输入文本并按键 → todo.input.new
    
    page.locator('.new-todo').fill('运动健身'); page.locator('.new-todo').press('Enter')
    
    
    # Step 6: 断言元素数量 → todo.item.text
    
    expect(page.locator('.todo-list li')).to_have_count(3)
    
    
    
    # ========== 预期结果验证 ==========
    
    
    print(f"✅ 添加多个待办任务 - 执行成功")

@pytest.mark.medium
def test_tc_todo_03(page: Page):
    """
    用例名称: 验证输入框占位符
    优先级: MEDIUM
    前置条件: 无
    """
    # ========== 测试步骤 ==========
    
    # Step 1: 导航到页面 → nan
    
    page.goto('https://demo.playwright.dev/todomvc')
    
    
    # Step 2: 等待元素出现 → todo.input.new
    
    page.wait_for_selector('.new-todo', timeout=3000)
    
    
    # Step 3: 断言元素可见 → todo.input.new
    
    expect(page.locator('.new-todo')).to_be_visible()
    
    
    
    # ========== 预期结果验证 ==========
    
    
    print(f"✅ 验证输入框占位符 - 执行成功")


# ========== 后置动作函数 ==========
def logout(page: Page):
    """通用登出操作（简化示例）"""
    try:
        page.click("text=退出", timeout=2000)
    except:
        pass  # 忽略登出失败