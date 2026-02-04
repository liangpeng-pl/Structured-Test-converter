"""
AI驱动的测试资产管理器
用于智能扩展和维护 elements.yaml 和 actions.yaml
"""
import yaml
import re
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime

from .ai_config import AIConfig, PROMPTS, DEFAULT_CONFIG
from .ai_client import create_ai_client, AIClient


class AIAssetManager:
    """AI驱动的测试资产管理器"""
    
    def __init__(self, config_dir: str = "config", ai_config: AIConfig = None):
        self.config_dir = Path(config_dir)
        self.ai_config = ai_config or DEFAULT_CONFIG
        self.ai_client = create_ai_client(self.ai_config)
        
        # 加载现有资产
        self.elements = self._load_yaml("elements.yaml")
        self.actions = self._load_yaml("actions.yaml")
        
        # 变更历史
        self.change_history = []
    
    def _load_yaml(self, filename: str) -> Dict[str, Any]:
        """加载YAML配置文件"""
        filepath = self.config_dir / filename
        if filepath.exists():
            with open(filepath, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f) or {}
        return {}
    
    def _save_yaml(self, filename: str, data: Dict[str, Any]):
        """保存YAML配置文件"""
        filepath = self.config_dir / filename
        with open(filepath, 'w', encoding='utf-8') as f:
            yaml.dump(data, f, allow_unicode=True, default_flow_style=False, sort_keys=False)
    
    def _extract_yaml_from_response(self, response: str) -> str:
        """从AI响应中提取YAML内容"""
        # 尝试提取代码块中的YAML
        yaml_pattern = r'```(?:yaml)?\s*([\s\S]*?)```'
        matches = re.findall(yaml_pattern, response)
        if matches:
            return matches[0].strip()
        return response.strip()
    
    def _get_existing_elements_summary(self, page_name: str = None) -> str:
        """获取现有元素摘要"""
        summary = []
        pages = self.elements.get('pages', {})
        for pname, pdata in pages.items():
            if page_name and pname != page_name:
                continue
            elements = pdata.get('elements', {})
            for ename, edata in elements.items():
                semantic_id = edata.get('semantic_id', ename)
                summary.append(f"- {semantic_id}: {edata.get('business_name', '')}")
        return '\n'.join(summary) if summary else "暂无元素定义"
    
    def _get_existing_actions_summary(self) -> str:
        """获取现有操作摘要"""
        summary = []
        actions = self.actions.get('actions', {})
        for action_id, action_data in actions.items():
            summary.append(f"- {action_id}: {action_data.get('desc', '')}")
        return '\n'.join(summary) if summary else "暂无操作定义"
    
    # ==================== 元素管理 ====================
    
    def suggest_element(self, description: str, page_name: str = None, 
                       url: str = None) -> Dict[str, Any]:
        """
        根据描述智能生成元素配置建议
        
        Args:
            description: 元素的业务描述，如"登录按钮"、"用户名输入框"
            page_name: 所属页面名称
            url: 页面URL
            
        Returns:
            生成的元素配置字典
        """
        prompt = PROMPTS["element_suggest"].format(
            page_name=page_name or "unknown_page",
            description=description,
            url=url or "未指定",
            existing_elements=self._get_existing_elements_summary(page_name)
        )
        
        response = self.ai_client.complete(prompt)
        yaml_content = self._extract_yaml_from_response(response)
        
        try:
            element_config = yaml.safe_load(yaml_content)
            return {
                "success": True,
                "config": element_config,
                "raw_response": response
            }
        except yaml.YAMLError as e:
            return {
                "success": False,
                "error": f"YAML解析失败: {str(e)}",
                "raw_response": response
            }
    
    def add_element(self, page_name: str, element_name: str, 
                   element_config: Dict[str, Any], auto_save: bool = True) -> bool:
        """
        添加元素到配置
        
        Args:
            page_name: 页面名称
            element_name: 元素名称
            element_config: 元素配置
            auto_save: 是否自动保存
            
        Returns:
            是否添加成功
        """
        if 'pages' not in self.elements:
            self.elements['pages'] = {}
        
        if page_name not in self.elements['pages']:
            self.elements['pages'][page_name] = {'elements': {}}
        
        if 'elements' not in self.elements['pages'][page_name]:
            self.elements['pages'][page_name]['elements'] = {}
        
        self.elements['pages'][page_name]['elements'][element_name] = element_config
        
        # 记录变更
        self.change_history.append({
            "type": "add_element",
            "page": page_name,
            "element": element_name,
            "config": element_config,
            "timestamp": datetime.now().isoformat()
        })
        
        if auto_save:
            self._save_yaml("elements.yaml", self.elements)
        
        return True
    
    def batch_suggest_elements(self, page_info: str, url: str, 
                              page_name: str = None) -> Dict[str, Any]:
        """
        批量分析页面并生成元素配置
        
        Args:
            page_info: 页面信息（HTML片段或描述）
            url: 页面URL
            page_name: 页面名称
            
        Returns:
            生成的元素配置
        """
        prompt = PROMPTS["batch_element_extract"].format(
            page_info=page_info,
            url=url
        )
        
        response = self.ai_client.complete(prompt)
        yaml_content = self._extract_yaml_from_response(response)
        
        try:
            elements_config = yaml.safe_load(yaml_content)
            return {
                "success": True,
                "page_name": page_name or self._generate_page_name(url),
                "elements": elements_config,
                "raw_response": response
            }
        except yaml.YAMLError as e:
            return {
                "success": False,
                "error": f"YAML解析失败: {str(e)}",
                "raw_response": response
            }
    
    def _generate_page_name(self, url: str) -> str:
        """从URL生成页面名称"""
        from urllib.parse import urlparse
        parsed = urlparse(url)
        path = parsed.path.strip('/')
        if path:
            return path.replace('/', '_').replace('-', '_') + '_page'
        return 'home_page'
    
    # ==================== 操作管理 ====================
    
    def suggest_action(self, description: str) -> Dict[str, Any]:
        """
        根据描述智能生成操作配置建议
        
        Args:
            description: 操作的业务描述，如"双击元素"、"拖拽到目标位置"
            
        Returns:
            生成的操作配置字典
        """
        prompt = PROMPTS["action_suggest"].format(
            description=description,
            existing_actions=self._get_existing_actions_summary()
        )
        
        response = self.ai_client.complete(prompt)
        yaml_content = self._extract_yaml_from_response(response)
        
        try:
            action_config = yaml.safe_load(yaml_content)
            return {
                "success": True,
                "config": action_config,
                "raw_response": response
            }
        except yaml.YAMLError as e:
            return {
                "success": False,
                "error": f"YAML解析失败: {str(e)}",
                "raw_response": response
            }
    
    def add_action(self, action_id: str, action_config: Dict[str, Any], 
                  auto_save: bool = True) -> bool:
        """
        添加操作到配置
        
        Args:
            action_id: 操作ID
            action_config: 操作配置
            auto_save: 是否自动保存
            
        Returns:
            是否添加成功
        """
        if 'actions' not in self.actions:
            self.actions['actions'] = {}
        
        self.actions['actions'][action_id] = action_config
        
        # 记录变更
        self.change_history.append({
            "type": "add_action",
            "action_id": action_id,
            "config": action_config,
            "timestamp": datetime.now().isoformat()
        })
        
        if auto_save:
            self._save_yaml("actions.yaml", self.actions)
        
        return True
    
    # ==================== 资产检索与匹配 ====================
    
    def find_similar_element(self, description: str, threshold: float = 0.7) -> List[Dict]:
        """
        查找相似元素（基于描述匹配）
        
        Args:
            description: 元素描述
            threshold: 相似度阈值
            
        Returns:
            相似元素列表
        """
        results = []
        pages = self.elements.get('pages', {})
        
        desc_lower = description.lower()
        keywords = set(desc_lower.split())
        
        for page_name, page_data in pages.items():
            for elem_name, elem_data in page_data.get('elements', {}).items():
                business_name = elem_data.get('business_name', '').lower()
                semantic_id = elem_data.get('semantic_id', '').lower()
                tags = [t.lower() for t in elem_data.get('tags', [])]
                
                # 简单的关键词匹配评分
                score = 0
                all_text = f"{business_name} {semantic_id} {' '.join(tags)}"
                for keyword in keywords:
                    if keyword in all_text:
                        score += 1
                
                if keywords:
                    similarity = score / len(keywords)
                    if similarity >= threshold:
                        results.append({
                            "page": page_name,
                            "element": elem_name,
                            "semantic_id": elem_data.get('semantic_id'),
                            "business_name": elem_data.get('business_name'),
                            "similarity": similarity
                        })
        
        return sorted(results, key=lambda x: x['similarity'], reverse=True)
    
    def find_similar_action(self, description: str) -> List[Dict]:
        """
        查找相似操作
        
        Args:
            description: 操作描述
            
        Returns:
            相似操作列表
        """
        results = []
        actions = self.actions.get('actions', {})
        
        desc_lower = description.lower()
        
        for action_id, action_data in actions.items():
            action_desc = action_data.get('desc', '').lower()
            
            # 简单匹配
            if any(word in action_desc or word in action_id.lower() 
                   for word in desc_lower.split()):
                results.append({
                    "action_id": action_id,
                    "desc": action_data.get('desc'),
                    "params": action_data.get('params', [])
                })
        
        return results
    
    # ==================== 资产验证与优化 ====================
    
    def validate_assets(self) -> Dict[str, List[str]]:
        """
        验证资产配置的完整性和一致性
        
        Returns:
            验证结果（errors和warnings）
        """
        errors = []
        warnings = []
        
        # 验证元素
        pages = self.elements.get('pages', {})
        semantic_ids = set()
        
        for page_name, page_data in pages.items():
            if not page_data.get('elements'):
                warnings.append(f"页面 {page_name} 没有定义任何元素")
                continue
            
            for elem_name, elem_data in page_data.get('elements', {}).items():
                # 检查必需字段
                if 'semantic_id' not in elem_data:
                    errors.append(f"元素 {page_name}.{elem_name} 缺少 semantic_id")
                else:
                    sid = elem_data['semantic_id']
                    if sid in semantic_ids:
                        errors.append(f"重复的 semantic_id: {sid}")
                    semantic_ids.add(sid)
                
                if 'locators' not in elem_data or not elem_data['locators']:
                    errors.append(f"元素 {page_name}.{elem_name} 缺少定位器")
                
                if 'type' not in elem_data:
                    warnings.append(f"元素 {page_name}.{elem_name} 缺少 type 字段")
        
        # 验证操作
        actions = self.actions.get('actions', {})
        for action_id, action_data in actions.items():
            if 'code_template' not in action_data:
                errors.append(f"操作 {action_id} 缺少 code_template")
            if 'desc' not in action_data:
                warnings.append(f"操作 {action_id} 缺少描述")
        
        return {
            "errors": errors,
            "warnings": warnings,
            "valid": len(errors) == 0
        }
    
    def get_change_history(self) -> List[Dict]:
        """获取变更历史"""
        return self.change_history
    
    def export_assets_summary(self) -> Dict[str, Any]:
        """导出资产摘要"""
        pages = self.elements.get('pages', {})
        actions = self.actions.get('actions', {})
        
        element_count = sum(
            len(p.get('elements', {})) for p in pages.values()
        )
        
        return {
            "pages": list(pages.keys()),
            "page_count": len(pages),
            "element_count": element_count,
            "action_count": len(actions),
            "actions": list(actions.keys())
        }


