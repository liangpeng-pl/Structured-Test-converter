"""
AI客户端封装
统一接口支持多种AI后端
"""
import json
from typing import Dict, Any, Optional, List
from abc import ABC, abstractmethod

from .ai_config import AIConfig, AIProvider, DEFAULT_CONFIG


class AIClient(ABC):
    """AI客户端抽象基类"""
    
    @abstractmethod
    def chat(self, messages: List[Dict[str, str]], **kwargs) -> str:
        """发送聊天请求"""
        pass
    
    @abstractmethod
    def complete(self, prompt: str, **kwargs) -> str:
        """发送补全请求"""
        pass


class OpenAIClient(AIClient):
    """OpenAI客户端"""
    
    def __init__(self, config: AIConfig):
        self.config = config
        try:
            from openai import OpenAI
            self.client = OpenAI(
                api_key=config.api_key,
                base_url=config.api_base,
                timeout=config.timeout
            )
        except ImportError:
            raise ImportError("请安装openai包: pip install openai")
    
    def chat(self, messages: List[Dict[str, str]], **kwargs) -> str:
        response = self.client.chat.completions.create(
            model=kwargs.get('model', self.config.model),
            messages=messages,
            temperature=kwargs.get('temperature', self.config.temperature),
            max_tokens=kwargs.get('max_tokens', self.config.max_tokens),
        )
        return response.choices[0].message.content
    
    def complete(self, prompt: str, **kwargs) -> str:
        return self.chat([{"role": "user", "content": prompt}], **kwargs)


class AzureOpenAIClient(AIClient):
    """Azure OpenAI客户端"""
    
    def __init__(self, config: AIConfig):
        self.config = config
        try:
            from openai import AzureOpenAI
            self.client = AzureOpenAI(
                api_key=config.api_key,
                api_version=config.azure_api_version,
                azure_endpoint=config.api_base,
                timeout=config.timeout
            )
        except ImportError:
            raise ImportError("请安装openai包: pip install openai")
    
    def chat(self, messages: List[Dict[str, str]], **kwargs) -> str:
        response = self.client.chat.completions.create(
            model=self.config.azure_deployment,
            messages=messages,
            temperature=kwargs.get('temperature', self.config.temperature),
            max_tokens=kwargs.get('max_tokens', self.config.max_tokens),
        )
        return response.choices[0].message.content
    
    def complete(self, prompt: str, **kwargs) -> str:
        return self.chat([{"role": "user", "content": prompt}], **kwargs)


class OllamaClient(AIClient):
    """Ollama本地LLM客户端"""
    
    def __init__(self, config: AIConfig):
        self.config = config
        self.base_url = config.ollama_host
        try:
            import requests
            self.requests = requests
        except ImportError:
            raise ImportError("请安装requests包: pip install requests")
    
    def chat(self, messages: List[Dict[str, str]], **kwargs) -> str:
        response = self.requests.post(
            f"{self.base_url}/api/chat",
            json={
                "model": kwargs.get('model', self.config.model),
                "messages": messages,
                "stream": False,
                "options": {
                    "temperature": kwargs.get('temperature', self.config.temperature),
                }
            },
            timeout=self.config.timeout
        )
        response.raise_for_status()
        return response.json()['message']['content']
    
    def complete(self, prompt: str, **kwargs) -> str:
        response = self.requests.post(
            f"{self.base_url}/api/generate",
            json={
                "model": kwargs.get('model', self.config.model),
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": kwargs.get('temperature', self.config.temperature),
                }
            },
            timeout=self.config.timeout
        )
        response.raise_for_status()
        return response.json()['response']


class MockAIClient(AIClient):
    """模拟AI客户端（用于测试和演示）"""
    
    def __init__(self, config: AIConfig = None):
        self.config = config or DEFAULT_CONFIG
    
    def chat(self, messages: List[Dict[str, str]], **kwargs) -> str:
        # 返回模拟响应
        last_message = messages[-1]['content'] if messages else ""
        
        if "元素" in last_message or "element" in last_message.lower():
            return self._mock_element_response()
        elif "操作" in last_message or "action" in last_message.lower():
            return self._mock_action_response()
        elif "用例" in last_message or "case" in last_message.lower():
            return self._mock_case_response()
        else:
            return "模拟AI响应：请提供更具体的需求描述。"
    
    def complete(self, prompt: str, **kwargs) -> str:
        return self.chat([{"role": "user", "content": prompt}], **kwargs)
    
    def _mock_element_response(self) -> str:
        return """```yaml
new_element:
  semantic_id: "page.new.element"
  business_name: "新元素"
  locators:
    - "#new-element-id"
    - ".new-element-class"
  type: "button"
  tags: ["示例", "模拟"]
```"""
    
    def _mock_action_response(self) -> str:
        return """```yaml
custom.action:
  desc: "自定义操作"
  params: ["locator", "value"]
  code_template: "page.locator('{{locator}}').custom_action('{{value}}')"
  compatible_types: ["*"]
```"""
    
    def _mock_case_response(self) -> str:
        return """用例ID,用例名称,前置条件,步骤序号,操作ID,目标元素ID,数据引用,预期结果ID,后置动作,优先级
TC_MOCK_01,模拟测试用例,无,1,navigate.to,page.url,environments.test.base_url,,clear_all,high
TC_MOCK_01,模拟测试用例,无,2,click.button,page.button,,,,,"""


def create_ai_client(config: AIConfig = None) -> AIClient:
    """创建AI客户端工厂方法"""
    config = config or DEFAULT_CONFIG
    
    # 如果没有配置API密钥，使用模拟客户端
    if not config.api_key and config.provider in [AIProvider.OPENAI, AIProvider.AZURE_OPENAI]:
        print("⚠️ 未配置AI API密钥，使用模拟客户端（仅用于演示）")
        return MockAIClient(config)
    
    if config.provider == AIProvider.OPENAI:
        return OpenAIClient(config)
    elif config.provider == AIProvider.AZURE_OPENAI:
        return AzureOpenAIClient(config)
    elif config.provider == AIProvider.OLLAMA:
        return OllamaClient(config)
    else:
        return MockAIClient(config)
