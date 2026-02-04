"""
Pytest配置文件
配置Playwright使用已下载的Chromium浏览器
"""
import pytest
import os
from pathlib import Path

@pytest.fixture(scope='session')
def browser_type_launch_args(browser_type_launch_args):
    """
    配置浏览器启动参数
    使用完整的Chromium而不是headless shell
    """
    # 获取已安装的chromium路径
    playwright_dir = Path(os.environ.get('LOCALAPPDATA', '')) / 'ms-playwright'
    chromium_path = playwright_dir / 'chromium-1208' / 'chrome-win64' / 'chrome.exe'
    
    if chromium_path.exists():
        return {
            **browser_type_launch_args,
            'executable_path': str(chromium_path),
            'headless': False,  # 显示浏览器窗口，方便查看测试过程
        }
    else:
        # 如果找不到，使用默认配置
        return browser_type_launch_args

@pytest.fixture(scope='function')
def browser_context_args(browser_context_args):
    """
    配置浏览器上下文参数
    """
    return {
        **browser_context_args,
        'viewport': {
            'width': 1920,
            'height': 1080
        },
        'ignore_https_errors': True,
    }

@pytest.fixture(scope='function', autouse=True)
def slow_down():
    """
    减慢测试速度，便于观察
    取消autouse=True可以禁用此功能
    """
    import time
    yield
    time.sleep(0.5)  # 每个操作后暂停0.5秒
