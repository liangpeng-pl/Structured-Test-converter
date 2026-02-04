# Excel格式测试用例使用指南

## 📊 概述

本项目完全支持使用Excel格式（.xlsx、.xls）编写测试用例，提供比CSV更友好的编辑体验。

---

## 🎯 为什么使用Excel？

### Excel的优势

| 特性 | Excel | CSV |
|------|-------|-----|
| 可视化编辑 | ✅ 所见即所得 | ❌ 纯文本 |
| 单元格格式化 | ✅ 颜色、字体、边框 | ❌ 不支持 |
| 数据验证 | ✅ 下拉列表、限制输入 | ❌ 手动输入 |
| 公式支持 | ✅ 自动计算、引用 | ❌ 不支持 |
| 多工作表 | ✅ 按模块分sheet | ❌ 单文件单表 |
| 注释功能 | ✅ 单元格备注 | ❌ 不支持 |
| 版本控制 | ⚠️ 二进制格式 | ✅ 文本diff |

### 推荐使用场景

**✅ 适合用Excel：**
- 手工编写测试用例
- 非技术人员编写用例
- 需要可视化管理大量用例
- 需要使用公式自动生成数据
- 需要颜色标记优先级/状态

**✅ 适合用CSV：**
- 程序化生成测试用例
- Git版本控制和diff
- 轻量级快速编辑
- 脚本批量处理

---

## 🚀 快速开始

### 方法1：使用现成模板

```powershell
# 1. 复制模板文件
Copy-Item test_cases/todomvc_test_cases.xlsx test_cases/my_test.xlsx

# 2. 用Excel打开并修改
# 3. 生成测试脚本
python main.py test_cases/my_test.xlsx

# 4. 运行测试
pytest output/test_my_test_generated.py -v
```

### 方法2：从头创建

**1. 创建Excel文件，添加列标题：**

| 用例ID | 用例名称 | 前置条件 | 步骤序号 | 操作ID | 目标元素ID | 数据引用 | 预期结果ID | 后置动作 | 优先级 |
|--------|----------|----------|----------|--------|------------|----------|------------|----------|--------|

**2. 填写测试步骤：**

| 用例ID | 用例名称 | 前置条件 | 步骤序号 | 操作ID | 目标元素ID | 数据引用 | 预期结果ID | 后置动作 | 优先级 |
|--------|----------|----------|----------|--------|------------|----------|------------|----------|--------|
| TC_LOGIN_01 | 用户登录 | 无 | 1 | navigate.to | login_page.url | environments.test.base_url | | | high |
| TC_LOGIN_01 | 用户登录 | 无 | 2 | input.text | login.username | users.admin.username | | | high |
| TC_LOGIN_01 | 用户登录 | 无 | 3 | input.text | login.password | users.admin.password | | | high |
| TC_LOGIN_01 | 用户登录 | 无 | 4 | click.button | login.submit_btn | | | logout | high |

**3. 保存并生成脚本：**

```powershell
python main.py test_cases/my_test.xlsx output/test.py
```

---

## 🎨 Excel高级技巧

### 1. 使用数据验证（下拉列表）

**为"优先级"列添加下拉选项：**

1. 选中优先级列（如K列）
2. 数据 → 数据验证
3. 设置：
   - 允许：列表
   - 来源：`high,medium,low`
4. 确定

现在输入时可以从下拉列表选择，避免拼写错误！

**同样可以为其他列添加：**
- **操作ID列**：`navigate.to,input.text,click.button,wait.for,assert.visible`
- **前置条件列**：`无,已登录,已配置环境`

### 2. 使用条件格式化

**根据优先级自动着色：**

1. 选中优先级列
2. 开始 → 条件格式 → 新建规则
3. 设置规则：
   - 条件：单元格值 = "high"
   - 格式：红色填充
4. 添加其他规则：
   - medium → 黄色
   - low → 绿色

### 3. 使用公式自动编号

**步骤序号自动递增：**

假设用例从第2行开始：

```excel
D2单元格：=IF(A2=A1, D1+1, 1)
```

这个公式会自动检测：
- 如果当前行的用例ID与上一行相同 → 步骤号+1
- 如果是新用例 → 步骤号重置为1

然后向下拖动填充！

### 4. 冻结首行（表头固定）

```
视图 → 冻结窗格 → 冻结首行
```

滚动时表头始终可见。

### 5. 使用颜色分组

为不同模块的用例设置不同背景色：

- 🔵 登录模块：蓝色
- 🟢 订单模块：绿色
- 🟡 支付模块：黄色

便于快速识别和管理！

### 6. 添加注释

在复杂步骤的单元格上右键 → 插入批注，记录说明。

### 7. 多工作表管理

为大型项目创建多个sheet：

```
Sheet1: 登录测试用例
Sheet2: 订单测试用例
Sheet3: 支付测试用例
```

**注意：** 工具默认读取第一个sheet，如果需要指定sheet，可以修改代码或将目标sheet移到第一个位置。

---

## 🔧 从CSV转换到Excel

**快速转换现有CSV文件：**

```powershell
# Python命令行转换
python -c "import pandas as pd; df = pd.read_csv('test_cases/my_test.csv'); df.to_excel('test_cases/my_test.xlsx', index=False, sheet_name='test_cases')"
```

**批量转换：**

```powershell
# 转换test_cases目录下所有CSV
Get-ChildItem test_cases\*.csv | ForEach-Object {
    $csv = $_.FullName
    $xlsx = $_.FullName -replace '\.csv$', '.xlsx'
    python -c "import pandas as pd; pd.read_csv('$csv').to_excel('$xlsx', index=False)"
    Write-Host "✅ 转换完成: $xlsx"
}
```

---

## 📝 Excel模板示例

### 基础模板

