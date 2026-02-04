# 🌐 Web前端使用指南

## 快速启动

```powershell
# 1. 安装依赖
pip install -r requirements.txt

# 2. 启动Web服务
python run_web.py
```

启动成功后，访问以下地址：
- **主页**: http://localhost:8000
- **用例编辑器**: http://localhost:8000/editor
- **对比转换**: http://localhost:8000/compare
- **资产管理**: http://localhost:8000/assets
- **API文档**: http://localhost:8000/docs

---

## 功能页面说明

### 1️⃣ 用例编辑器 (`/editor`)

**功能描述**：可视化创建测试用例，选择操作、元素、填写数据引用，自动生成Excel和Playwright脚本。

**使用步骤**：

1. **填写用例基本信息**
   - 用例ID：如 `TC_LOGIN_01`
   - 用例名称：如 `用户登录测试`
   - 前置条件：如 `无` 或 `已注册用户`
   - 优先级：高/中/低

2. **添加测试步骤**
   - 点击"添加步骤"按钮
   - **操作ID**：从下拉框选择（如 `navigate.to`、`click.button`、`input.text`）
   - **目标元素ID**：自动联动显示兼容的元素（如 `login_page.url`、`todo.input.new`）
   - **数据引用**：支持下拉选择或自定义输入（如 `users.admin.username`）
   - **预期结果**：可选填写

3. **校验用例**
   - 点击"校验用例"按钮
   - 系统自动检查操作、元素是否定义
   - 显示错误和警告信息

4. **导出**
   - **导出Excel**：生成标准格式的Excel测试用例文件
   - **导出Playwright脚本**：生成可执行的Python测试脚本

---

### 2️⃣ 对比转换 (`/compare`)

**功能描述**：上传非标准格式的Excel用例，AI智能转换为标准格式，并排对比查看差异。

**使用步骤**：

1. **上传原始Excel**
   - 拖拽文件到上传区域，或点击选择文件
   - 支持 `.xlsx`、`.xls`、`.csv` 格式

2. **查看分析结果**
   - 自动分析文件列结构
   - 显示是否为标准格式
   - 显示缺失的标准列
   - 建议的列映射关系

3. **执行转换**
   - 勾选"使用AI智能转换"获得更好的转换效果
   - 点击"开始转换"按钮

4. **对比查看**
   - 左侧显示原始数据
   - 右侧显示转换后的结构化数据
   - 可滚动查看完整内容

5. **下载结果**
   - 点击"下载结构化Excel"保存转换后的文件

---

### 3️⃣ 资产管理 (`/assets`)

**功能描述**：查看和管理元素定位器、操作动作、测试数据。

**三个标签页**：

1. **元素定位器** (`elements.yaml`)
   - 按页面分组显示所有元素
   - 显示语义ID、业务名称、类型、定位器、标签

2. **操作动作** (`actions.yaml`)
   - 按类别分组显示所有操作
   - 显示操作ID、描述、参数、兼容元素类型

3. **测试数据** (`test_data.yaml`)
   - 显示所有数据路径和值
   - 支持在用例编辑器中引用这些数据

---

## API接口说明

### 用例管理 API

| 接口 | 方法 | 说明 |
|------|------|------|
| `/api/cases/template` | GET | 获取用例模板结构 |
| `/api/cases/generate` | POST | 生成Excel和Playwright脚本 |
| `/api/cases/upload` | POST | 上传并解析用例文件 |
| `/api/cases/validate` | POST | 校验用例配置 |

### 资产管理 API

| 接口 | 方法 | 说明 |
|------|------|------|
| `/api/assets/elements` | GET | 获取所有元素定义 |
| `/api/assets/actions` | GET | 获取所有操作定义 |
| `/api/assets/test-data` | GET | 获取测试数据定义 |
| `/api/assets/summary` | GET | 获取资产统计摘要 |

### 转换功能 API

| 接口 | 方法 | 说明 |
|------|------|------|
| `/api/convert/upload-and-analyze` | POST | 上传并分析文件格式 |
| `/api/convert/transform` | POST | 转换为标准格式 |
| `/api/convert/compare` | POST | 对比两个文件 |
| `/api/convert/download-template` | GET | 下载标准用例模板 |

---

## 完整工作流程示例

### 场景1：创建新测试用例

```
1. 打开用例编辑器 http://localhost:8000/editor
2. 填写用例信息：
   - 用例ID: TC_TODO_01
   - 用例名称: 添加待办任务
   - 优先级: 高
3. 添加步骤：
   - 步骤1: navigate.to → todomvc_page.url → environments.staging.base_url
   - 步骤2: wait.for → todo.input.new → 3000
   - 步骤3: input.press → todo.input.new → todos.task1
4. 点击"校验用例"确认无误
5. 点击"导出Excel"下载标准用例文件
6. 点击"导出Playwright脚本"下载测试脚本
7. 运行测试: pytest output/test_generated_xxx.py -v
```

### 场景2：转换已有非标准用例

```
1. 打开对比转换 http://localhost:8000/compare
2. 上传非标准的Excel用例文件
3. 查看AI分析结果，确认列映射关系
4. 勾选"使用AI智能转换"
5. 点击"开始转换"
6. 对比原始数据和转换后数据
7. 点击"下载结构化Excel"
8. 使用 main.py 生成Playwright脚本:
   python main.py output/converted_xxx.xlsx
```

---

## 常见问题

### Q: 服务启动失败？
```powershell
# 确保安装了所有依赖
pip install fastapi uvicorn python-multipart pandas openpyxl pyyaml jinja2 -q

# 重新启动
python run_web.py
```

### Q: 操作/元素下拉为空？
检查 `config/` 目录下的 `elements.yaml` 和 `actions.yaml` 文件是否存在且格式正确。

### Q: 转换失败？
- 确保上传的文件格式正确（.xlsx/.xls/.csv）
- 检查文件内容是否有数据
- 查看浏览器控制台的错误信息

### Q: 如何添加新的操作或元素？
1. 打开资产管理页面 `/assets` 查看现有配置
2. 手动编辑 `config/actions.yaml` 或 `config/elements.yaml`
3. 刷新页面即可看到新增的资产

---

## 技术栈

- **后端**: FastAPI + Python
- **前端**: HTML + Tailwind CSS + Alpine.js
- **数据处理**: Pandas + OpenPyXL
- **模板引擎**: Jinja2

---

Happy Testing! 🚀
