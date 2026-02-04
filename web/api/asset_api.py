"""
资产管理API
提供elements.yaml和actions.yaml的查询和管理
"""
import yaml
from pathlib import Path
from typing import List, Optional, Dict, Any
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

router = APIRouter()

# 项目根目录
ROOT_DIR = Path(__file__).parent.parent.parent
CONFIG_DIR = ROOT_DIR / "config"


# ==================== 数据模型 ====================

class ElementConfig(BaseModel):
    """元素配置"""
    semantic_id: str
    business_name: str
    locators: List[str]
    type: str
    tags: Optional[List[str]] = []


class ActionConfig(BaseModel):
    """操作配置"""
    desc: str
    params: List[str]
    code_template: str
    compatible_types: Optional[List[str]] = ["*"]


# ==================== API端点 ====================

@router.get("/elements")
async def get_all_elements():
    """获取所有元素定义"""
    try:
        elements_path = CONFIG_DIR / "elements.yaml"
        with open(elements_path, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f) or {}
        
        # 扁平化处理
        result = []
        pages = data.get('pages', {})
        
        for page_name, page_data in pages.items():
            page_url = page_data.get('url', '')
            
            # 添加页面URL作为特殊元素
            result.append({
                "page": page_name,
                "element_key": "url",
                "semantic_id": f"{page_name}.url",
                "business_name": f"{page_name}页面URL",
                "type": "url",
                "locators": [page_url],
                "tags": ["页面", "导航"]
            })
            
            # 添加页面元素
            for elem_key, elem_data in page_data.get('elements', {}).items():
                result.append({
                    "page": page_name,
                    "element_key": elem_key,
                    "semantic_id": elem_data.get('semantic_id', f"{page_name}.{elem_key}"),
                    "business_name": elem_data.get('business_name', elem_key),
                    "type": elem_data.get('type', 'unknown'),
                    "locators": elem_data.get('locators', []),
                    "tags": elem_data.get('tags', [])
                })
        
        return {
            "success": True,
            "total": len(result),
            "elements": result,
            "pages": list(pages.keys())
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/actions")
async def get_all_actions():
    """获取所有操作定义"""
    try:
        actions_path = CONFIG_DIR / "actions.yaml"
        with open(actions_path, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f) or {}
        
        actions = data.get('actions', {})
        result = []
        
        # 按类别分组
        categories = {}
        for action_id, action_data in actions.items():
            category = action_id.split('.')[0] if '.' in action_id else 'other'
            
            action_info = {
                "action_id": action_id,
                "category": category,
                "desc": action_data.get('desc', ''),
                "params": action_data.get('params', []),
                "code_template": action_data.get('code_template', ''),
                "compatible_types": action_data.get('compatible_types', ['*'])
            }
            
            result.append(action_info)
            
            if category not in categories:
                categories[category] = []
            categories[category].append(action_info)
        
        return {
            "success": True,
            "total": len(result),
            "actions": result,
            "categories": categories
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/test-data")
async def get_test_data():
    """获取测试数据定义"""
    try:
        data_path = CONFIG_DIR / "test_data.yaml"
        with open(data_path, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f) or {}
        
        # 递归获取所有数据路径
        def flatten_data(obj, prefix=""):
            paths = []
            if isinstance(obj, dict):
                for key, value in obj.items():
                    new_prefix = f"{prefix}.{key}" if prefix else key
                    if isinstance(value, dict):
                        paths.extend(flatten_data(value, new_prefix))
                    else:
                        paths.append({
                            "path": new_prefix,
                            "value": str(value) if not isinstance(value, (dict, list)) else "[复杂类型]",
                            "type": type(value).__name__
                        })
            return paths
        
        flat_data = flatten_data(data)
        
        return {
            "success": True,
            "total": len(flat_data),
            "data_paths": flat_data,
            "raw_data": data
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/summary")
async def get_assets_summary():
    """获取资产摘要"""
    try:
        # 读取elements
        elements_path = CONFIG_DIR / "elements.yaml"
        with open(elements_path, 'r', encoding='utf-8') as f:
            elements_data = yaml.safe_load(f) or {}
        
        # 读取actions
        actions_path = CONFIG_DIR / "actions.yaml"
        with open(actions_path, 'r', encoding='utf-8') as f:
            actions_data = yaml.safe_load(f) or {}
        
        # 读取test_data
        data_path = CONFIG_DIR / "test_data.yaml"
        with open(data_path, 'r', encoding='utf-8') as f:
            test_data = yaml.safe_load(f) or {}
        
        # 统计
        pages = elements_data.get('pages', {})
        page_count = len(pages)
        element_count = sum(len(p.get('elements', {})) for p in pages.values())
        action_count = len(actions_data.get('actions', {}))
        
        # 获取操作类别
        action_categories = set()
        for action_id in actions_data.get('actions', {}).keys():
            if '.' in action_id:
                action_categories.add(action_id.split('.')[0])
        
        return {
            "success": True,
            "summary": {
                "pages": page_count,
                "elements": element_count,
                "actions": action_count,
                "action_categories": list(action_categories),
                "page_names": list(pages.keys()),
                "data_keys": list(test_data.keys())
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/elements/add")
async def add_element(page_name: str, element_key: str, config: ElementConfig):
    """添加新元素"""
    try:
        elements_path = CONFIG_DIR / "elements.yaml"
        with open(elements_path, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f) or {'pages': {}}
        
        # 确保页面存在
        if page_name not in data['pages']:
            data['pages'][page_name] = {'url': '', 'elements': {}}
        
        if 'elements' not in data['pages'][page_name]:
            data['pages'][page_name]['elements'] = {}
        
        # 添加元素
        data['pages'][page_name]['elements'][element_key] = {
            'semantic_id': config.semantic_id,
            'business_name': config.business_name,
            'locators': config.locators,
            'type': config.type,
            'tags': config.tags or []
        }
        
        # 保存
        with open(elements_path, 'w', encoding='utf-8') as f:
            yaml.dump(data, f, allow_unicode=True, default_flow_style=False)
        
        return {"success": True, "message": f"元素 {element_key} 已添加到 {page_name}"}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/actions/add")
async def add_action(action_id: str, config: ActionConfig):
    """添加新操作"""
    try:
        actions_path = CONFIG_DIR / "actions.yaml"
        with open(actions_path, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f) or {'actions': {}}
        
        if 'actions' not in data:
            data['actions'] = {}
        
        # 添加操作
        data['actions'][action_id] = {
            'desc': config.desc,
            'params': config.params,
            'code_template': config.code_template,
            'compatible_types': config.compatible_types or ['*']
        }
        
        # 保存
        with open(actions_path, 'w', encoding='utf-8') as f:
            yaml.dump(data, f, allow_unicode=True, default_flow_style=False)
        
        return {"success": True, "message": f"操作 {action_id} 已添加"}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
