"""
测试用例对比校验器
对比原始用例与转换后用例的差异
"""
import pandas as pd
import json
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
from dataclasses import dataclass, asdict
from enum import Enum


class DiffType(Enum):
    """差异类型"""
    ADDED = "added"          # 新增
    REMOVED = "removed"      # 删除
    MODIFIED = "modified"    # 修改
    MATCHED = "matched"      # 匹配


@dataclass
class DiffItem:
    """差异项"""
    row_index: int
    field: str
    diff_type: DiffType
    original_value: Any
    converted_value: Any
    confidence: float = 1.0   # 置信度
    needs_review: bool = False
    comment: str = ""


class CaseDiffChecker:
    """测试用例对比校验器"""
    
    # 关键字段（用于匹配用例）
    KEY_FIELDS = ['用例ID', '步骤序号']
    
    # 必须检查的字段
    CHECK_FIELDS = ['用例名称', '操作ID', '目标元素ID', '数据引用', '预期结果ID', '优先级']
    
    def __init__(self):
        self.diff_results = []
    
    def _load_file(self, file_path: str) -> pd.DataFrame:
        """加载文件"""
        file_ext = Path(file_path).suffix.lower()
        if file_ext == '.csv':
            return pd.read_csv(file_path)
        elif file_ext in ['.xlsx', '.xls']:
            return pd.read_excel(file_path)
        else:
            raise ValueError(f"不支持的文件格式: {file_ext}")
    
    def compare(self, original_path: str, converted_path: str) -> Dict[str, Any]:
        """
        对比原始文件和转换后文件
        
        Args:
            original_path: 原始文件路径
            converted_path: 转换后文件路径
            
        Returns:
            对比结果
        """
        # 加载文件
        try:
            original_df = self._load_file(original_path)
            converted_df = self._load_file(converted_path)
        except Exception as e:
            return {"success": False, "error": f"文件加载失败: {str(e)}"}
        
        diff_items = []
        summary = {
            "total_original_rows": len(original_df),
            "total_converted_rows": len(converted_df),
            "matched": 0,
            "modified": 0,
            "added": 0,
            "removed": 0,
            "needs_review": 0
        }
        
        # 创建索引映射
        original_index = self._create_index(original_df)
        converted_index = self._create_index(converted_df)
        
        # 检查每一行
        all_keys = set(original_index.keys()) | set(converted_index.keys())
        
        for key in all_keys:
            orig_idx = original_index.get(key)
            conv_idx = converted_index.get(key)
            
            if orig_idx is None:
                # 新增的行
                summary['added'] += 1
                diff_items.append(DiffItem(
                    row_index=conv_idx,
                    field='*',
                    diff_type=DiffType.ADDED,
                    original_value=None,
                    converted_value=converted_df.iloc[conv_idx].to_dict(),
                    needs_review=True,
                    comment="转换后新增的用例/步骤"
                ))
            elif conv_idx is None:
                # 删除的行
                summary['removed'] += 1
                diff_items.append(DiffItem(
                    row_index=orig_idx,
                    field='*',
                    diff_type=DiffType.REMOVED,
                    original_value=original_df.iloc[orig_idx].to_dict(),
                    converted_value=None,
                    needs_review=True,
                    comment="转换后缺失的用例/步骤"
                ))
            else:
                # 对比字段差异
                orig_row = original_df.iloc[orig_idx]
                conv_row = converted_df.iloc[conv_idx]
                
                row_has_diff = False
                for field in self.CHECK_FIELDS:
                    orig_val = orig_row.get(field, '')
                    conv_val = conv_row.get(field, '')
                    
                    # 处理NaN
                    if pd.isna(orig_val):
                        orig_val = ''
                    if pd.isna(conv_val):
                        conv_val = ''
                    
                    # 转换为字符串比较
                    orig_str = str(orig_val).strip()
                    conv_str = str(conv_val).strip()
                    
                    if orig_str != conv_str:
                        row_has_diff = True
                        diff_items.append(DiffItem(
                            row_index=orig_idx,
                            field=field,
                            diff_type=DiffType.MODIFIED,
                            original_value=orig_str,
                            converted_value=conv_str,
                            confidence=self._calculate_similarity(orig_str, conv_str),
                            needs_review=True,
                            comment=f"字段 {field} 发生变化"
                        ))
                
                if row_has_diff:
                    summary['modified'] += 1
                else:
                    summary['matched'] += 1
        
        # 统计需要审核的数量
        summary['needs_review'] = len([d for d in diff_items if d.needs_review])
        
        # 保存结果
        self.diff_results = diff_items
        
        return {
            "success": True,
            "original_file": original_path,
            "converted_file": converted_path,
            "summary": summary,
            "diff_items": [asdict(item) for item in diff_items],
            "diff_count": len(diff_items)
        }
    
    def _create_index(self, df: pd.DataFrame) -> Dict[str, int]:
        """创建行索引（基于关键字段）"""
        index = {}
        for idx, row in df.iterrows():
            key_parts = []
            for field in self.KEY_FIELDS:
                val = row.get(field, '')
                if pd.isna(val):
                    val = ''
                key_parts.append(str(val))
            key = '|'.join(key_parts)
            index[key] = idx
        return index
    
    def _calculate_similarity(self, str1: str, str2: str) -> float:
        """计算字符串相似度（简单实现）"""
        if not str1 and not str2:
            return 1.0
        if not str1 or not str2:
            return 0.0
        
        # 使用Jaccard相似度
        set1 = set(str1.lower())
        set2 = set(str2.lower())
        
        intersection = len(set1 & set2)
        union = len(set1 | set2)
        
        return intersection / union if union > 0 else 0.0
    
    def get_review_items(self) -> List[DiffItem]:
        """获取需要人工审核的项"""
        return [item for item in self.diff_results if item.needs_review]
    
    def mark_reviewed(self, row_index: int, field: str, 
                     approved: bool, comment: str = "") -> bool:
        """
        标记某项已审核
        
        Args:
            row_index: 行索引
            field: 字段名
            approved: 是否通过
            comment: 审核备注
            
        Returns:
            是否标记成功
        """
        for item in self.diff_results:
            if item.row_index == row_index and item.field == field:
                item.needs_review = False
                item.comment = f"[{'✓ 通过' if approved else '✗ 拒绝'}] {comment}"
                return True
        return False
    
    def export_report(self, output_path: str = None, 
                     format: str = 'json') -> str:
        """
        导出对比报告
        
        Args:
            output_path: 输出路径
            format: 输出格式 (json/html/excel)
            
        Returns:
            输出文件路径
        """
        if not output_path:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            output_path = f"output/diff_report_{timestamp}.{format}"
        
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        if format == 'json':
            self._export_json(output_path)
        elif format == 'html':
            self._export_html(output_path)
        elif format == 'excel':
            self._export_excel(output_path)
        else:
            raise ValueError(f"不支持的导出格式: {format}")
        
        return output_path
    
    def _export_json(self, output_path: str):
        """导出JSON报告"""
        report = {
            "generated_at": datetime.now().isoformat(),
            "total_diff_items": len(self.diff_results),
            "needs_review": len(self.get_review_items()),
            "items": [asdict(item) for item in self.diff_results]
        }
        
        # 处理枚举类型
        for item in report['items']:
            item['diff_type'] = item['diff_type'].value if hasattr(item['diff_type'], 'value') else item['diff_type']
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2, default=str)
    
    def _export_html(self, output_path: str):
        """导出HTML报告"""
        html_template = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>用例对比报告</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; }}
        h1 {{ color: #333; }}
        .summary {{ background: #f5f5f5; padding: 15px; margin: 20px 0; border-radius: 5px; }}
        table {{ border-collapse: collapse; width: 100%; margin-top: 20px; }}
        th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
        th {{ background-color: #4CAF50; color: white; }}
        tr:nth-child(even) {{ background-color: #f2f2f2; }}
        .added {{ background-color: #d4edda; }}
        .removed {{ background-color: #f8d7da; }}
        .modified {{ background-color: #fff3cd; }}
        .needs-review {{ font-weight: bold; color: #856404; }}
    </style>
</head>
<body>
    <h1>🔍 用例对比报告</h1>
    <div class="summary">
        <p><strong>生成时间：</strong>{timestamp}</p>
        <p><strong>差异项总数：</strong>{total_diff}</p>
        <p><strong>需要审核：</strong>{needs_review}</p>
    </div>
    <table>
        <tr>
            <th>行号</th>
            <th>字段</th>
            <th>类型</th>
            <th>原始值</th>
            <th>转换值</th>
            <th>置信度</th>
            <th>状态</th>
            <th>备注</th>
        </tr>
        {rows}
    </table>
</body>
</html>
        """
        
        rows_html = []
        for item in self.diff_results:
            diff_class = item.diff_type.value if hasattr(item.diff_type, 'value') else str(item.diff_type)
            review_class = 'needs-review' if item.needs_review else ''
            
            rows_html.append(f"""
        <tr class="{diff_class}">
            <td>{item.row_index}</td>
            <td>{item.field}</td>
            <td>{diff_class}</td>
            <td>{item.original_value or '-'}</td>
            <td>{item.converted_value or '-'}</td>
            <td>{item.confidence:.2f}</td>
            <td class="{review_class}">{'⚠️ 待审核' if item.needs_review else '✓ 已审核'}</td>
            <td>{item.comment}</td>
        </tr>
            """)
        
        html_content = html_template.format(
            timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            total_diff=len(self.diff_results),
            needs_review=len(self.get_review_items()),
            rows='\n'.join(rows_html)
        )
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
    
    def _export_excel(self, output_path: str):
        """导出Excel报告"""
        data = []
        for item in self.diff_results:
            data.append({
                '行号': item.row_index,
                '字段': item.field,
                '差异类型': item.diff_type.value if hasattr(item.diff_type, 'value') else str(item.diff_type),
                '原始值': str(item.original_value) if item.original_value else '',
                '转换值': str(item.converted_value) if item.converted_value else '',
                '置信度': item.confidence,
                '需要审核': '是' if item.needs_review else '否',
                '备注': item.comment
            })
        
        df = pd.DataFrame(data)
        df.to_excel(output_path, index=False, sheet_name='差异报告')


# ==================== 命令行接口 ====================

def main():
    """命令行入口"""
    import argparse
    
    parser = argparse.ArgumentParser(description='用例对比校验器')
    subparsers = parser.add_subparsers(dest='command', help='可用命令')
    
    # diff 命令
    diff_parser = subparsers.add_parser('diff', help='对比两个用例文件')
    diff_parser.add_argument('--original', required=True, help='原始文件路径')
    diff_parser.add_argument('--converted', required=True, help='转换后文件路径')
    diff_parser.add_argument('--output', help='报告输出路径')
    diff_parser.add_argument('--format', choices=['json', 'html', 'excel'], 
                            default='html', help='报告格式')
    
    args = parser.parse_args()
    
    checker = CaseDiffChecker()
    
    if args.command == 'diff':
        print(f"🔍 开始对比...")
        print(f"   原始文件: {args.original}")
        print(f"   转换文件: {args.converted}")
        
        result = checker.compare(args.original, args.converted)
        
        if result['success']:
            summary = result['summary']
            print(f"\n📊 对比结果:")
            print(f"   原始行数: {summary['total_original_rows']}")
            print(f"   转换行数: {summary['total_converted_rows']}")
            print(f"   完全匹配: {summary['matched']}")
            print(f"   有修改: {summary['modified']}")
            print(f"   新增: {summary['added']}")
            print(f"   删除: {summary['removed']}")
            print(f"   需要审核: {summary['needs_review']}")
            
            if args.output or result['diff_count'] > 0:
                report_path = checker.export_report(args.output, args.format)
                print(f"\n📄 报告已生成: {report_path}")
        else:
            print(f"❌ 对比失败: {result.get('error')}")
    
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