下载使用：[test_cases/todomvc_test_cases.xlsx](test_cases/todomvc_test_cases.xlsx)

**特点：**
- ✅ 包含所有必需列
- ✅ 列标题已格式化（加粗、居中）
- ✅ 包含3个完整测试用例示例
- ✅ 可直接运行验证

### 高级模板（建议自己创建）

**增强功能：**
1. 优先级列使用数据验证（下拉列表）
2. 优先级列使用条件格式化（颜色标记）
3. 步骤序号使用公式自动生成
4. 冻结首行便于浏览
5. 不同模块用颜色分组
6. 复杂步骤添加批注说明

---

## ⚠️ 注意事项

### 1. 文件格式

- ✅ 支持：`.xlsx`（推荐）、`.xls`
- ❌ 不支持：`.xlsm`（含宏）、`.xlsb`（二进制）

### 2. Sheet名称

- 工具默认读取**第一个sheet**
- 建议命名为`test_cases`以保持规范
- 如需读取指定sheet，可以修改`script_generator.py`中的`_load_test_cases`方法

### 3. 列名完全匹配

必需列名称必须与CSV格式完全一致（包括中文）：

```
用例ID、用例名称、前置条件、步骤序号、操作ID、目标元素ID、数据引用、预期结果ID、后置动作、优先级
```

### 4. 数据类型

Excel可能自动转换数据类型：
- 步骤序号：保持为数字
- 用例ID：可以是文本（推荐加前缀如`TC_`避免被当作数字）
- 数据引用：如果是纯数字可能被识别为数字，加单引号`'`前缀保持为文本

### 5. 空单元格处理

- Excel中的空单元格会被正确识别为空值
- 不要使用空格字符填充空单元格

### 6. 版本控制

- Excel是二进制格式，Git diff不友好
- 建议：
  - 核心用例用CSV维护（便于版本控制）
  - 临时测试用Excel编写（便于快速编辑）
  - 或同时维护两种格式

---

## 🔍 常见问题

### Q1: Excel文件太大怎么办？

**A:** 可以按模块拆分多个Excel文件：

```
test_cases/
  ├── login_tests.xlsx
  ├── order_tests.xlsx
  └── payment_tests.xlsx
```

分别生成测试脚本：

```powershell
python main.py test_cases/login_tests.xlsx output/test_login.py
python main.py test_cases/order_tests.xlsx output/test_order.py
python main.py test_cases/payment_tests.xlsx output/test_payment.py
```

### Q2: 如何在Excel中使用公式引用test_data.yaml？

**A:** Excel中只能填写引用路径字符串，实际数据在脚本生成时解析：

```
数据引用列：users.admin.username
```

不要在Excel中使用Excel公式，用例生成器会自动从YAML中解析！

### Q3: Excel中的格式化会影响生成吗？

**A:** 不会！工具只读取单元格的**文本内容**，颜色、字体、边框等格式仅用于可视化管理，不影响脚本生成。

### Q4: 能否从Excel公式动态生成测试数据？

**A:** 可以！Excel公式的计算结果会被读取。例如：

```excel
# A列（步骤序号）使用公式
=IF(A2=A1, D1+1, 1)

# 数据引用列使用公式
="users.user" & ROW()-1 & ".username"
```

生成时会读取公式的计算结果。

### Q5: 如何指定读取哪个sheet？

**A:** 修改`converter/script_generator.py`中的`_load_test_cases`方法：

```python
# 原代码（读取第一个sheet）
return pd.read_excel(file_path, sheet_name=0)

# 修改为指定sheet名称
return pd.read_excel(file_path, sheet_name='我的测试用例')
```

或者，确保目标sheet是第一个sheet。

---

## 📊 对比总结

### 使用CSV当你需要：
- ✅ 版本控制和团队协作
- ✅ 程序化生成测试用例
- ✅ 轻量级快速编辑
- ✅ 命令行批量处理

### 使用Excel当你需要：
- ✅ 可视化友好编辑
- ✅ 非技术人员参与
- ✅ 数据验证和格式化
- ✅ 公式自动计算
- ✅ 颜色分类管理

### 最佳实践：
1. **开发阶段**：用Excel快速编写和调试用例
2. **稳定后**：导出为CSV提交到Git
3. **持续维护**：根据团队习惯选择格式
4. **大型项目**：Excel编写 + 定期同步到CSV

---

## 🎓 实战演练

### 练习1：创建登录测试Excel

**任务：** 创建一个包含正常登录和异常登录的Excel测试用例。

**步骤：**
1. 复制模板：`Copy-Item test_cases/todomvc_test_cases.xlsx test_cases/login_test.xlsx`
2. 打开`login_test.xlsx`，清空内容，保留表头
3. 填写2个测试用例（正常登录、密码错误）
4. 生成脚本：`python main.py test_cases/login_test.xlsx`
5. 运行验证：`pytest output/test_login_test_generated.py -v`

### 练习2：使用条件格式标记优先级

**任务：** 为优先级列添加颜色标记。

**步骤：**
1. 选中优先级列
2. 条件格式 → 新建规则
3. 设置：high=红色、medium=黄色、low=绿色
4. 查看效果

### 练习3：使用公式自动编号

**任务：** 步骤序号自动递增。

**步骤：**
1. 第一个步骤序号手动填1
2. 第二行填写公式：`=IF(A2=A1, D1+1, 1)`
3. 向下拖动填充
4. 测试：复制一个用例，看步骤号是否正确重置

---

## 📚 相关文档

- [README.md](README.md) - 项目主文档
- [QUICK_REFERENCE.md](QUICK_REFERENCE.md) - 快速参考
- [ENVIRONMENT_CONFIG.md](ENVIRONMENT_CONFIG.md) - 环境配置

---

Happy Testing with Excel! 📊✨
