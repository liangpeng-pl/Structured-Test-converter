# 🤖 AI智能功能快速指南

## 概述

AI模块提供四大核心功能：
1. **AI资产管理器** - 智能扩展elements.yaml和actions.yaml
2. **AI用例转换器** - 将非标准用例转为标准格式
3. **用例对比校验器** - 对比原始与转换用例的差异
4. **反馈收集器** - 收集人工审核结果用于AI优化

---

## 🔧 配置AI服务

```powershell
# OpenAI
$env:AI_PROVIDER = "openai"
$env:OPENAI_API_KEY = "sk-xxx"
$env:AI_MODEL = "gpt-4"

# Azure OpenAI
$env:AI_PROVIDER = "azure_openai"
$env:AZURE_OPENAI_API_KEY = "xxx"
$env:AZURE_OPENAI_ENDPOINT = "https://xxx.openai.azure.com"
$env:AZURE_DEPLOYMENT_NAME = "gpt-4"

# Ollama (本地)
$env:AI_PROVIDER = "ollama"
$env:OLLAMA_HOST = "http://localhost:11434"
$env:AI_MODEL = "llama3"
```

> ⚠️ 如未配置API密钥，将使用模拟客户端（仅用于演示）

---

## 1️⃣ AI资产管理器

### 生成元素配置
```powershell
python -m ai.ai_asset_manager suggest-element --desc "登录按钮" --page "login_page"
```

### 生成操作配置
```powershell
python -m ai.ai_asset_manager suggest-action --desc "双击元素"
```

### 验证资产
```powershell
python -m ai.ai_asset_manager validate
```

### 查看摘要
```powershell
python -m ai.ai_asset_manager summary
```

---

## 2️⃣ AI用例转换器

### 分析源文件格式
```powershell
python -m ai.ai_case_converter analyze --input legacy_cases.xlsx
```

### 转换用例
```powershell
# AI辅助转换
python -m ai.ai_case_converter convert --input legacy.xlsx --output standard.xlsx

# 直接映射转换（不用AI）
python -m ai.ai_case_converter convert --input legacy.xlsx --no-ai
```

---

## 3️⃣ 用例对比校验器

### 对比文件生成报告
```powershell
# HTML报告（推荐）
python -m ai.case_diff_checker diff --original old.xlsx --converted new.xlsx --format html

# Excel报告
python -m ai.case_diff_checker diff --original old.xlsx --converted new.xlsx --format excel

# JSON报告
python -m ai.case_diff_checker diff --original old.xlsx --converted new.xlsx --format json
```

---

## 4️⃣ 反馈收集器

### 查看统计
```powershell
python -m ai.feedback_collector stats
```

### 导入审核结果
```powershell
python -m ai.feedback_collector import --report diff_report.json --reviewer "张三"
```

### 导出训练数据
```powershell
python -m ai.feedback_collector export --output training_data.jsonl
```

---

## 🔄 完整工作流

```powershell
# 1. 分析非标准用例
python -m ai.ai_case_converter analyze --input old_cases.xlsx

# 2. AI转换
python -m ai.ai_case_converter convert --input old_cases.xlsx --output new_cases.xlsx

# 3. 对比生成报告
python -m ai.case_diff_checker diff --original old_cases.xlsx --converted new_cases.xlsx --format html

# 4. 人工审核（打开HTML报告）

# 5. 导入反馈
python -m ai.feedback_collector import --report output/diff_report_xxx.json

# 6. 导出训练数据
python -m ai.feedback_collector export
```

---

## 📚 Python API

```python
from ai import AIAssetManager, AICaseConverter, CaseDiffChecker, FeedbackCollector

# 资产管理
manager = AIAssetManager()
result = manager.suggest_element("搜索框", page_name="search_page")
manager.add_element("search_page", "search_input", result['config'])

# 用例转换
converter = AICaseConverter()
converter.convert("old.xlsx", "new.xlsx", use_ai=True)

# 对比校验
checker = CaseDiffChecker()
checker.compare("old.xlsx", "new.xlsx")
checker.export_report("report.html", format="html")

# 反馈收集
collector = FeedbackCollector()
collector.collect_element_feedback(
    original_desc="登录按钮",
    ai_element={...},
    human_element={...},
    approved=False
)
collector.export_training_data("train.jsonl")
```

---

## 📖 详细文档

查看 [README.md](README.md) 中的 "AI智能功能" 章节获取完整文档。
