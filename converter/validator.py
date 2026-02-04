"""
测试用例验证器 - 确保结构化数据的完整性和正确性
"""
import pandas as pd
from pathlib import Path
from typing import Dict, List, Any, Tuple
import yaml


class Validator:
    """结构化测试用例验证器"""
    
    def __init__(self, config_dir: str = "config"):
        self.config_dir = Path(config_dir)
        self.errors = []
        self.warnings = []
    
    def validate_test_file(self, file_path: str) -> Tuple[bool, List[str]]:
        """验证测试文件结构（支持CSV和Excel）"""
        required_columns = [
            '用例ID', '用例名称', '前置条件', '步骤序号',
            '操作ID', '目标元素ID', '数据引用', '预期结果ID'
        ]
        
        try:
            # 根据文件扩展名读取
            file_ext = Path(file_path).suffix.lower()
            if file_ext == '.csv':
                df = pd.read_csv(file_path)
            elif file_ext in ['.xlsx', '.xls']:
                df = pd.read_excel(file_path, sheet_name=0)
            else:
                self.errors.append(f"不支持的文件格式: {file_ext}")
                return False, self.errors
            
            missing_cols = [col for col in required_columns if col not in df.columns]
            
            if missing_cols:
                self.errors.append(f"文件缺少必需列: {', '.join(missing_cols)}")
                return False, self.errors
            
            # 检查用例ID格式
            if df['用例ID'].isna().any():
                self.errors.append("发现空的用例ID")
            
            # 检查步骤序号连续性
            for case_id in df['用例ID'].unique():
                case_steps = df[df['用例ID'] == case_id]['步骤序号']
                expected_seq = list(range(1, len(case_steps) + 1))
                if list(case_steps) != expected_seq:
                    self.warnings.append(f"用例 {case_id} 步骤序号不连续")
            
            return len(self.errors) == 0, self.errors
            
        except FileNotFoundError:
            self.errors.append(f"文件不存在: {file_path}")
            return False, self.errors
        except Exception as e:
            self.errors.append(f"文件读取错误: {str(e)}")
            return False, self.errors
    
    def validate_csv_structure(self, csv_path: str) -> Tuple[bool, List[str]]:
        """验证CSV文件结构（兼容性方法，建议使用validate_test_file）"""
        return self.validate_test_file(csv_path)
    
    def validate_yaml_config(self, yaml_file: str) -> Tuple[bool, List[str]]:
        """验证YAML配置文件"""
        filepath = self.config_dir / yaml_file
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f)
            
            if not data:
                self.errors.append(f"{yaml_file} 为空")
                return False, self.errors
            
            # 特定文件验证
            if yaml_file == "elements.yaml":
                if 'pages' not in data:
                    self.errors.append("elements.yaml 缺少 'pages' 根节点")
                else:
                    for page_name, page_data in data['pages'].items():
                        if 'elements' not in page_data:
                            self.warnings.append(f"页面 {page_name} 没有定义元素")
            
            elif yaml_file == "actions.yaml":
                if 'actions' not in data:
                    self.errors.append("actions.yaml 缺少 'actions' 根节点")
                else:
                    for action_id, action_data in data['actions'].items():
                        required_keys = ['desc', 'code_template']
                        missing = [k for k in required_keys if k not in action_data]
                        if missing:
                            self.errors.append(f"操作 {action_id} 缺少: {', '.join(missing)}")
            
            elif yaml_file == "test_data.yaml":
                if 'users' not in data:
                    self.warnings.append("test_data.yaml 没有定义用户数据")
            
            return len(self.errors) == 0, self.errors
            
        except FileNotFoundError:
            self.errors.append(f"配置文件不存在: {filepath}")
            return False, self.errors
        except yaml.YAMLError as e:
            self.errors.append(f"YAML语法错误 ({yaml_file}): {str(e)}")
            return False, self.errors
        except Exception as e:
            self.errors.append(f"配置验证错误 ({yaml_file}): {str(e)}")
            return False, self.errors
    
    def validate_all(self, csv_path: str = "test_cases/login_test_cases.csv") -> bool:
        """执行完整验证流程"""
        print("🔍 开始验证结构化资产...")
        
        self.errors = []
        self.warnings = []
        
        # 验证YAML配置
        yaml_files = ["elements.yaml", "actions.yaml", "test_data.yaml"]
        for yaml_file in yaml_files:
            is_valid, errors = self.validate_yaml_config(yaml_file)
            if not is_valid:
                print(f"❌ {yaml_file} 验证失败")
        
        # 验证CSV
        is_valid, errors = self.validate_csv_structure(csv_path)
        if not is_valid:
            print(f"❌ {csv_path} 验证失败")
        
        # 输出结果
        if self.errors:
            print(f"\n❌ 发现 {len(self.errors)} 个错误:")
            for err in self.errors:
                print(f"  - {err}")
        
        if self.warnings:
            print(f"\n⚠️  发现 {len(self.warnings)} 个警告:")
            for warn in self.warnings:
                print(f"  - {warn}")
        
        if not self.errors:
            print("\n✅ 验证通过! 所有资产结构完整")
            return True
        else:
            return False
    
    def get_report(self) -> Dict[str, Any]:
        """获取验证报告"""
        return {
            'errors': self.errors,
            'warnings': self.warnings,
            'is_valid': len(self.errors) == 0
        }


if __name__ == "__main__":
    # 命令行验证工具
    import sys
    
    validator = Validator()
    csv_path = sys.argv[1] if len(sys.argv) > 1 else "test_cases/login_test_cases.csv"
    
    if validator.validate_all(csv_path):
        sys.exit(0)
    else:
        sys.exit(1)
