"""
数据解析器 - 处理测试数据引用、环境变量和加密字段
"""
import os
import re
from typing import Any, Dict, Optional
import yaml
from pathlib import Path
import base64


class DataResolver:
    """高级数据解析器，支持多种数据源和引用格式"""
    
    def __init__(self, config_dir: str = "config"):
        self.config_dir = Path(config_dir)
        self.test_data = self._load_test_data()
        self.env_vars = os.environ.copy()
    
    def _load_test_data(self) -> Dict[str, Any]:
        """加载测试数据文件"""
        data_file = self.config_dir / "test_data.yaml"
        if not data_file.exists():
            return {}
        
        with open(data_file, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f) or {}
    
    def resolve(self, reference: str, context: Optional[Dict[str, Any]] = None) -> str:
        """
        解析数据引用，支持多种格式:
        - users.admin.username -> YAML路径引用
        - ${ENV_VAR} -> 环境变量
        - {{context.var}} -> 上下文变量
        - @encrypt:base64:xxx -> 加密字段解密
        """
        if not reference or reference.strip() == "":
            return ""
        
        reference = str(reference).strip()
        
        # 1. 环境变量引用 ${VAR_NAME}
        if reference.startswith("${") and reference.endswith("}"):
            var_name = reference[2:-1]
            return self.env_vars.get(var_name, reference)
        
        # 2. 上下文变量引用 {{context.key}}
        if reference.startswith("{{") and reference.endswith("}}"):
            if context:
                key_path = reference[2:-2].strip()
                return self._resolve_nested_key(context, key_path)
            return reference
        
        # 3. 加密字段解密 @encrypt:method:encrypted_value
        if reference.startswith("@encrypt:"):
            return self._decrypt_value(reference)
        
        # 4. YAML数据路径引用 users.admin.username
        if "." in reference:
            return self._resolve_yaml_path(reference)
        
        # 5. 直接返回字面值
        return reference
    
    def _resolve_yaml_path(self, path: str) -> str:
        """解析YAML嵌套路径 (如: users.admin.username)"""
        keys = path.split('.')
        value = self.test_data
        
        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return path  # 路径不存在，返回原始值
        
        return str(value) if not isinstance(value, (dict, list)) else path
    
    def _resolve_nested_key(self, data: Dict[str, Any], key_path: str) -> str:
        """解析嵌套键路径"""
        keys = key_path.split('.')
        value = data
        
        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return key_path
        
        return str(value)
    
    def _decrypt_value(self, encrypted_ref: str) -> str:
        """
        解密加密字段
        格式: @encrypt:method:encrypted_value
        支持方法: base64, simple_xor
        """
        try:
            parts = encrypted_ref.split(":", 2)
            if len(parts) != 3:
                return encrypted_ref
            
            _, method, encrypted_value = parts
            
            if method == "base64":
                return base64.b64decode(encrypted_value).decode('utf-8')
            
            elif method == "simple_xor":
                # 简单XOR加密（仅示例，生产环境使用专业加密库）
                key = 42  # 固定密钥（实际应从安全存储获取）
                decrypted = ''.join(chr(ord(c) ^ key) for c in encrypted_value)
                return decrypted
            
            else:
                return encrypted_ref
        
        except Exception as e:
            print(f"⚠️ 解密失败: {encrypted_ref} - {str(e)}")
            return encrypted_ref
    
    def resolve_batch(self, references: Dict[str, str], context: Optional[Dict[str, Any]] = None) -> Dict[str, str]:
        """批量解析多个引用"""
        return {key: self.resolve(value, context) for key, value in references.items()}
    
    def get_environment_data(self, env_name: str = "staging") -> Dict[str, Any]:
        """获取指定环境的配置数据"""
        environments = self.test_data.get('environments', {})
        return environments.get(env_name, {})
    
    def get_user_data(self, user_role: str = "admin") -> Dict[str, str]:
        """获取指定用户的凭据数据"""
        users = self.test_data.get('users', {})
        return users.get(user_role, {})
    
    def substitute_in_text(self, text: str, context: Optional[Dict[str, Any]] = None) -> str:
        """
        在文本中批量替换所有引用
        例如: "登录用户 ${USER} 到 {{context.url}}" 
        """
        # 替换环境变量 ${VAR}
        text = re.sub(
            r'\$\{([^}]+)\}',
            lambda m: self.env_vars.get(m.group(1), m.group(0)),
            text
        )
        
        # 替换上下文变量 {{key}}
        if context:
            text = re.sub(
                r'\{\{([^}]+)\}\}',
                lambda m: str(self._resolve_nested_key(context, m.group(1).strip())),
                text
            )
        
        return text


# 工具函数：加密数据（用于生成加密配置）
def encrypt_value(value: str, method: str = "base64") -> str:
    """将敏感数据加密为配置格式"""
    if method == "base64":
        encrypted = base64.b64encode(value.encode('utf-8')).decode('utf-8')
        return f"@encrypt:base64:{encrypted}"
    
    elif method == "simple_xor":
        key = 42
        encrypted = ''.join(chr(ord(c) ^ key) for c in value)
        return f"@encrypt:simple_xor:{encrypted}"
    
    else:
        raise ValueError(f"不支持的加密方法: {method}")


if __name__ == "__main__":
    # 示例用法
    resolver = DataResolver()
    
    print("=== 数据解析器测试 ===")
    
    # 测试YAML路径解析
    username = resolver.resolve("users.admin.username")
    print(f"YAML路径: users.admin.username = {username}")
    
    # 测试环境变量（设置测试变量）
    os.environ['TEST_URL'] = "https://test.example.com"
    url = resolver.resolve("${TEST_URL}")
    print(f"环境变量: ${{TEST_URL}} = {url}")
    
    # 测试加密解密
    encrypted_pass = encrypt_value("SecretPassword123", "base64")
    print(f"加密后: {encrypted_pass}")
    decrypted_pass = resolver.resolve(encrypted_pass)
    print(f"解密后: {decrypted_pass}")
    
    # 测试上下文替换
    context = {'user': 'Alice', 'page': 'dashboard'}
    text = "用户 {{user}} 访问 {{page}}"
    result = resolver.substitute_in_text(text, context)
    print(f"文本替换: {result}")