# ==================== 命令行接口 ====================

def main():
    """命令行入口"""
    import argparse
    
    parser = argparse.ArgumentParser(description='AI资产管理器')
    subparsers = parser.add_subparsers(dest='command', help='可用命令')
    
    # suggest-element 命令
    elem_parser = subparsers.add_parser('suggest-element', help='生成元素配置建议')
    elem_parser.add_argument('--desc', required=True, help='元素描述')
    elem_parser.add_argument('--page', help='页面名称')
    elem_parser.add_argument('--url', help='页面URL')
    
    # suggest-action 命令
    action_parser = subparsers.add_parser('suggest-action', help='生成操作配置建议')
    action_parser.add_argument('--desc', required=True, help='操作描述')
    
    # validate 命令
    subparsers.add_parser('validate', help='验证资产配置')
    
    # summary 命令
    subparsers.add_parser('summary', help='显示资产摘要')
    
    args = parser.parse_args()
    
    manager = AIAssetManager()
    
    if args.command == 'suggest-element':
        result = manager.suggest_element(
            description=args.desc,
            page_name=args.page,
            url=args.url
        )
        if result['success']:
            print("✅ 生成的元素配置：")
            print(yaml.dump(result['config'], allow_unicode=True, default_flow_style=False))
        else:
            print(f"❌ 生成失败: {result.get('error')}")
            print(f"原始响应: {result.get('raw_response')}")
    
    elif args.command == 'suggest-action':
        result = manager.suggest_action(description=args.desc)
        if result['success']:
            print("✅ 生成的操作配置：")
            print(yaml.dump(result['config'], allow_unicode=True, default_flow_style=False))
        else:
            print(f"❌ 生成失败: {result.get('error')}")
    
    elif args.command == 'validate':
        result = manager.validate_assets()
        if result['valid']:
            print("✅ 资产配置验证通过")
        else:
            print("❌ 发现以下问题：")
            for error in result['errors']:
                print(f"  错误: {error}")
        for warning in result['warnings']:
            print(f"  警告: {warning}")
    
    elif args.command == 'summary':
        summary = manager.export_assets_summary()
        print("📊 资产摘要：")
        print(f"  页面数量: {summary['page_count']}")
        print(f"  元素数量: {summary['element_count']}")
        print(f"  操作数量: {summary['action_count']}")
        print(f"  页面列表: {', '.join(summary['pages'])}")
    
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
