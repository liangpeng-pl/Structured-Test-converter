"""
AI驱动的非标准用例转换器
将各种非标准格式的Excel/CSV测试用例转换为标准格式
"""
import pandas as pd
import yaml
import json
import re
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime

from .ai_config import AIConfig, PROMPTS, DEFAULT_CONFIG
from .ai_client import create_ai_client, AIClient


class AICaseConverter:
    """AI驱动的测试用例转换器"""
    
    # 标准列定义
    STANDARD_COLUMNS = [
        '用例ID', '用例名称', '前置条件', '步骤序号', 
        '操作ID', '目标元素ID', '数据引用', '预期结果ID', 
        '后置动作', '优先级'
    ]
    
    def __init__(self, config_dir: str = "config", ai_config: AIConfig = None):
        self.config_dir = Path(config_dir)
        self.ai_config = ai_config or DEFAULT_CONFIG
        self.ai_client = create_ai_client(self.ai_config)
        
        # 加载现有资产作为参考
        self.elements = self._load_yaml("elements.yaml")
        self.actions = self._load_yaml("actions.yaml")
        
        # 转换日志
        self.conversion_log = []
    
    def _load_yaml(self, filename: str) -> Dict[str, Any]:
        """加载YAML配置文件"""
        filepath = self.config_dir / filename
        if filepath.exists():
            with open(filepath, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f) or {}
        return {}
    
    def _get_available_actions(self) -> str:
        """获取可用操作列表"""
        actions = self.actions.get('actions', {})
        lines = []
        for action_id, action_data in actions.items():
            lines.append(f"- {action_id}: {action_data.get('desc', '')}")
        return '\n'.join(lines) if lines else "暂无预定义操作"
    
    def _get_available_elements(self) -> str:
        """获取可用元素列表"""
        pages = self.elements.get('pages', {})
        lines = []
        for page_name, page_data in pages.items():
            for elem_name, elem_data in page_data.get('elements', {}).items():
                semantic_id = elem_data.get('semantic_id', elem_name)
                lines.append(f"- {semantic_id}: {elem_data.get('business_name', '')}")
        return '\n'.join(lines) if lines else "暂无预定义元素"
    
    def analyze_source_format(self, file_path: str) -> Dict[str, Any]:
        """
        分析源文件格式，识别列映射关系
        
        Args:
            file_path: 源文件路径
            
        Returns:
            格式分析结果
        """
        file_ext = Path(file_path).suffix.lower()
        
        # 读取文件
        if file_ext == '.csv':
            df = pd.read_csv(file_path, nrows=20)  # 只读取前20行用于分析
        elif file_ext in ['.xlsx', '.xls']:
            df = pd.read_excel(file_path, nrows=20)
        else:
            return {"success": False, "error": f"不支持的文件格式: {file_ext}"}
        
        # 分析列结构
        columns = list(df.columns)
        sample_data = df.head(5).to_dict(orient='records')
        
        # 检测是否为标准格式
        missing_cols = [col for col in self.STANDARD_COLUMNS if col not in columns]
        is_standard = len(missing_cols) == 0
        
        # 尝试智能匹配列
        column_mapping = self._guess_column_mapping(columns)
        
        return {
            "success": True,
            "file_path": file_path,
            "file_type": file_ext,
            "columns": columns,
            "row_count": len(df),
            "sample_data": sample_data,
            "is_standard_format": is_standard,
            "missing_standard_columns": missing_cols,
            "suggested_mapping": column_mapping
        }
    
    def _guess_column_mapping(self, columns: List[str]) -> Dict[str, str]:
        """
        猜测列映射关系
        
        Args:
            columns: 源文件列名列表
            
        Returns:
            列映射字典 {标准列名: 源列名}
        """
        mapping = {}
        
        # 常见的列名变体
        column_patterns = {
            '用例ID': ['用例id', 'caseid', 'case_id', 'id', '编号', '用例编号', 'tc_id'],
            '用例名称': ['用例名', 'name', 'case_name', '名称', '测试用例名称', '用例标题', 'title'],
            '前置条件': ['前置', 'precondition', 'pre_condition', '前提条件', '预置条件'],
            '步骤序号': ['步骤号', 'step_no', 'step', '序号', '步骤', 'step_id'],
            '操作ID': ['操作', 'action', 'operation', '动作', '操作类型', 'action_id'],
            '目标元素ID': ['元素', 'element', '定位器', 'locator', '目标', 'target', 'element_id'],
            '数据引用': ['数据', 'data', 'input', '输入数据', '测试数据', 'data_ref'],
            '预期结果ID': ['预期结果', 'expected', 'expect', '期望结果', '预期', 'expected_result'],
            '后置动作': ['后置', 'cleanup', 'teardown', '清理', '后置条件'],
            '优先级': ['priority', 'level', '级别', '重要程度']
        }
        
        for standard_col, patterns in column_patterns.items():
            for col in columns:
                col_lower = col.lower().strip()
                if col_lower == standard_col.lower() or col_lower in patterns:
                    mapping[standard_col] = col
                    break
        
        return mapping
    
    def convert(self, input_path: str, output_path: str = None,
               column_mapping: Dict[str, str] = None,
               use_ai: bool = True) -> Dict[str, Any]:
        """
        转换非标准用例为标准格式
        
        Args:
            input_path: 输入文件路径
            output_path: 输出文件路径
            column_mapping: 自定义列映射
            use_ai: 是否使用AI辅助转换
            
        Returns:
            转换结果
        """
        # 分析源格式
        analysis = self.analyze_source_format(input_path)
        if not analysis['success']:
            return analysis
        
        # 如果已经是标准格式，直接复制
        if analysis['is_standard_format']:
            return self._copy_standard_file(input_path, output_path)
        
        # 确定列映射
        final_mapping = column_mapping or analysis['suggested_mapping']
        
        # 读取完整数据
        file_ext = Path(input_path).suffix.lower()
        if file_ext == '.csv':
            df = pd.read_csv(input_path)
        else:
            df = pd.read_excel(input_path)
        
        # 根据映射转换
        if use_ai and not self._can_direct_convert(final_mapping):
            # 使用AI辅助转换
            result = self._ai_convert(df, analysis, final_mapping)
        else:
            # 直接映射转换
            result = self._direct_convert(df, final_mapping)
        
        if not result['success']:
            return result
        
        # 保存结果
        if output_path is None:
            stem = Path(input_path).stem
            output_path = f"test_cases/{stem}_converted.xlsx"
        
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        converted_df = result['data']
        if output_path.endswith('.csv'):
            converted_df.to_csv(output_path, index=False, encoding='utf-8-sig')
        else:
            converted_df.to_excel(output_path, index=False, sheet_name='test_cases')
        
        # 记录日志
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "input_file": input_path,
            "output_file": output_path,
            "rows_converted": len(converted_df),
            "method": "ai" if use_ai else "direct",
            "issues": result.get('issues', [])
        }
        self.conversion_log.append(log_entry)
        
        return {
            "success": True,
            "input_file": input_path,
            "output_file": output_path,
            "rows_converted": len(converted_df),
            "issues": result.get('issues', []),
            "needs_review": len(result.get('issues', [])) > 0
        }
    
    def _can_direct_convert(self, mapping: Dict[str, str]) -> bool:
        """检查是否可以直接转换（不需要AI）"""
        required = ['用例ID', '用例名称', '步骤序号', '操作ID', '目标元素ID']
        return all(col in mapping for col in required)
    
    def _copy_standard_file(self, input_path: str, output_path: str) -> Dict[str, Any]:
        """复制标准格式文件"""
        import shutil
        if output_path:
            shutil.copy(input_path, output_path)
        return {
            "success": True,
            "message": "文件已是标准格式，无需转换",
            "input_file": input_path,
            "output_file": output_path
        }
    
    def _direct_convert(self, df: pd.DataFrame, 
                       mapping: Dict[str, str]) -> Dict[str, Any]:
        """直接映射转换"""
        issues = []
        converted_data = []
        
        for idx, row in df.iterrows():
            converted_row = {}
            
            for std_col in self.STANDARD_COLUMNS:
                if std_col in mapping and mapping[std_col] in df.columns:
                    value = row[mapping[std_col]]
                    converted_row[std_col] = value if pd.notna(value) else ''
                else:
                    converted_row[std_col] = ''
                    if std_col in ['用例ID', '用例名称', '步骤序号']:
                        issues.append(f"行 {idx+1}: 缺少必需字段 {std_col}")
            
            converted_data.append(converted_row)
        
        return {
            "success": True,
            "data": pd.DataFrame(converted_data),
            "issues": issues
        }
    
    def _ai_convert(self, df: pd.DataFrame, analysis: Dict, 
                   mapping: Dict[str, str]) -> Dict[str, Any]:
        """使用AI辅助转换"""
        issues = []
        converted_rows = []
        
        # 分批处理（每次最多10行）
        batch_size = 10
        total_rows = len(df)
        
        for start_idx in range(0, total_rows, batch_size):
            end_idx = min(start_idx + batch_size, total_rows)
            batch = df.iloc[start_idx:end_idx]
            
            # 构建AI提示
            batch_content = batch.to_csv(index=False)
            prompt = PROMPTS["case_convert"].format(
                original_content=batch_content,
                available_actions=self._get_available_actions(),
                available_elements=self._get_available_elements()
            )
            
            try:
                response = self.ai_client.complete(prompt)
                
                # 解析AI响应
                batch_result = self._parse_ai_response(response, start_idx)
                converted_rows.extend(batch_result['rows'])
                issues.extend(batch_result['issues'])
                
            except Exception as e:
                issues.append(f"行 {start_idx+1}-{end_idx}: AI转换失败 - {str(e)}")
                # 回退到直接映射
                direct_result = self._direct_convert(batch, mapping)
                converted_rows.extend(direct_result['data'].to_dict('records'))
        
        return {
            "success": True,
            "data": pd.DataFrame(converted_rows),
            "issues": issues
        }
    
    def _parse_ai_response(self, response: str, start_idx: int) -> Dict[str, Any]:
        """解析AI响应中的CSV数据"""
        rows = []
        issues = []
        
        # 尝试提取CSV内容
        lines = response.strip().split('\n')
        
        # 跳过可能的解释文本，找到CSV数据
        csv_start = 0
        for i, line in enumerate(lines):
            if '用例ID' in line or 'TC_' in line:
                csv_start = i
                break
        
        if csv_start > 0:
            lines = lines[csv_start:]
        
        # 解析CSV
        import io
        try:
            csv_content = '\n'.join(lines)
            temp_df = pd.read_csv(io.StringIO(csv_content))
            
            # 验证并补全列
            for col in self.STANDARD_COLUMNS:
                if col not in temp_df.columns:
                    temp_df[col] = ''
            
            rows = temp_df[self.STANDARD_COLUMNS].to_dict('records')
            
        except Exception as e:
            issues.append(f"解析AI响应失败 (行 {start_idx+1}起): {str(e)}")
        
        return {"rows": rows, "issues": issues}
    
    def understand_case(self, content: str) -> Dict[str, Any]:
        """
        理解用例内容，提取关键信息
        
        Args:
            content: 用例文本内容
            
        Returns:
            理解结果
        """
        prompt = PROMPTS["case_understand"].format(content=content)
        
        try:
            response = self.ai_client.complete(prompt)
            
            # 尝试解析JSON
            json_match = re.search(r'\{[\s\S]*\}', response)
            if json_match:
                result = json.loads(json_match.group())
                return {"success": True, "understanding": result}
            
            return {"success": True, "understanding": response}
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def get_conversion_log(self) -> List[Dict]:
        """获取转换日志"""
        return self.conversion_log
    
    def export_conversion_report(self, output_path: str = None) -> str:
        """导出转换报告"""
        if not output_path:
            output_path = f"output/conversion_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        report = {
            "generated_at": datetime.now().isoformat(),
            "total_conversions": len(self.conversion_log),
            "conversions": self.conversion_log
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        
        return output_path


