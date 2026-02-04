# 快速参考指南 (Quick Reference)

## 📦 安装 (Installation)

```powershell
# 1. 安装依赖
pip install -r requirements.txt

# 2. 安装Playwright浏览器
playwright install
```

## 🚀 快速开始 (Quick Start)

```powershell
# 运行演示
.\demo.ps1

# 或直接生成测试
python main.py

# 查看生成的脚本
cat output/test_todomvc_test_cases_generated.py

# 运行测试
pytest output/test_todomvc_test_cases_generated.py -v -s
```

## 📝 常用命令 (Common Commands)

### 生成测试脚本
```powershell
# 使用默认配置
python main.py

# 指定输入文件
python main.py test_cases/my_tests.csv

# 指定输入和输出
python main.py test_cases/my_tests.csv output/my_tests.py
```

### 验证配置
```powershell
# 验证所有配置
python -m converter.validator

# 验证特定CSV
python -m converter.validator test_cases/my_tests.csv
```

### 运行测试
```powershell
# 使用pytest（推荐）
pytest output/test_xxx.py -v -s

# 运行单个测试
pytest output/test_xxx.py::test_tc_todo_01 -v -s

# 使用playwright
playwright test output/test_xxx.py --headed

# 生成HTML报告
pytest output/test_xxx.py --html=report.html
```

## 📋 CSV格式快速参考

### 必需列
- **用例ID**: 唯一标识符 (如: TC_TODO_01)
- **用例名称**: 用例描述
- **步骤序号**: 步骤顺序 (1, 2, 3...)
- **操作ID**: 引用actions.yaml中的操作

### 可选列
- **前置条件**: 测试前置要求
- **目标元素ID**: 引用elements.yaml中的元素
- **数据引用**: 引用test_data.yaml中的数据
- **预期结果ID**: 预期结果
- **后置动作**: 清理操作
- **优先级**: high/medium/low

### 示例行
```csv
用例ID,用例名称,前置条件,步骤序号,操作ID,目标元素ID,数据引用,预期结果ID,后置动作,优先级
TC_001,测试登录,无,1,navigate.to,,https://example.com,,,high
TC_001,测试登录,无,2,input.text,username.input,users.admin.username,,,
TC_001,测试登录,无,3,click.button,login.button,,,,
```

## ⚙️ 配置文件快速参考

### elements.yaml - 页面元素
```yaml
pages:
  my_page:
    url: "https://example.com"
    elements:
      my_button:
        semantic_id: "mypage.button.submit"
        business_name: "提交按钮"
        locators:
          - "#submit-btn"    # 首选
          - ".submit"        # 备用
        type: "button"
```

### actions.yaml - 操作动作
```yaml
actions:
  my.action:
    desc: "操作描述"
    params: ["locator", "value"]
    code_template: "page.fill('{{locator}}', '{{value}}')"
    compatible_types: ["input"]
```

### test_data.yaml - 测试数据
```yaml
users:
  admin:
    username: "admin"
    password: "pass123"

urls:
  staging: "https://staging.example.com"
  prod: "https://example.com"
```

## 🔑 数据引用语法

### YAML路径引用
```
users.admin.username  → "admin"
urls.staging          → "https://staging.example.com"
```

### 环境变量引用
```powershell
# 设置环境变量
$env:MY_URL = "https://test.com"

# 在配置中引用
${MY_URL}  → "https://test.com"
```

### 加密数据
```python
# 生成加密数据
from converter.data_resolver import encrypt_value
encrypted = encrypt_value("MyPassword", "base64")
# @encrypt:base64:TXlQYXNzd29yZA==

# 在配置中使用
password: "@encrypt:base64:TXlQYXNzd29yZA=="
```

## 🎯 常见操作ID

| 操作ID | 说明 | 参数 | 示例 |
|--------|------|------|------|
| navigate.to | 打开页面 | url | https://example.com |
| input.text | 输入文本 | locator, value | 元素ID, 文本内容 |
| input.press | 输入并按键 | locator, value, key | 元素ID, 文本, Enter |
| click.button | 点击按钮 | locator | 元素ID |
| assert.visible | 断言可见 | locator | 元素ID |
| assert.text | 断言文本 | locator, expected | 元素ID, 预期文本 |
| assert.contain | 断言包含 | locator, expected | 元素ID, 包含文本 |
| assert.count | 断言数量 | locator, count | 元素ID, 数量 |
| wait.for | 等待元素 | locator, timeout | 元素ID, 毫秒 |

## 🐛 故障排除

### 问题: 元素未定义
```
❌ 元素未定义: xxx.xxx.xxx
```
**解决**: 在 `config/elements.yaml` 中添加元素定义

### 问题: 操作未定义
```
❌ 操作未定义: xxx.xxx
```
**解决**: 在 `config/actions.yaml` 中添加操作定义

### 问题: 数据引用失败
```
⚠️ 数据引用失败: xxx.xxx.xxx
```
**解决**: 检查 `config/test_data.yaml` 中的数据路径

### 问题: CSV格式错误
```
CSV缺少必需列: xxx
```
**解决**: 确保CSV包含所有必需列，使用UTF-8编码

### 问题: 测试运行失败
```
ModuleNotFoundError: No module named 'playwright'
```
**解决**: 
```powershell
pip install playwright pytest pytest-playwright
playwright install
```

## 💡 最佳实践

### 1. 元素定位器优先级
```
1. ID选择器:      #element-id
2. 属性选择器:    [data-testid="xxx"]
3. CSS类:         .class-name
4. 文本定位:      text=显示文本
5. XPath:         //div[@class='xxx']
```

### 2. 用例设计
- ✅ 每个用例测试一个功能点
- ✅ 用例间相互独立
- ✅ 可以重复运行
- ✅ 命名清晰有意义

### 3. 数据管理
- 🔒 敏感数据使用加密
- 🌍 环境相关用环境变量
- 📦 共享数据在test_data.yaml
- 📝 特定数据写在CSV中

### 4. 项目维护
```powershell
# 定期验证
python -m converter.validator

# 更新依赖
pip install -r requirements.txt --upgrade

# 更新浏览器
playwright install
```

## 📞 获取帮助

### 查看文档
- 详细文档: `README.md`
- 改进说明: `IMPROVEMENTS.md`
- 本快速参考: `QUICK_REFERENCE.md`

### 运行示例
```powershell
# 运行完整演示
.\demo.ps1

# 查看示例配置
cat config/elements.yaml
cat config/actions.yaml
cat config/test_data.yaml

# 查看示例用例
cat test_cases/todomvc_test_cases.csv
```

### 调试技巧
```powershell
# 启用详细输出
pytest output/test_xxx.py -v -s

# 只运行一个测试
pytest output/test_xxx.py::test_tc_xxx_01 -v -s

# 失败时进入调试
pytest output/test_xxx.py --pdb

# 生成测试报告
pytest output/test_xxx.py --html=report.html --self-contained-html
```

## 🎓 学习资源

- **Playwright文档**: https://playwright.dev/python/
- **Pandas文档**: https://pandas.pydata.org/docs/
- **Jinja2文档**: https://jinja.palletsprojects.com/
- **pytest文档**: https://docs.pytest.org/

---

**提示**: 将此文件保存为书签，随时快速查阅！ 📚
