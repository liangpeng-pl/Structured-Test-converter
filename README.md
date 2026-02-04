# 🤖 结构化测试用例转换器 (Structured Test Converter)

[![Python Version](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Playwright](https://img.shields.io/badge/playwright-1.40+-green.svg)](https://playwright.dev/)
[![License](https://img.shields.io/badge/license-MIT-orange.svg)](LICENSE)

一个强大的智能测试自动化平台，支持多种测试用例格式（CSV/Excel）转换为 Playwright 自动化测试脚本，集成AI智能分析和Web可视化界面。

## 📋 目录

- [系统架构](#系统架构)
- [特性](#特性)
- [项目结构](#项目结构)
- [安装部署](#安装部署)
- [使用指南](#使用指南)
- [配置说明](#配置说明)
- [Web界面使用](#Web界面使用)
- [API接口](#API接口)
- [高级功能](#高级功能)
- [最佳实践](#最佳实践)
- [故障排除](#故障排除)

## 🏗️ 系统架构

### 整体架构图

```
┌─────────────────────────────────────────────────────────────┐
│                    用户交互层                                  │
├─────────────────┬─────────────────┬─────────────────────────┤
│   Web界面       │   命令行工具     │      API接口             │
│  (localhost:8000)│   (main.py)     │   (REST API)           │
└─────────────────┴─────────────────┴─────────────────────────┘
           │              │                    │
           ├──────────────┼────────────────────┘
           │              │
┌─────────────────────────────────────────────────────────────┐
│                    业务逻辑层                                  │
├─────────────────┬─────────────────┬─────────────────────────┤
│   用例管理       │   智能转换       │      资产管理            │
│ (case_api.py)   │(ai_converter.py) │   (asset_api.py)       │
└─────────────────┴─────────────────┴─────────────────────────┘
           │              │                    │
┌─────────────────────────────────────────────────────────────┐
│                    核心转换引擎                                │
├─────────────────┬─────────────────┬─────────────────────────┤
│  资产加载器      │   脚本生成器     │     数据解析器           │
│(asset_loader.py)│(script_gen.py)  │ (data_resolver.py)     │
└─────────────────┴─────────────────┴─────────────────────────┘
           │              │                    │
┌─────────────────────────────────────────────────────────────┐
│                    配置与数据层                               │
├─────────────────┬─────────────────┬─────────────────────────┤
│   元素定义       │   操作模板       │      测试数据            │
│ (elements.yaml) │ (actions.yaml)  │  (test_data.yaml)      │
└─────────────────┴─────────────────┴─────────────────────────┘
```

### 核心组件说明

#### 1. 用户交互层
- **Web界面**: 基于FastAPI + HTML的可视化操作界面
  - 用例编辑器：可视化创建和编辑测试用例
  - 对比转换：上传非标准格式进行智能转换
  - 资产管理：管理页面元素和操作定义
- **命令行工具**: main.py提供的CLI工具
- **API接口**: RESTful API支持第三方集成

#### 2. 业务逻辑层
- **用例管理**: 测试用例的CRUD操作和验证
- **智能转换**: AI驱动的非标准用例格式转换
- **资产管理**: 页面元素、操作动作的管理

#### 3. 核心转换引擎
- **资产加载器**: 加载和解析YAML配置文件
- **脚本生成器**: 基于Jinja2模板生成Playwright代码
- **数据解析器**: 处理测试数据引用和加密字段

#### 4. 配置与数据层
- **元素定义**: 页面元素的语义映射
- **操作模板**: 业务操作到Playwright代码的映射
- **测试数据**: 环境配置和测试数据池

## ✨ 特性

### 🎯 核心功能
- 🔄 **多格式转换**: 支持 CSV/Excel 测试用例自动转换为 Playwright 测试脚本
- 🧩 **语义化映射**: 使用业务语言描述测试，自动映射到技术实现
- 📦 **资产管理**: 统一管理元素定位器、操作动作和测试数据
- 🔒 **数据安全**: 支持数据加密和环境变量引用
- ✅ **结构验证**: 内置验证器确保配置完整性
- 🎯 **灵活扩展**: 易于添加新的页面元素和操作动作

### 🌐 Web界面功能
- 📝 **可视化用例编辑器**: 拖拽式创建和编辑测试用例
- 📊 **智能格式转换**: 上传非标准格式Excel/CSV自动转换
- 🔍 **对比转换工具**: 原始用例与转换结果的对比显示
- 📚 **资产管理界面**: 可视化管理页面元素和操作定义

### 🤖 AI增强功能
- 🧠 **智能列映射**: AI辅助识别和映射用例列结构
- 🔧 **自动格式修复**: 智能修复常见的用例格式问题
- 🎨 **样式兼容**: 处理复杂Excel样式和格式兼容性问题
- 📈 **质量分析**: 自动分析和建议测试用例改进点

### 🚀 开发者功能
- 🔌 **REST API**: 完整的API支持第三方集成
- 📖 **详细文档**: 完整的使用指南和API文档
- 🛠️ **CLI工具**: 命令行批处理支持
- 🧪 **演示用例**: 包含可运行的 TodoMVC 演示

## 📁 项目结构

```
Structured-Test-converter/
│
├── run_web.py                   # Web服务启动脚本 🌐
├── main.py                      # 命令行工具入口 🛠️
├── requirements.txt             # Python依赖包
├── pytest.ini                  # pytest配置文件
│
├── README.md                    # 项目主文档 📖
├── QUICK_REFERENCE.md           # 快速参考手册
├── WEB_GUIDE.md                 # Web界面使用指南
├── EXCEL_GUIDE.md               # Excel格式使用指南
├── AI_GUIDE.md                  # AI功能使用指南
│
├── web/                         # 🌐 Web应用模块
│   ├── app.py                  # FastAPI主应用
│   ├── templates/               # HTML模板文件
│   │   ├── index.html          # 首页
│   │   ├── case_editor.html    # 用例编辑器
│   │   ├── compare.html        # 对比转换页面
│   │   └── assets.html         # 资产管理页面
│   └── api/                     # API路由模块
│       ├── case_api.py         # 用例管理API
│       ├── asset_api.py        # 资产管理API
│       └── convert_api.py      # 转换功能API
│
├── config/                      # 🔧 配置目录（核心资产库）
│   ├── elements.yaml           # 元素定位器映射
│   ├── actions.yaml            # 操作动作模板
│   └── test_data.yaml          # 测试数据池（环境配置）
│
├── converter/                   # ⚙️ 转换引擎核心模块
│   ├── __init__.py
│   ├── asset_loader.py         # 资产加载器
│   ├── script_generator.py     # 脚本生成器
│   ├── data_resolver.py        # 数据解析器（支持加密）
│   └── validator.py            # 配置验证器
│
├── ai/                          # 🤖 AI智能模块
│   ├── __init__.py             # 模块初始化
│   ├── ai_config.py            # AI服务配置（支持多后端）
│   ├── ai_client.py            # AI客户端封装
│   ├── ai_asset_manager.py     # AI资产扩展与维护
│   ├── ai_case_converter.py    # 非标准用例智能转换
│   ├── case_diff_checker.py    # 用例对比校验
│   └── feedback_collector.py   # 人工反馈收集（用于训练）
│
├── templates/                   # 📄 Jinja2模板
│   └── playwright_template.j2  # Playwright脚本模板
│
├── test_cases/                  # 📋 测试用例目录
│   ├── todomvc_test_cases.csv  # CSV格式示例（可运行）
│   └── todomvc_test_cases.xlsx # Excel格式示例（可运行）
│
├── temp/                        # 📁 临时文件目录
├── feedback/                    # 📝 人工反馈存储目录
│   └── feedback_history.json   # 反馈历史记录
│
└── output/                      # 📤 生成的脚本输出目录
    ├── conftest.py             # pytest配置（浏览器路径）
    └── test_*.py               # 生成的测试脚本
```

## 🚀 安装部署

### 前置要求

- **Python 3.8+**: [下载链接](https://www.python.org/downloads/)
- **pip 包管理器**: 通常随Python一起安装
- **Git** (可选): 用于克隆项目

### 快速安装

#### 方法一：下载压缩包
1. 下载项目压缩包并解压
2. 在项目目录中打开命令行

#### 方法二：Git克隆
```bash
git clone <repository_url>
cd Structured-Test-converter
```

### 安装依赖

```bash
# 安装Python依赖包
pip install -r requirements.txt

# 安装Playwright浏览器（重要！）
playwright install chromium

# 或安装所有浏览器（可选）
playwright install
```

> **注意**: Playwright浏览器安装约需要170MB空间，确保网络连接正常。

### 验证安装

```bash
# 测试命令行工具
python main.py test_cases/todomvc_test_cases.csv

# 启动Web服务
python run_web.py
```

成功后访问 http://localhost:8000 查看Web界面。

## 📖 使用指南

### 1. Web界面使用（推荐）

#### 启动Web服务
```bash
python run_web.py
```

访问 http://localhost:8000 后可以使用以下功能：

#### 🎯 用例编辑器 (`/editor`)
- **可视化创建用例**: 通过表单界面创建标准格式测试用例
- **操作选择**: 从预定义操作中选择，显示中文描述
- **数据引用**: 支持环境变量和测试数据引用
- **实时预览**: 立即查看生成的测试脚本
- **导出功能**: 
  - 📊 导出标准Excel格式
  - 🎭 导出Playwright自动化脚本

#### 🔄 对比转换 (`/compare`)
- **上传非标准格式**: 支持各种Excel/CSV格式
- **智能分析**: AI分析文件结构和列映射
- **格式转换**: 自动转换为标准格式
- **对比显示**: 原始数据与转换结果并排显示
- **下载转换结果**: 标准格式Excel和Playwright脚本

#### 📦 资产管理 (`/assets`)
- **元素管理**: 查看和编辑页面元素定义
- **操作管理**: 管理测试操作和代码模板
- **数据管理**: 管理测试数据和环境配置

### 2. 命令行工具使用

#### 基础转换
```bash
# 转换CSV文件
python main.py test_cases/example.csv

# 转换Excel文件
python main.py test_cases/example.xlsx

# 指定输出路径
python main.py input.csv output/my_test.py

# 显示帮助信息
python main.py --help
```

#### 高级选项
```bash
# 指定配置目录
python main.py --config ./my_config input.csv

# 启用详细输出
python main.py --verbose input.csv

# 验证配置完整性
python main.py --validate-only
```

### 3. API接口使用

系统提供完整的REST API，支持第三方集成：

#### 用例管理API
```bash
# 创建用例
POST /api/cases/generate
Content-Type: application/json
{
  "cases": [...],
  "output_format": "both"
}

# 验证用例
POST /api/cases/validate
Content-Type: application/json
{
  "cases": [...]
}
```

#### 转换API
```bash
# 上传并分析文件
POST /api/convert/upload-and-analyze
Content-Type: multipart/form-data
file: <Excel/CSV文件>

# 智能转换
POST /api/convert/transform
Content-Type: multipart/form-data
file: <文件>
use_ai: true
column_mapping: <JSON映射>
```

#### 资产管理API
```bash
# 获取所有元素
GET /api/assets/elements

# 获取所有操作
GET /api/assets/actions

# 获取测试数据
GET /api/assets/test-data
```

### 4. 运行生成的测试脚本

#### 使用Playwright运行
```bash
# 带界面运行（推荐用于调试）
playwright test output/test_generated.py --headed

# 无头模式运行（用于CI/CD）
playwright test output/test_generated.py

# 生成HTML报告
playwright test output/test_generated.py --reporter=html
```

#### 使用pytest运行
```bash
# 详细输出运行
pytest output/test_generated.py -v -s

# 运行特定测试
pytest output/test_generated.py::test_specific_case -v

# 生成覆盖率报告
pytest output/test_generated.py --cov=.
```

## ⚙️ 配置说明

### 1. 元素定位器映射 (`config/elements.yaml`)

定义页面元素的语义ID和定位器：

```yaml
pages:
  todomvc_page:
    url: "https://demo.playwright.dev/todomvc"
    elements:
      new_todo_input:
        semantic_id: "todo.input.new"
        business_name: "新任务输入框"
        locators:
          - ".new-todo"                              # 首选定位器
          - "[placeholder='What needs to be done?']"  # 备用定位器
        type: "input"
        tags: ["任务", "必填"]
```

**字段说明：**
- `semantic_id`: 业务语义ID，用于CSV中引用
- `business_name`: 业务名称（便于理解）
- `locators`: 定位器列表（按优先级排序）
- `type`: 元素类型
- `tags`: 标签（用于分类）

### 2. 操作动作模板 (`config/actions.yaml`)

定义测试操作及其Playwright代码模板：

```yaml
actions:
  input.press:
    desc: "输入文本并按键"
    params: ["locator", "value", "key"]
    code_template: "page.locator('{{locator}}').fill('{{value}}'); page.locator('{{locator}}').press('{{key}}')"
    compatible_types: ["input", "textarea"]
```

**字段说明：**
- `desc`: 操作描述
- `params`: 参数列表
- `code_template`: Playwright代码模板（使用 {{}} 占位符）
- `compatible_types`: 兼容的元素类型

## Web界面使用

### 🌐 启动Web服务

```bash
python run_web.py
```

服务启动后访问：http://localhost:8000

### 🎯 主要功能页面

#### 1. 📝 用例编辑器 (`/editor`)
**可视化创建和编辑测试用例**

**功能特性：**
- ✅ 表单化用例信息编辑
- ✅ 操作步骤可视化添加
- ✅ 智能操作选择（中文描述）
- ✅ 数据引用自动提示
- ✅ 实时用例验证
- ✅ 一键导出Excel/Playwright

**使用流程：**
1. 填写用例基本信息（ID、名称、前置条件等）
2. 添加测试步骤：
   - 选择操作类型（如"导航到页面"）
   - 选择目标元素（支持智能搜索）
   - 填写数据引用（如`environments.staging.base_url`）
3. 验证用例完整性
4. 导出为Excel格式或Playwright脚本

#### 2. 🔄 对比转换 (`/compare`)
**上传非标准格式进行智能转换**

**功能特性：**
- 📤 支持多种Excel/CSV格式上传
- 🤖 AI智能分析文件结构
- 🔍 自动识别列映射关系
- 📊 原始数据与转换结果对比
- 🎯 智能格式修复建议
- ⬇️ 转换结果下载

**使用流程：**
1. 上传原始测试用例文件
2. 系统自动分析文件结构
3. 查看智能映射建议
4. 调整列映射（如需要）
5. 确认转换并下载标准格式

#### 3. 📦 资产管理 (`/assets`)
**管理测试资产和配置**

**元素管理：**
- 查看所有页面元素定义
- 管理元素定位器和属性
- 按页面和类型分类显示

**操作管理：**
- 管理所有可用测试操作
- 查看操作参数和代码模板
- 检查操作与元素类型兼容性

**数据管理：**
- 管理测试数据和环境配置
- 查看数据引用路径
- 配置环境变量

## 🔧 配置说明

### 1. 元素定位器映射 (`config/elements.yaml`)

定义页面元素的语义ID和定位器：

```yaml
pages:
  login_page:
    url: "http://example.com/login"
    elements:
      username_input:
        semantic_id: "login.username"
        business_name: "用户名输入框"
        locators:
          - "#username"              # 首选定位器
          - "[name='username']"      # 备用定位器
        type: "input"
        tags: ["登录", "必填"]
        
      submit_button:
        semantic_id: "login.submit"
        business_name: "登录按钮"
        locators:
          - "button[type='submit']"
          - ".login-btn"
        type: "button"
        tags: ["登录", "按钮"]
```

**字段说明：**
- `semantic_id`: 业务语义ID，用于测试用例中引用
- `business_name`: 业务名称，便于理解
- `locators`: 定位器列表，按优先级排序
- `type`: 元素类型，用于操作兼容性检查
- `tags`: 标签，用于分类和搜索

### 2. 操作动作模板 (`config/actions.yaml`)

定义测试操作及其Playwright代码模板：

```yaml
actions:
  navigate.to:
    desc: "导航到页面"
    params: ["url"]
    code_template: "page.goto('{{url}}')"
    compatible_types: ["page"]
    
  input.text:
    desc: "输入文本"
    params: ["locator", "value"]
    code_template: "page.fill('{{locator}}', '{{value}}')"
    compatible_types: ["input", "textarea"]
    
  click.button:
    desc: "点击按钮"
    params: ["locator"]
    code_template: "page.click('{{locator}}')"
    compatible_types: ["button", "a", "div"]
    
  assert.text:
    desc: "断言文本内容"
    params: ["locator", "expected"]
    code_template: "expect(page.locator('{{locator}}')).to_have_text('{{expected}}')"
    compatible_types: ["*"]
```

**字段说明：**
- `desc`: 操作中文描述，在Web界面中显示
- `params`: 参数列表，定义代码模板需要的参数
- `code_template`: Playwright代码模板，使用`{{参数名}}`占位符
- `compatible_types`: 兼容的元素类型，`*`表示全部兼容

### 3. 测试数据池 (`config/test_data.yaml`)

集中管理测试数据和环境配置：

```yaml
# 环境配置
environments:
  staging:
    base_url: "http://test.example.com"
    api_base: "http://api-test.example.com"
    timeout: 30000
  production:
    base_url: "https://example.com"
    api_base: "https://api.example.com"
    timeout: 10000

# 用户数据
users:
  admin:
    username: "admin"
    password: "admin123"
    role: "管理员"
  normal_user:
    username: "user01"
    password: "user123"
    role: "普通用户"

# 测试数据
test_data:
  valid_email: "test@example.com"
  invalid_email: "invalid-email"
  long_text: "这是一个很长的文本用于测试..."
  
# 预期结果
expected_results:
  login_success: "登录成功"
  login_error: "用户名或密码错误"
  required_field: "此字段为必填项"
```

## 🔥 API接口文档

### 📤 文件上传和转换

#### `POST /api/convert/upload-and-analyze`

**功能：**上传Excel/CSV文件并进行智能分析转换

**请求：**
```bash
curl -X POST "http://localhost:8000/api/convert/upload-and-analyze" \
     -F "file=@your_test_cases.xlsx" \
     -F "convert_format=excel"
```

**参数：**
- `file` (文件): 要上传的Excel或CSV文件
- `convert_format` (字符串): 输出格式，可选值：
  - `excel`: 生成标准Excel格式
  - `playwright`: 生成Playwright测试脚本

**响应：**
```json
{
  "status": "success",
  "message": "文件处理完成",
  "analysis": {
    "total_rows": 50,
    "valid_cases": 45,
    "format_issues": 5,
    "columns_mapping": {
      "案例编号": "case_id",
      "测试步骤": "steps",
      "预期结果": "expected"
    }
  },
  "download_url": "/api/convert/download/converted_file.xlsx",
  "script_content": "// Playwright script content..."
}
```

#### `GET /api/convert/download/{filename}`

**功能：**下载转换后的文件

**响应：**直接返回文件内容，适合浏览器下载

### 📋 用例管理

#### `POST /api/cases/create`

**功能：**创建新的测试用例

**请求体：**
```json
{
  "case_id": "TC001",
  "title": "用户登录功能测试",
  "preconditions": "用户未登录状态",
  "steps": [
    {
      "step": 1,
      "action": "navigate.to",
      "element": "login_page",
      "data": "environments.staging.base_url",
      "expected": "页面加载完成"
    },
    {
      "step": 2,
      "action": "input.text",
      "element": "login.username",
      "data": "users.admin.username",
      "expected": "输入框显示用户名"
    }
  ],
  "tags": ["登录", "核心功能"]
}
```

#### `GET /api/cases/export`

**功能：**导出测试用例

**参数：**
- `format`: 导出格式 (`excel`, `playwright`)
- `case_ids`: 用例ID列表（可选，不传则导出全部）

### 📦 资产查询

#### `GET /api/assets/elements`

**功能：**获取所有页面元素定义

**响应：**
```json
{
  "pages": {
    "login_page": {
      "url": "http://example.com/login",
      "elements": {
        "username_input": {
          "semantic_id": "login.username",
          "business_name": "用户名输入框",
          "locators": ["#username", "[name='username']"],
          "type": "input"
        }
      }
    }
  }
}
```

#### `GET /api/assets/actions`

**功能：**获取所有可用操作

#### `GET /api/assets/test-data`

**功能：**获取测试数据配置

## 🎯 使用示例

### 示例1：创建登录测试用例

1. **使用Web界面：**
   - 访问 http://localhost:8000/editor
   - 填写基本信息：
     - 用例ID：`TC_LOGIN_001`
     - 标题：`管理员登录功能测试`
     - 前置条件：`用户处于未登录状态`
   - 添加测试步骤：
     - 步骤1：导航到登录页面
     - 步骤2：输入管理员用户名
     - 步骤3：输入管理员密码
     - 步骤4：点击登录按钮
     - 步骤5：验证登录成功
   - 导出为Excel或Playwright脚本

2. **使用API接口：**
   ```bash
   curl -X POST "http://localhost:8000/api/cases/create" \
        -H "Content-Type: application/json" \
        -d '{
          "case_id": "TC_LOGIN_001",
          "title": "管理员登录功能测试",
          "preconditions": "用户处于未登录状态",
          "steps": [
            {
              "step": 1,
              "action": "navigate.to",
              "element": "login_page",
              "data": "environments.staging.base_url",
              "expected": "登录页面加载完成"
            },
            {
              "step": 2,
              "action": "input.text",
              "element": "login.username",
              "data": "users.admin.username",
              "expected": "用户名输入框显示admin"
            }
          ],
          "tags": ["登录", "管理员", "核心功能"]
        }'
   ```

### 示例2：批量转换Excel用例

1. **准备Excel文件**（不规范格式）：

   | 用例编号 | 用例名称 | 操作步骤 | 预期 |
   |----------|----------|----------|------|
   | TC001    | 登录测试 | 1.打开登录页面<br>2.输入用户名<br>3.输入密码 | 登录成功 |

2. **上传和转换**：
   ```bash
   curl -X POST "http://localhost:8000/api/convert/upload-and-analyze" \
        -F "file=@test_cases.xlsx" \
        -F "convert_format=excel"
   ```

3. **下载转换结果**：
   - 系统自动分析并转换为标准格式
   - 提供下载链接和Playwright脚本

### 示例3：生成的Playwright脚本示例

```javascript
// Generated by Structured-Test-Converter
const { test, expect } = require('@playwright/test');

test('TC_LOGIN_001: 管理员登录功能测试', async ({ page }) => {
  // 前置条件：用户处于未登录状态
  
  // 步骤1：导航到登录页面
  await page.goto('http://test.example.com');
  // 预期：登录页面加载完成
  
  // 步骤2：输入管理员用户名
  await page.fill('#username', 'admin');
  // 预期：用户名输入框显示admin
  
  // 步骤3：输入管理员密码
  await page.fill('#password', 'admin123');
  // 预期：密码输入框显示密码
  
  // 步骤4：点击登录按钮
  await page.click('button[type="submit"]');
  // 预期：系统处理登录请求
  
  // 步骤5：验证登录成功
  await expect(page.locator('.success-message')).toHaveText('登录成功');
  // 预期：显示登录成功消息
});
```

## 🧠 AI智能转换

### AI功能特性

本系统集成了强大的AI能力，用于智能分析和转换测试用例：

#### 🔍 智能列映射
- **自动识别**：分析Excel列头，自动映射到标准字段
- **语义理解**：理解中文业务术语（如"用例编号" → `case_id`）
- **灵活适配**：支持各种Excel格式和命名风格

#### 📝 操作步骤解析
- **自然语言理解**：将自然语言描述转换为标准操作
- **步骤拆分**：自动拆分复杂的操作描述
- **参数提取**：智能提取操作参数和数据

#### 🎯 元素智能匹配
- **业务语义匹配**：根据业务含义匹配页面元素
- **上下文推理**：结合操作上下文选择最佳元素
- **兼容性检查**：确保操作与元素类型兼容

### AI配置 (`ai/ai_config.py`)

```python
AI_CONFIG = {
    "model": "claude-3-sonnet",
    "temperature": 0.3,
    "max_tokens": 4000,
    "analysis_prompts": {
        "column_mapping": "分析Excel列头，映射到标准字段...",
        "step_parsing": "解析测试步骤，提取操作和参数...",
        "element_matching": "根据业务描述匹配页面元素..."
    }
}
```

### 智能转换流程

1. **文件分析阶段**
   - 检测文件格式和编码
   - 分析表格结构和列定义
   - 识别数据类型和约束

2. **内容理解阶段**
   - AI解析业务术语和操作描述
   - 构建语义映射关系
   - 验证数据完整性

3. **标准化转换阶段**
   - 应用映射规则转换数据
   - 生成标准格式输出
   - 提供转换报告和建议

4. **质量验证阶段**
   - 检查转换结果完整性
   - 验证Playwright脚本语法
   - 生成测试覆盖率报告

## 🚀 高级特性

### 1. 批量操作
- **批量导入**：支持多文件同时上传和转换
- **批量导出**：一键导出所有用例为不同格式
- **批量验证**：检查所有用例的完整性和一致性

### 2. 模板系统
- **自定义模板**：支持自定义Playwright脚本模板
- **模板继承**：基于基础模板扩展特定项目需求
- **动态变量**：模板支持动态变量和条件渲染

### 3. 版本控制
- **用例版本**：跟踪测试用例的修改历史
- **配置版本**：管理元素和操作配置的变更
- **回滚支持**：支持回滚到历史版本

### 4. 团队协作
- **多用户支持**：支持多人同时编辑和管理用例
- **权限控制**：细粒度权限管理
- **审核流程**：用例变更审核和批准流程

## 🔧 故障排除

### 常见问题

#### 1. Excel文件上传失败
**问题**：上传Excel时返回500错误

**解决方案**：
```bash
# 检查文件格式
file your_file.xlsx

# 确保是有效的Excel文件
# 系统支持多种Excel格式兼容性处理
```

#### 2. AI转换精度不够
**问题**：AI无法正确识别某些操作步骤

**解决方案**：
1. 在`config/actions.yaml`中添加自定义操作
2. 使用更明确的业务术语
3. 调整AI配置中的temperature参数

#### 3. Playwright脚本生成错误
**问题**：生成的脚本语法错误

**解决方案**：
1. 检查`config/elements.yaml`中的定位器是否正确
2. 验证操作参数是否完整
3. 更新`templates/playwright_template.j2`模板

#### 4. Web服务启动失败
**问题**：`python run_web.py`启动失败

**解决方案**：
```bash
# 检查端口占用
netstat -ano | findstr :8000

# 检查依赖包
pip install -r requirements.txt

# 查看详细错误日志
python run_web.py --debug
```

### 日志和调试

**启用调试模式**：
```python
# 在run_web.py中设置
app.run(debug=True, log_level="DEBUG")
```

**查看转换日志**：
```bash
# 日志文件位置
tail -f logs/converter.log
```

## 📞 技术支持

### 💬 获取帮助
- **Issue报告**：GitHub Issues
- **功能建议**：GitHub Discussions  
- **技术问题**：查看Wiki文档

### 🔄 更新和维护
- **定期更新**：`git pull origin main`
- **依赖更新**：`pip install -r requirements.txt --upgrade`
- **配置备份**：定期备份`config/`目录

### 📈 性能优化
- **大文件处理**：调整内存限制和超时时间
- **并发处理**：配置合适的工作进程数
- **缓存策略**：启用Redis缓存加速转换

---

**🎉 现在开始使用Structured-Test-Converter，让测试用例管理更加高效智能！**

```yaml
environments:
  staging:
    base_url: "https://demo.playwright.dev"

todos:
  task1: "买菜"
  task2: "写代码"

users:
  admin:
    username: "admin_user"
    password: "SecurePass123!"
```

### 4. 测试用例文件格式（CSV/Excel）

**📊 详见：[EXCEL_GUIDE.md](EXCEL_GUIDE.md) - 完整Excel使用指南**

**支持的文件格式：**
- ✅ **CSV格式** (.csv) - 轻量级，易于版本控制
- ✅ **Excel格式** (.xlsx, .xls) - 友好的编辑界面，支持公式和格式化

**Excel优势：**
- 单元格格式化（颜色、字体）
- 数据验证（下拉列表）
- 公式自动计算
- 多工作表管理

**必需列说明：**

| 列名 | 必填 | 说明 | 示例 |
|------|------|------|------|
| 用例ID | ✅ | 唯一标识符 | TC_TODO_01 |
| 用例名称 | ✅ | 用例描述 | 添加单个待办任务 |
| 前置条件 | ❌ | 前置要求 | 无 |
| 步骤序号 | ✅ | 步骤顺序 | 1, 2, 3... |
| 操作ID | ✅ | 引用 actions.yaml | navigate.to |
| 目标元素ID | ✅ | 引用 elements.yaml | todo.input.new |
| 数据引用 | ❌ | 引用 test_data.yaml | todos.task1 |
| 预期结果ID | ❌ | 预期结果 | items left |
| 后置动作 | ❌ | 清理操作 | clear_all |
| 优先级 | ❌ | high/medium/low | high |

**CSV示例：**

```csv
用例ID,用例名称,前置条件,步骤序号,操作ID,目标元素ID,数据引用,预期结果ID,后置动作,优先级
TC_TODO_01,添加单个待办任务,无,1,navigate.to,todomvc_page.url,environments.staging.base_url,,clear_all,high
TC_TODO_01,添加单个待办任务,无,2,wait.for,todo.input.new,,3000,,
TC_TODO_01,添加单个待办任务,无,3,input.press,todo.input.new,todos.task1,Enter,,
```

## 📚 使用示例

### 示例 1: 创建新的测试用例

1. **在 `elements.yaml` 中添加页面元素**

```yaml
pages:
  my_page:
    url: "https://example.com/mypage"
    elements:
      submit_button:
        semantic_id: "mypage.submit.btn"
        business_name: "提交按钮"
        locators:
          - "#submit-btn"
        type: "button"
```

2. **在 `test_data.yaml` 中添加测试数据**

```yaml
mypage_data:
  form_value: "测试数据"
```

3. **创建 CSV 测试用例**

```csv
用例ID,用例名称,前置条件,步骤序号,操作ID,目标元素ID,数据引用,预期结果ID,后置动作,优先级
TC_MY_01,提交表单,无,1,navigate.to,my_page.url,,,logout,high
TC_MY_01,提交表单,无,2,click.button,mypage.submit.btn,,,,
```

4. **生成并运行测试**

```powershell
python main.py
pytest output/test_my_generated.py -v
```

### 示例 2: 使用数据引用

CSV中使用数据引用：

```csv
用例ID,用例名称,前置条件,步骤序号,操作ID,目标元素ID,数据引用,预期结果ID,后置动作,优先级
TC_LOGIN_01,用户登录,无,1,input.text,login.username.input,users.admin.username,,,high
TC_LOGIN_01,用户登录,无,2,input.text,login.password.input,users.admin.password,,,high
```

数据会自动从 `test_data.yaml` 中解析：
- `users.admin.username` → "admin_user"
- `users.admin.password` → "SecurePass123!"

### 示例 3: 使用Excel格式

**创建Excel测试用例：**

1. **打开Excel，创建工作表（推荐命名为'test_cases'）**

2. **第一行填写列标题**（与CSV格式完全相同）：
   ```
   用例ID | 用例名称 | 前置条件 | 步骤序号 | 操作ID | 目标元素ID | 数据引用 | 预期结果ID | 后置动作 | 优先级
   ```

3. **填写测试步骤**（每行一个步骤）

4. **保存为 .xlsx 或 .xls 格式**

**Excel优势：**
- ✅ 单元格格式化（高亮、颜色分组）
- ✅ 数据验证（下拉列表限制输入）
- ✅ 公式支持（自动编号、数据引用）
- ✅ 多工作表管理（按模块分sheet）
- ✅ 更友好的编辑体验

**生成和运行：**
```powershell
# 从Excel生成测试脚本
python main.py test_cases/my_test.xlsx output/test_excel.py

# 运行生成的测试
pytest output/test_excel.py -v
```

**💡 提示：** 可以使用[test_cases/todomvc_test_cases.xlsx](test_cases/todomvc_test_cases.xlsx)作为模板

## 🔧 高级功能

### 1. 数据加密

使用 `data_resolver.py` 加密敏感数据：

```python
from converter.data_resolver import encrypt_value

# 加密密码
encrypted = encrypt_value("MySecretPassword", "base64")
print(encrypted)  # @encrypt:base64:TXlTZWNyZXRQYXNzd29yZA==
```

在 `test_data.yaml` 中使用：

```yaml
users:
  admin:
    password: "@encrypt:base64:TXlTZWNyZXRQYXNzd29yZA=="
```

### 2. 环境变量引用

在 CSV 或配置中使用环境变量：

```yaml
environments:
  staging:
    base_url: "${STAGING_URL}"  # 从环境变量读取
```

```powershell
$env:STAGING_URL = "https://staging.example.com"
python main.py
```

### 3. 环境配置切换

**🎯 详见：[ENVIRONMENT_CONFIG.md](ENVIRONMENT_CONFIG.md) - 完整环境配置指南**

快速切换测试环境（开发/测试/预发布/生产）：

**方法1：修改CSV中的环境引用**
```csv
# 测试环境
TC_01,测试,无,1,navigate.to,page,environments.test.base_url,成功,

# 生产环境  
TC_02,生产,无,1,navigate.to,page,environments.prod.base_url,成功,
```

**方法2：使用环境变量**
```powershell
# 设置环境
$env:BASE_URL = "https://test.example.com"
python main.py test_cases/my_test.csv output/test.py
pytest output/test.py -v
```

**需要配置的文件：**
1. [config/test_data.yaml](config/test_data.yaml) - 定义各环境的URL和账号
2. [test_cases/*.csv](test_cases/) - 使用`environments.<环境名>.*`引用
3. [output/conftest.py](output/conftest.py)（可选） - pytest环境切换

### 4. 配置验证

在生成脚本前验证配置：

```powershell
python -m converter.validator
```

### 5. 自定义操作动作

在 `actions.yaml` 中添加自定义操作：

```yaml
actions:
  custom.hover:
    desc: "悬停在元素上"
    params: ["locator"]
    code_template: "page.hover('{{locator}}')"
    compatible_types: ["*"]
```

## 📖 最佳实践

### 1. 元素定位器优先级

按优先级排序定位器（从高到低）：

1. **ID选择器**: `#element-id` （最稳定）
2. **属性选择器**: `[data-testid="element"]`
3. **CSS选择器**: `.class-name`
4. **文本定位**: `text=显示文本`
5. **XPath**: `//div[@class='xxx']` （最后选择）

### 2. 测试数据管理

- 敏感数据（密码）使用加密存储
- 环境相关数据使用环境变量
- 共享数据定义在 `test_data.yaml`
- 测试特定数据可以写在CSV中

### 3. 用例设计原则

- **原子性**: 每个用例测试一个功能点
- **独立性**: 用例间不相互依赖
- **可重复**: 可以多次运行
- **清晰命名**: 用例ID和名称要有意义

### 4. 项目维护

```powershell
# 定期验证配置
python -m converter.validator

# 更新依赖包
pip install -r requirements.txt --upgrade

# 更新 Playwright
playwright install
```

## 🔍 故障排除

### 常见问题

**问题 1: 找不到元素**
```
❌ 元素未定义: todo.input.new
```
**解决方案**: 检查 `elements.yaml` 中是否定义了该元素的 `semantic_id`

**问题 2: 操作未定义**
```
❌ 操作未定义: input.press
```
**解决方案**: 检查 `actions.yaml` 中是否定义了该操作

**问题 3: 数据引用失败**
```
⚠️ 步骤解析警告: 'users.admin.username' not found
```
**解决方案**: 检查 `test_data.yaml` 中的数据路径是否正确

**问题 4: CSV格式错误**
```
CSV缺少必需列: 用例ID
```
**解决方案**: 确保CSV包含所有必需列，使用UTF-8编码保存

## � AI智能功能

### 整体架构

```
┌──────────────────────────────────────────────────────────────────┐
│                        AI智能测试平台                              │
├──────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐          │
│  │ 非标准Excel │───→│ AI用例转换器 │───→│ 标准化用例  │          │
│  │   测试用例  │    │             │    │  CSV/Excel  │          │
│  └─────────────┘    └─────────────┘    └──────┬──────┘          │
│                                               │                  │
│                                               ▼                  │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐          │
│  │ 用例对比器  │◄───│ 人工校验    │◄───│ 差异报告    │          │
│  └──────┬──────┘    └──────┬──────┘    └─────────────┘          │
│         │                  │                                     │
│         ▼                  ▼                                     │
│  ┌─────────────┐    ┌─────────────┐                             │
│  │ 反馈收集器  │───→│ 训练数据    │───→ AI模型优化              │
│  └─────────────┘    └─────────────┘                             │
│                                                                   │
│  ┌─────────────────────────────────────────────────────────────┐ │
│  │                    资产知识库                                │ │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │ │
│  │  │ elements.yaml│  │ actions.yaml │  │ test_data.yaml│      │ │
│  │  │  元素定位器  │  │   操作模板   │  │   测试数据   │      │ │
│  │  └──────────────┘  └──────────────┘  └──────────────┘      │ │
│  │         ▲                  ▲                                │ │
│  │         │                  │                                │ │
│  │  ┌──────┴──────────────────┴──────┐                        │ │
│  │  │        AI资产管理器            │                        │ │
│  │  │  · 智能元素生成                │                        │ │
│  │  │  · 操作模板扩展                │                        │ │
│  │  │  · 相似资产检索                │                        │ │
│  │  └────────────────────────────────┘                        │ │
│  └─────────────────────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────────────────────┘
```

### 1. AI配置

**环境变量配置：**

```powershell
# OpenAI配置
$env:AI_PROVIDER = "openai"
$env:OPENAI_API_KEY = "sk-xxx"
$env:AI_MODEL = "gpt-4"

# Azure OpenAI配置
$env:AI_PROVIDER = "azure_openai"
$env:AZURE_OPENAI_API_KEY = "xxx"
$env:AZURE_OPENAI_ENDPOINT = "https://xxx.openai.azure.com"
$env:AZURE_DEPLOYMENT_NAME = "gpt-4"

# Ollama本地模型配置
$env:AI_PROVIDER = "ollama"
$env:OLLAMA_HOST = "http://localhost:11434"
$env:AI_MODEL = "llama3"
```

**支持的AI后端：**
- ✅ OpenAI (GPT-4, GPT-3.5-turbo)
- ✅ Azure OpenAI
- ✅ Ollama (本地LLM)
- ✅ 自定义API（兼容OpenAI格式）

### 2. AI资产管理器

**智能生成元素配置：**

```powershell
# 根据描述生成元素定位器
python -m ai.ai_asset_manager suggest-element --desc "登录按钮" --page "login_page"

# 输出示例：
# login_button:
#   semantic_id: "login.submit.btn"
#   business_name: "登录按钮"
#   locators:
#     - "#login-btn"
#     - "button:has-text('登录')"
#   type: "button"
#   tags: ["认证", "主操作"]
```

**智能生成操作模板：**

```powershell
# 根据描述生成操作配置
python -m ai.ai_asset_manager suggest-action --desc "双击元素"

# 输出示例：
# double.click:
#   desc: "双击元素"
#   params: ["locator"]
#   code_template: "page.dblclick('{{locator}}')"
#   compatible_types: ["*"]
```

**验证和统计：**

```powershell
# 验证资产配置
python -m ai.ai_asset_manager validate

# 查看资产摘要
python -m ai.ai_asset_manager summary
```

### 3. AI用例转换器

**分析非标准用例格式：**

```powershell
# 分析源文件结构
python -m ai.ai_case_converter analyze --input legacy_cases.xlsx

# 输出：
# 📊 文件分析结果: legacy_cases.xlsx
#    文件类型: .xlsx
#    行数: 156
#    是否标准格式: 否
#    缺少的标准列: 操作ID, 目标元素ID
#    建议的列映射:
#       用例ID ← TestCaseID
#       用例名称 ← Description
```

**智能转换用例：**

```powershell
# AI辅助转换
python -m ai.ai_case_converter convert --input legacy_cases.xlsx --output standard_cases.xlsx

# 不使用AI，直接映射转换
python -m ai.ai_case_converter convert --input legacy_cases.xlsx --no-ai
```

**理解用例内容：**

```powershell
# 分析用例内容，提取关键信息
python -m ai.ai_case_converter understand --file test_case.txt
```

### 4. 用例对比校验

**对比原始与转换用例：**

```powershell
# 生成HTML对比报告
python -m ai.case_diff_checker diff --original old.xlsx --converted new.xlsx --format html

# 生成Excel对比报告
python -m ai.case_diff_checker diff --original old.xlsx --converted new.xlsx --format excel

# 输出：
# 📊 对比结果:
#    原始行数: 156
#    转换行数: 160
#    完全匹配: 140
#    有修改: 12
#    新增: 4
#    删除: 0
#    需要审核: 16
```

### 5. 人工反馈收集

**收集审核反馈用于AI优化：**

```powershell
# 查看反馈统计
python -m ai.feedback_collector stats

# 从对比报告导入反馈
python -m ai.feedback_collector import --report diff_report.json --reviewer "张三"

# 导出训练数据
python -m ai.feedback_collector export --output training_data.jsonl
```

### 6. Python API使用

```python
from ai import AIAssetManager, AICaseConverter, CaseDiffChecker, FeedbackCollector

# === AI资产管理 ===
manager = AIAssetManager()

# 生成元素配置
result = manager.suggest_element(
    description="搜索输入框",
    page_name="search_page",
    url="https://example.com/search"
)
if result['success']:
    print(result['config'])

# 添加到配置
manager.add_element("search_page", "search_input", result['config'])

# 查找相似元素
similar = manager.find_similar_element("搜索按钮")


# === AI用例转换 ===
converter = AICaseConverter()

# 分析源文件
analysis = converter.analyze_source_format("legacy_cases.xlsx")

# 转换用例
result = converter.convert(
    input_path="legacy_cases.xlsx",
    output_path="standard_cases.xlsx",
    use_ai=True
)


# === 用例对比 ===
checker = CaseDiffChecker()

# 对比文件
result = checker.compare("original.xlsx", "converted.xlsx")

# 导出报告
checker.export_report("report.html", format="html")


# === 反馈收集 ===
collector = FeedbackCollector()

# 收集元素反馈
collector.collect_element_feedback(
    original_desc="登录按钮",
    ai_element={"semantic_id": "login.btn", ...},
    human_element={"semantic_id": "login.submit.btn", ...},  # 人工修正
    approved=False,
    reviewer="测试工程师",
    comment="语义ID命名需要更具体"
)

# 导出训练数据
collector.export_training_data("training_data.jsonl")
```

### 7. 工作流程示例

**完整的非标准用例转换流程：**

```powershell
# 1. 分析源文件格式
python -m ai.ai_case_converter analyze --input old_cases.xlsx

# 2. AI辅助转换
python -m ai.ai_case_converter convert --input old_cases.xlsx --output new_cases.xlsx

# 3. 对比差异，生成审核报告
python -m ai.case_diff_checker diff --original old_cases.xlsx --converted new_cases.xlsx --format html

# 4. 人工审核报告（手动完成）
# 打开 output/diff_report_xxx.html 进行审核

# 5. 导入审核结果
python -m ai.feedback_collector import --report output/diff_report_xxx.json --reviewer "审核人"

# 6. 查看反馈统计
python -m ai.feedback_collector stats

# 7. 导出训练数据（用于AI持续优化）
python -m ai.feedback_collector export --output training_data.jsonl
```

### 8. 持续优化闭环

```
     ┌────────────────────────────────────────────────────┐
     │                                                    │
     ▼                                                    │
┌─────────┐    ┌─────────┐    ┌─────────┐    ┌─────────┐ │
│ 非标准  │───→│ AI转换  │───→│ 人工    │───→│ 反馈    │─┘
│ 用例    │    │         │    │ 校验    │    │ 收集    │
└─────────┘    └─────────┘    └─────────┘    └────┬────┘
                    ▲                              │
                    │         ┌─────────┐         │
                    └─────────│ 模型    │◄────────┘
                              │ 优化    │
                              └─────────┘
```

**优化方式：**
1. **Prompt优化**：根据反馈调整提示词
2. **Few-shot学习**：将典型样本加入提示词
3. **模型微调**：使用收集的训练数据微调专属模型
4. **RAG增强**：将资产库作为知识库，增强检索

## �🤝 贡献指南

欢迎贡献！请遵循以下步骤：

1. Fork 本项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

## 📄 许可证

本项目采用 MIT 许可证 - 详见 [LICENSE](LICENSE) 文件

## 🙏 致谢

- [Playwright](https://playwright.dev/) - 强大的浏览器自动化框架
- [Jinja2](https://jinja.palletsprojects.com/) - 灵活的模板引擎
- [Pandas](https://pandas.pydata.org/) - 数据处理利器

## 📧 联系方式

如有问题或建议，欢迎：
- 提交 Issue
- 发起 Discussion
- 贡献代码

---

**快速链接:**
- [完整示例](test_cases/todomvc_test_cases.csv)
- [配置示例](config/)
- [生成模板](templates/playwright_template.j2)

Happy Testing! 🚀
