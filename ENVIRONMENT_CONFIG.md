# 测试环境配置指南

## 📋 概述

本项目支持多环境配置，可在不同测试环境（开发/测试/预发布/生产）之间快速切换。

---

## 🎯 需要修改的文件

### 1️⃣ **config/test_data.yaml** - 核心环境配置

这是最重要的环境配置文件，定义了所有环境的基础URL和测试数据。

```yaml
# ========== 环境配置 ==========
environments:
  # 开发环境
  dev:
    base_url: "https://dev.example.com"
    api_url: "https://dev-api.example.com"
    timeout: 30000
    
  # 测试环境
  test:
    base_url: "https://test.example.com"
    api_url: "https://test-api.example.com"
    timeout: 20000
    
  # 预发布环境
  staging:
    base_url: "https://staging.example.com"
    api_url: "https://staging-api.example.com"
    timeout: 15000
    
  # 生产环境
  prod:
    base_url: "https://www.example.com"
    api_url: "https://api.example.com"
    timeout: 10000

# ========== 测试账号（按环境） ==========
users:
  dev:
    admin:
      username: "dev_admin"
      password: "Dev@123456"
    normal:
      username: "dev_user"
      password: "Dev@123456"
      
  test:
    admin:
      username: "test_admin"
      password: "Test@123456"
    normal:
      username: "test_user"
      password: "Test@123456"
      
  staging:
    admin:
      username: "staging_admin"
      password: "Staging@123456"
    normal:
      username: "staging_user"
      password: "Staging@123456"
      
  prod:
    admin:
      username: "prod_admin"
      password: "Prod@SecurePass!"
    normal:
      username: "prod_user"
      password: "Prod@SecurePass!"

# ========== 测试数据 ==========
test_data:
  products:
    item1: "产品A"
    item2: "产品B"
  orders:
    order_id: "ORD-2026-001"
```

---

### 2️⃣ **test_cases/*.csv** - 测试用例引用

CSV文件中使用YAML路径引用环境数据：

| test_case_id | case_name | priority | preconditions | step_no | operation | semantic_id | data_reference | expected_result | remarks |
|--------------|-----------|----------|---------------|---------|-----------|-------------|----------------|-----------------|---------|
| TC_LOGIN_01 | 登录测试环境 | HIGH | 无 | 1 | navigate.to | login_page | environments.test.base_url | 打开成功 | |
| TC_LOGIN_01 | 登录测试环境 | HIGH | 无 | 2 | input.text | username_input | users.test.admin.username | 输入成功 | |
| TC_LOGIN_01 | 登录测试环境 | HIGH | 无 | 3 | input.text | password_input | users.test.admin.password | 输入成功 | |

**关键点：**
- `data_reference` 列使用 `environments.<环境名>.base_url` 引用不同环境
- 账号数据使用 `users.<环境名>.<角色>.<字段>` 引用

---

### 3️⃣ **output/conftest.py** - pytest环境配置（可选）

如果需要通过pytest命令行切换环境，可以增强conftest.py：

```python
import pytest
import os

def pytest_addoption(parser):
    """添加命令行选项"""
    parser.addoption(
        "--env",
        action="store",
        default="test",
        help="测试环境: dev, test, staging, prod"
    )

@pytest.fixture(scope="session")
def test_env(request):
    """获取测试环境"""
    return request.config.getoption("--env")

@pytest.fixture(scope="session")
def base_url(test_env):
    """根据环境返回基础URL"""
    env_urls = {
        "dev": "https://dev.example.com",
        "test": "https://test.example.com",
        "staging": "https://staging.example.com",
        "prod": "https://www.example.com"
    }
    return env_urls.get(test_env, env_urls["test"])

# 浏览器配置
@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args):
    return {
        **browser_type_launch_args,
        "executable_path": r'C:\Users\Canway\AppData\Local\ms-playwright\chromium-1208\chrome-win64\chrome.exe',
        "headless": False
    }
```

---

## 🚀 使用方法

### 方式1：修改CSV文件（推荐）

**直接在CSV的data_reference列指定环境：**

```csv
# 测试环境
TC_LOGIN_01,登录测试,HIGH,无,1,navigate.to,login_page,environments.test.base_url,打开成功,

# 生产环境
TC_LOGIN_02,登录生产,HIGH,无,1,navigate.to,login_page,environments.prod.base_url,打开成功,
```

**优点：** 简单直接，无需额外配置

---

### 方式2：使用pytest命令行参数

如果配置了conftest.py，可以通过命令行切换：

```bash
# 测试环境
pytest output/test_generated.py --env=test -v

# 预发布环境
pytest output/test_generated.py --env=staging -v

# 生产环境
pytest output/test_generated.py --env=prod -v
```

**优点：** 灵活，无需修改CSV文件

---

### 方式3：使用环境变量

**1. 在test_data.yaml中引用环境变量：**

```yaml
environments:
  current:
    base_url: "${BASE_URL}"  # 从环境变量读取
    api_url: "${API_URL}"
```

**2. 在CSV中使用：**

