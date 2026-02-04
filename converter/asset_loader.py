import yaml
import pandas as pd
from pathlib import Path
from typing import Dict, Any

class AssetLoader:
    """加载结构化资产库（元素/操作/数据）"""
    
    def __init__(self, config_dir: str = "config"):
        self.config_dir = Path(config_dir)
        self.elements = self._load_yaml("elements.yaml")
        self.actions = self._load_yaml("actions.yaml")
        self.test_data = self._load_yaml("test_data.yaml")
    
    def _load_yaml(self, filename: str) -> Dict[str, Any]:
        filepath = self.config_dir / filename
        if not filepath.exists():
            raise FileNotFoundError(f"配置文件缺失: {filepath}")
        with open(filepath, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    
    def get_element_locator(self, element_id: str) -> str:
        """根据语义ID获取最优定位器"""
        for page_name, page_data in self.elements.get('pages', {}).items():
            for elem_key, elem_data in page_data.get('elements', {}).items():
                if elem_data.get('semantic_id') == element_id:
                    return elem_data['locators'][0]  # 返回首选定位器
        raise ValueError(f"❌ 元素未定义: {element_id}")
    
    def get_action_template(self, action_id: str) -> Dict[str, Any]:
        """获取操作模板及元数据"""
        action = self.actions['actions'].get(action_id)
        if not action:
            raise ValueError(f"❌ 操作未定义: {action_id}")
        return action
    
    def resolve_data_ref(self, data_ref: str) -> str:
        """解析数据引用（如: users.admin.username）"""
        if not data_ref or pd.isna(data_ref):
            return ""
        
        keys = data_ref.split('.')
        value = self.test_data
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return data_ref  # 未解析则原样返回
        return str(value) if not isinstance(value, (dict, list)) else data_ref