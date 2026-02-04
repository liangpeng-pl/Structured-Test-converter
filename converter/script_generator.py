import pandas as pd
from pathlib import Path
from datetime import datetime
from jinja2 import Environment, FileSystemLoader
from .asset_loader import AssetLoader

class ScriptGenerator:
    """将结构化用例转换为Playwright脚本"""
    
    def __init__(self, asset_loader: AssetLoader):
        self.asset_loader = asset_loader
        # 修复模板路径，使其相对于项目根目录
        template_dir = Path(__file__).parent.parent / 'templates'
        self.env = Environment(loader=FileSystemLoader(str(template_dir)))
    
    def _load_test_cases(self, file_path: str) -> pd.DataFrame:
        """加载测试用例文件（支持CSV和Excel）"""
        file_ext = Path(file_path).suffix.lower()
        
        if file_ext == '.csv':
            return pd.read_csv(file_path)
        elif file_ext in ['.xlsx', '.xls']:
            # 尝试读取第一个sheet，或名为'test_cases'的sheet
            try:
                return pd.read_excel(file_path, sheet_name=0)
            except Exception as e:
                # 如果有名为'test_cases'的sheet，尝试读取它
                try:
                    return pd.read_excel(file_path, sheet_name='test_cases')
                except:
                    raise Exception(f"Excel文件读取失败: {str(e)}")
        else:
            raise ValueError(f"不支持的文件格式: {file_ext}")
    
    def generate(self, file_path: str, output_path: str):
        # 1. 加载测试用例（支持CSV和Excel）
        print(f"📖 正在读取测试用例...")
        df = self._load_test_cases(file_path)
        
        # 2. 按用例ID分组构建测试结构
        test_cases = {}
        for _, row in df.iterrows():
            case_id = row['用例ID']
            if case_id not in test_cases:
                test_cases[case_id] = {
                    'name': row['用例名称'],
                    'precondition': row['前置条件'],
                    'priority': row.get('优先级', 'medium'),
                    'steps': [],
                    'assertions': []
                }
            
            # 处理操作步骤
            if pd.notna(row['操作ID']):
                try:
                    action = self.asset_loader.get_action_template(row['操作ID'])
                    
                    # 获取定位器（某些操作可能不需要）
                    if pd.notna(row['目标元素ID']) and str(row['目标元素ID']).strip():
                        # 特殊处理：如果目标元素ID看起来像URL引用
                        if '.url' in str(row['目标元素ID']):
                            locator = self.asset_loader.resolve_data_ref(row['目标元素ID'])
                        else:
                            locator = self.asset_loader.get_element_locator(row['目标元素ID'])
                    else:
                        locator = ""
                    
                    value = self.asset_loader.resolve_data_ref(row['数据引用']) if pd.notna(row['数据引用']) else ""
                    
                    # 特殊处理：对于navigate.to操作，如果数据引用是URL，直接使用
                    if row['操作ID'] == 'navigate.to' and value and ('http://' in value or 'https://' in value):
                        url = value
                    else:
                        url = locator if locator and ('http://' in locator or 'https://' in locator) else value
                    
                    # 渲染代码模板
                    code = action['code_template']
                    code = code.replace("{{locator}}", locator)
                    code = code.replace("{{url}}", url)
                    code = code.replace("{{value}}", value)
                    code = code.replace("{{key}}", "Enter")  # 默认Enter键
                    code = code.replace("{{expected}}", self.asset_loader.resolve_data_ref(row['预期结果ID']) if pd.notna(row['预期结果ID']) else "")
                    # 处理timeout：优先使用数据引用中的数字，否则默认3000
                    timeout_val = "3000"
                    if pd.notna(row.get('数据引用')) and str(row.get('数据引用')).isdigit():
                        timeout_val = str(row.get('数据引用'))
                    code = code.replace("{{timeout}}", timeout_val)
                    code = code.replace("{{count}}", value if value and value.isdigit() else "1")
                    
                    test_cases[case_id]['steps'].append({
                        'desc': f"{action['desc']} → {row.get('目标元素ID', '')}",
                        'code': code
                    })
                except Exception as e:
                    print(f"⚠️ 步骤解析警告 [{case_id} Step{row['步骤序号']}]: {str(e)}")
            
            # 处理独立断言行（预期结果ID在"目标元素ID"列）
            if pd.notna(row['预期结果ID']) and pd.isna(row['操作ID']):
                try:
                    elem_id = row['目标元素ID']
                    expected_val = self.asset_loader.resolve_data_ref(row['预期结果ID'])
                    locator = self.asset_loader.get_element_locator(elem_id)
                    
                    # 使用assert.text模板
                    assert_code = "expect(page.locator('{{locator}}')).to_have_text('{{expected}}')"
                    assert_code = assert_code.replace("{{locator}}", locator).replace("{{expected}}", expected_val)
                    
                    test_cases[case_id]['assertions'].append({
                        'desc': f"验证 {elem_id} 文本 = {expected_val}",
                        'code': assert_code
                    })
                except Exception as e:
                    print(f"⚠️ 断言解析警告 [{case_id}]: {str(e)}")
        
        # 3. 渲染模板
        template = self.env.get_template('playwright_template.j2')
        script = template.render(
            test_cases=test_cases,
            source_file=file_path,
            generation_time=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        )
        
        # 4. 保存脚本
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(script)
        
        print(f"\n✅ 脚本生成成功!")
        print(f"   输出路径: {output_path}")
        print(f"   用例数量: {len(test_cases)}")
        print(f"   步骤总数: {sum(len(c['steps']) for c in test_cases.values())}")
        return output_path
    
    def generate_from_csv(self, csv_path: str, output_path: str):
        """从CSV文件生成Playwright脚本 (向后兼容方法)"""
        return self.generate(csv_path, output_path)