```csv
TC_TEST_01,测试,HIGH,无,1,navigate.to,page,environments.current.base_url,成功,
```

**3. 运行前设置环境变量：**

```powershell
# PowerShell
$env:BASE_URL = "https://test.example.com"
$env:API_URL = "https://test-api.example.com"
pytest output/test_generated.py -v
```

```bash
# Linux/Mac
export BASE_URL="https://test.example.com"
export API_URL="https://test-api.example.com"
pytest output/test_generated.py -v
```

**优点：** CI/CD友好，适合自动化流程

---

## 🔒 敏感数据处理

### 加密密码（推荐生产环境）

**1. 在test_data.yaml中使用加密格式：**

```yaml
users:
  prod:
    admin:
      username: "prod_admin"
      password: "@encrypt:base64:UHJvZEBTZWN1cmVQYXNzIQ=="  # Base64加密
```

**2. data_resolver.py会自动解密：**

converter/data_resolver.py已实现加密解析功能，支持：
- `@encrypt:base64:xxx` - Base64编码
- 可扩展其他加密方式（AES, RSA等）

---

## 📊 完整配置示例

### 示例1：多环境登录测试

**config/test_data.yaml:**

```yaml
environments:
  test:
    base_url: "https://test.myapp.com"
  prod:
    base_url: "https://www.myapp.com"

users:
  test:
    admin: {username: "test_admin", password: "Test123"}
  prod:
    admin: {username: "admin", password: "@encrypt:base64:QWRtaW4xMjM="}
```

**test_cases/login_test.csv:**

| test_case_id | case_name | priority | step_no | operation | semantic_id | data_reference | expected_result |
|--------------|-----------|----------|---------|-----------|-------------|----------------|-----------------|
| TC_LOGIN_TEST | 测试环境登录 | HIGH | 1 | navigate.to | login_page | environments.test.base_url | 成功 |
| TC_LOGIN_TEST | 测试环境登录 | HIGH | 2 | input.text | username | users.test.admin.username | 成功 |
| TC_LOGIN_PROD | 生产环境登录 | HIGH | 1 | navigate.to | login_page | environments.prod.base_url | 成功 |
| TC_LOGIN_PROD | 生产环境登录 | HIGH | 2 | input.text | username | users.prod.admin.username | 成功 |

**生成并运行：**

```bash
python main.py test_cases/login_test.csv output/test_login.py
pytest output/test_login.py::test_tc_login_test -v  # 测试环境
pytest output/test_login.py::test_tc_login_prod -v  # 生产环境
```

---

## 🎯 最佳实践

### ✅ 推荐做法

1. **分离环境配置** - 将环境相关数据统一放在test_data.yaml
2. **使用引用路径** - CSV中使用`environments.<env>.xxx`引用
3. **加密敏感数据** - 生产环境密码使用`@encrypt:`前缀
4. **环境变量优先** - CI/CD中优先使用环境变量
5. **版本控制隔离** - 生产环境配置不要提交到Git

### ❌ 避免做法

1. **硬编码URL** - 不要在CSV中直接写死URL
2. **明文密码** - 生产环境禁止明文存储密码
3. **混合环境** - 一个CSV文件只针对一个环境
4. **缺少备注** - data_reference使用复杂路径时要加备注

---

## 🔍 快速检查清单

切换环境前检查：

- [ ] config/test_data.yaml 已配置目标环境的base_url
- [ ] config/test_data.yaml 已配置目标环境的用户账号
- [ ] test_cases/*.csv 的data_reference引用了正确的环境路径
- [ ] 敏感数据已加密或使用环境变量
- [ ] config/elements.yaml 中的元素定位器适配目标环境
- [ ] output/conftest.py 的浏览器路径正确

---

## 📞 常见问题

**Q: 如何快速在测试和生产环境间切换？**

A: 最简单的方法是准备两个CSV文件：
- `test_cases/xxx_test.csv` - data_reference使用`environments.test.*`
- `test_cases/xxx_prod.csv` - data_reference使用`environments.prod.*`

**Q: 不同环境的元素定位器不同怎么办？**

A: 在config/elements.yaml中为不同环境定义不同的页面：

```yaml
pages:
  login_page_test:
    url: "https://test.example.com/login"
    elements:
      username: "#test-username"
  login_page_prod:
    url: "https://www.example.com/login"
    elements:
      username: "#username"  # 生产环境ID不同
```

**Q: 如何在CI/CD中自动切换环境？**

A: 使用环境变量 + pytest参数：

```yaml
# .gitlab-ci.yml 示例
test:staging:
  script:
    - export TEST_ENV=staging
    - pytest output/ --env=staging -v

test:prod:
  script:
    - export TEST_ENV=prod
    - pytest output/ --env=prod -v
  only:
    - main
```

---

## 📚 相关文档

- [README.md](README.md) - 项目主文档
- [QUICK_REFERENCE.md](QUICK_REFERENCE.md) - 快速参考手册
- [config/test_data.yaml](config/test_data.yaml) - 数据配置文件
