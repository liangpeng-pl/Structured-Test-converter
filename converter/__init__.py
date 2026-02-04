"""
结构化测试用例转换器 - 核心模块

本包提供以下功能：
- AssetLoader: 加载和管理测试资产（元素、操作、数据）
- ScriptGenerator: 生成Playwright测试脚本
- DataResolver: 解析数据引用和加密字段
- Validator: 验证配置文件和测试用例结构
"""

from .asset_loader import AssetLoader
from .script_generator import ScriptGenerator
from .data_resolver import DataResolver
from .validator import Validator

__version__ = "1.0.0"
__all__ = ['AssetLoader', 'ScriptGenerator', 'DataResolver', 'Validator']