# ==================== 命令行接口 ====================

def main():
    """命令行入口"""
    import argparse
    
    parser = argparse.ArgumentParser(description='AI用例转换器')
    subparsers = parser.add_subparsers(dest='command', help='可用命令')
    
    # analyze 命令
    analyze_parser = subparsers.add_parser('analyze', help='分析源文件格式')
    analyze_parser.add_argument('--input', required=True, help='输入文件路径')
    
    # convert 命令
    convert_parser = subparsers.add_parser('convert', help='转换用例格式')
    convert_parser.add_argument('--input', required=True, help='输入文件路径')
    convert_parser.add_argument('--output', help='输出文件路径')
    convert_parser.add_argument('--no-ai', action='store_true', help='不使用AI辅助')
    
    # understand 命令
    understand_parser = subparsers.add_parser('understand', help='理解用例内容')
    understand_parser.add_argument('--file', required=True, help='用例文件路径')
    
    args = parser.parse_args()
    
    converter = AICaseConverter()
    
    if args.command == 'analyze':
        result = converter.analyze_source_format(args.input)
        if result['success']:
            print(f"📊 文件分析结果: {args.input}")
            print(f"   文件类型: {result['file_type']}")
            print(f"   行数: {result['row_count']}")
            print(f"   列数: {len(result['columns'])}")
            print(f"   是否标准格式: {'是' if result['is_standard_format'] else '否'}")
            if result['missing_standard_columns']:
                print(f"   缺少的标准列: {', '.join(result['missing_standard_columns'])}")
            if result['suggested_mapping']:
                print(f"   建议的列映射:")
                for std, src in result['suggested_mapping'].items():
                    print(f"      {std} ← {src}")
        else:
            print(f"❌ 分析失败: {result.get('error')}")
    
    elif args.command == 'convert':
        print(f"🔄 开始转换: {args.input}")
        result = converter.convert(
            input_path=args.input,
            output_path=args.output,
            use_ai=not args.no_ai
        )
        if result['success']:
            print(f"✅ 转换完成!")
            print(f"   输出文件: {result['output_file']}")
            print(f"   转换行数: {result['rows_converted']}")
            if result.get('needs_review'):
                print(f"   ⚠️ 需要人工审核，发现 {len(result['issues'])} 个问题")
                for issue in result['issues'][:5]:
                    print(f"      - {issue}")
        else:
            print(f"❌ 转换失败: {result.get('error')}")
    
    elif args.command == 'understand':
        with open(args.file, 'r', encoding='utf-8') as f:
            content = f.read()
        result = converter.understand_case(content)
        if result['success']:
            print("📖 用例理解结果:")
            print(json.dumps(result['understanding'], ensure_ascii=False, indent=2))
        else:
            print(f"❌ 理解失败: {result.get('error')}")
    
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
