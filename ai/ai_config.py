"""
AI服务配置模块
支持多种AI后端: OpenAI, Azure OpenAI, 本地LLM等
"""
import os
from dataclasses import dataclass
from typing import Optional, Literal
from enum import Enum


class AIProvider(Enum):
    """AI服务提供商"""
    OPENAI = "openai"
    AZURE_OPENAI = "azure_openai"
    LOCAL_LLM = "local_llm"
    OLLAMA = "ollama"
    CUSTOM = "custom"


@dataclass
class AIConfig:
    """AI服务配置"""
    provider: AIProvider = AIProvider.OPENAI
    api_key: Optional[str] = None
    api_base: Optional[str] = None
    model: str = "gpt-4"
    temperature: float = 0.3
    max_tokens: int = 4096
    timeout: int = 60
    
    # Azure特定配置
    azure_deployment: Optional[str] = None
    azure_api_version: str = "2024-02-15-preview"
    
    # 本地LLM配置
    local_model_path: Optional[str] = None
    
    # Ollama配置
    ollama_host: str = "http://localhost:11434"
    
    @classmethod
    def from_env(cls) -> 'AIConfig':
        """从环境变量加载配置"""
        provider_str = os.getenv("AI_PROVIDER", "openai").lower()
        provider = AIProvider(provider_str) if provider_str in [p.value for p in AIProvider] else AIProvider.OPENAI
        
        return cls(
            provider=provider,
            api_key=os.getenv("OPENAI_API_KEY") or os.getenv("AZURE_OPENAI_API_KEY"),
            api_base=os.getenv("OPENAI_API_BASE") or os.getenv("AZURE_OPENAI_ENDPOINT"),
            model=os.getenv("AI_MODEL", "gpt-4"),
            temperature=float(os.getenv("AI_TEMPERATURE", "0.3")),
            max_tokens=int(os.getenv("AI_MAX_TOKENS", "4096")),
            azure_deployment=os.getenv("AZURE_DEPLOYMENT_NAME"),
            azure_api_version=os.getenv("AZURE_API_VERSION", "2024-02-15-preview"),
            ollama_host=os.getenv("OLLAMA_HOST", "http://localhost:11434"),
        )
    
    def validate(self) -> bool:
        """验证配置有效性"""
        if self.provider in [AIProvider.OPENAI, AIProvider.AZURE_OPENAI]:
            if not self.api_key:
                raise ValueError(f"缺少API密钥，请设置环境变量 OPENAI_API_KEY 或 AZURE_OPENAI_API_KEY")
        if self.provider == AIProvider.AZURE_OPENAI:
            if not self.azure_deployment:
                raise ValueError("Azure OpenAI需要设置 AZURE_DEPLOYMENT_NAME")
        return True


# 全局默认配置
DEFAULT_CONFIG = AIConfig.from_env()


# Prompt模板
PROMPTS = {
    # 元素生成提示词
    "element_suggest": """你是一个专业的Web自动化测试专家。根据用户描述，生成标准化的元素定位器配置。

页面名称: {page_name}
元素描述: {description}
页面URL: {url}
已有元素: {existing_elements}

请生成符合以下YAML格式的元素配置:
```yaml
element_name:
  semantic_id: "page.element.type"  # 语义化ID，格式：页面.元素.类型
  business_name: "业务名称"
  locators:
    - "首选定位器"  # 优先使用ID、data-testid
    - "备选定位器"  # CSS选择器
  type: "input/button/text/link/checkbox/select"
  tags: ["标签1", "标签2"]
```

要求:
1. semantic_id使用小写字母和点号分隔
2. locators按优先级排序，首选ID选择器
3. type必须是常见元素类型之一
4. tags用于分类和检索

只输出YAML配置，不要其他解释。""",

    # 操作生成提示词
    "action_suggest": """你是一个专业的Playwright自动化测试专家。根据用户描述，生成标准化的操作动作配置。

操作描述: {description}
已有操作: {existing_actions}

请生成符合以下YAML格式的操作配置:
```yaml
action_id:
  desc: "操作描述"
  params: ["param1", "param2"]
  code_template: "page.xxx('{{param1}}', '{{param2}}')"
  compatible_types: ["input", "button", "*"]
```

要求:
1. action_id使用点号分隔的命名，如 input.text, click.button
2. code_template使用Playwright语法
3. 参数使用 {{param}} 占位符
4. compatible_types指定兼容的元素类型

只输出YAML配置，不要其他解释。""",

    # 用例转换提示词
    "case_convert": """你是一个专业的测试用例专家。将非标准格式的测试用例转换为标准格式。

原始用例内容:
{original_content}

标准格式列定义:
- 用例ID: 唯一标识符，格式TC_XXX_NN
- 用例名称: 简短描述测试目的
- 前置条件: 执行前的条件要求
- 步骤序号: 从1开始的整数
- 操作ID: 引用操作库，如 navigate.to, input.text, click.button
- 目标元素ID: 语义化元素ID
- 数据引用: 引用test_data.yaml的路径
- 预期结果ID: 预期结果描述
- 后置动作: 清理操作
- 优先级: high/medium/low

已有操作库:
{available_actions}

已有元素库:
{available_elements}

请输出标准CSV格式，第一行是列标题。如果遇到不确定的操作或元素，使用最接近的已有定义，并在remarks列标注需要人工确认。""",

    # 用例理解提示词
    "case_understand": """分析以下测试用例，提取关键信息:

用例内容:
{content}

请提取:
1. 测试目标（在测什么功能）
2. 测试步骤（按顺序列出）
3. 涉及的页面元素
4. 使用的测试数据
5. 预期结果

以JSON格式输出。""",

    # 批量元素提取提示词
    "batch_element_extract": """分析以下页面HTML或截图描述，提取所有可交互元素:

页面信息:
{page_info}

URL: {url}

请为每个元素生成标准配置，输出完整的YAML格式。""",
}
