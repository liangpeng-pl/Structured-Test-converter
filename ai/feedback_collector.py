"""
人工反馈收集器
收集人工审核结果，用于AI模型持续优化
"""
import json
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime
from dataclasses import dataclass, asdict
from enum import Enum


class FeedbackType(Enum):
    """反馈类型"""
    APPROVED = "approved"           # 通过
    REJECTED = "rejected"           # 拒绝
    CORRECTED = "corrected"         # 修正
    SUGGESTION = "suggestion"       # 建议


@dataclass
class FeedbackItem:
    """反馈项"""
    id: str
    feedback_type: FeedbackType
    category: str                   # 分类: element/action/case
    original_content: Any           # 原始内容
    ai_generated_content: Any       # AI生成内容
    human_corrected_content: Any    # 人工修正内容
    reviewer: str                   # 审核人
    comment: str                    # 审核备注
    timestamp: str                  # 时间戳
    tags: List[str]                 # 标签（用于分类学习）


class FeedbackCollector:
    """人工反馈收集器"""
    
    def __init__(self, storage_dir: str = "feedback"):
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        
        self.feedback_items: List[FeedbackItem] = []
        self._load_existing_feedback()
    
    def _load_existing_feedback(self):
        """加载现有反馈数据"""
        feedback_file = self.storage_dir / "feedback_history.json"
        if feedback_file.exists():
            with open(feedback_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                for item in data.get('items', []):
                    item['feedback_type'] = FeedbackType(item['feedback_type'])
                    self.feedback_items.append(FeedbackItem(**item))
    
    def _save_feedback(self):
        """保存反馈数据"""
        feedback_file = self.storage_dir / "feedback_history.json"
        
        data = {
            "last_updated": datetime.now().isoformat(),
            "total_items": len(self.feedback_items),
            "items": []
        }
        
        for item in self.feedback_items:
            item_dict = asdict(item)
            item_dict['feedback_type'] = item.feedback_type.value
            data['items'].append(item_dict)
        
        with open(feedback_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def _generate_id(self) -> str:
        """生成唯一ID"""
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S%f')
        return f"FB_{timestamp}"
    
    def collect_element_feedback(self, original_desc: str, ai_element: Dict,
                                human_element: Dict = None, 
                                approved: bool = True,
                                reviewer: str = "anonymous",
                                comment: str = "",
                                tags: List[str] = None) -> str:
        """
        收集元素生成反馈
        
        Args:
            original_desc: 原始描述
            ai_element: AI生成的元素配置
            human_element: 人工修正后的元素配置
            approved: 是否通过
            reviewer: 审核人
            comment: 备注
            tags: 标签
            
        Returns:
            反馈ID
        """
        feedback_type = FeedbackType.APPROVED if approved else FeedbackType.CORRECTED
        if human_element and human_element != ai_element:
            feedback_type = FeedbackType.CORRECTED
        
        item = FeedbackItem(
            id=self._generate_id(),
            feedback_type=feedback_type,
            category="element",
            original_content=original_desc,
            ai_generated_content=ai_element,
            human_corrected_content=human_element or ai_element,
            reviewer=reviewer,
            comment=comment,
            timestamp=datetime.now().isoformat(),
            tags=tags or []
        )
        
        self.feedback_items.append(item)
        self._save_feedback()
        
        return item.id
    
    def collect_action_feedback(self, original_desc: str, ai_action: Dict,
                               human_action: Dict = None,
                               approved: bool = True,
                               reviewer: str = "anonymous",
                               comment: str = "",
                               tags: List[str] = None) -> str:
        """
        收集操作生成反馈
        
        Args:
            original_desc: 原始描述
            ai_action: AI生成的操作配置
            human_action: 人工修正后的操作配置
            approved: 是否通过
            reviewer: 审核人
            comment: 备注
            tags: 标签
            
        Returns:
            反馈ID
        """
        feedback_type = FeedbackType.APPROVED if approved else FeedbackType.CORRECTED
        if human_action and human_action != ai_action:
            feedback_type = FeedbackType.CORRECTED
        
        item = FeedbackItem(
            id=self._generate_id(),
            feedback_type=feedback_type,
            category="action",
            original_content=original_desc,
            ai_generated_content=ai_action,
            human_corrected_content=human_action or ai_action,
            reviewer=reviewer,
            comment=comment,
            timestamp=datetime.now().isoformat(),
            tags=tags or []
        )
        
        self.feedback_items.append(item)
        self._save_feedback()
        
        return item.id
    
    def collect_case_feedback(self, original_case: Dict, ai_case: Dict,
                             human_case: Dict = None,
                             approved: bool = True,
                             reviewer: str = "anonymous",
                             comment: str = "",
                             tags: List[str] = None) -> str:
        """
        收集用例转换反馈
        
        Args:
            original_case: 原始用例
            ai_case: AI转换后的用例
            human_case: 人工修正后的用例
            approved: 是否通过
            reviewer: 审核人
            comment: 备注
            tags: 标签
            
        Returns:
            反馈ID
        """
        feedback_type = FeedbackType.APPROVED if approved else FeedbackType.CORRECTED
        if human_case and human_case != ai_case:
            feedback_type = FeedbackType.CORRECTED
        
        item = FeedbackItem(
            id=self._generate_id(),
            feedback_type=feedback_type,
            category="case",
            original_content=original_case,
            ai_generated_content=ai_case,
            human_corrected_content=human_case or ai_case,
            reviewer=reviewer,
            comment=comment,
            timestamp=datetime.now().isoformat(),
            tags=tags or []
        )
        
        self.feedback_items.append(item)
        self._save_feedback()
        
        return item.id
    
    def add_suggestion(self, category: str, suggestion: str,
                      reviewer: str = "anonymous",
                      tags: List[str] = None) -> str:
        """
        添加改进建议
        
        Args:
            category: 分类
            suggestion: 建议内容
            reviewer: 提出人
            tags: 标签
            
        Returns:
            反馈ID
        """
        item = FeedbackItem(
            id=self._generate_id(),
            feedback_type=FeedbackType.SUGGESTION,
            category=category,
            original_content=None,
            ai_generated_content=None,
            human_corrected_content=suggestion,
            reviewer=reviewer,
            comment=suggestion,
            timestamp=datetime.now().isoformat(),
            tags=tags or []
        )
        
        self.feedback_items.append(item)
        self._save_feedback()
        
        return item.id
    
    def get_feedback_by_category(self, category: str) -> List[FeedbackItem]:
        """获取指定分类的反馈"""
        return [item for item in self.feedback_items if item.category == category]
    
    def get_corrections(self, category: str = None) -> List[FeedbackItem]:
        """获取所有修正项（用于训练）"""
        items = self.feedback_items
        if category:
            items = [item for item in items if item.category == category]
        return [item for item in items if item.feedback_type == FeedbackType.CORRECTED]
    
    def get_statistics(self) -> Dict[str, Any]:
        """获取反馈统计"""
        stats = {
            "total": len(self.feedback_items),
            "by_type": {},
            "by_category": {},
            "approval_rate": 0,
            "correction_rate": 0
        }
        
        for fb_type in FeedbackType:
            count = len([i for i in self.feedback_items if i.feedback_type == fb_type])
            stats['by_type'][fb_type.value] = count
        
        categories = set(item.category for item in self.feedback_items)
        for cat in categories:
            count = len([i for i in self.feedback_items if i.category == cat])
            stats['by_category'][cat] = count
        
        if stats['total'] > 0:
            approved = stats['by_type'].get('approved', 0)
            corrected = stats['by_type'].get('corrected', 0)
            stats['approval_rate'] = approved / stats['total']
            stats['correction_rate'] = corrected / stats['total']
        
        return stats
    
    def export_training_data(self, output_path: str = None,
                            category: str = None) -> str:
        """
        导出训练数据（用于AI微调）
        
        Args:
            output_path: 输出路径
            category: 筛选分类
            
        Returns:
            输出文件路径
        """
        if not output_path:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            output_path = self.storage_dir / f"training_data_{timestamp}.jsonl"
        
        items = self.feedback_items
        if category:
            items = [i for i in items if i.category == category]
        
        # 只导出有修正的数据
        corrections = [i for i in items if i.feedback_type == FeedbackType.CORRECTED]
        
        training_data = []
        for item in corrections:
            training_data.append({
                "input": str(item.original_content),
                "expected_output": str(item.human_corrected_content),
                "ai_output": str(item.ai_generated_content),
                "category": item.category,
                "tags": item.tags
            })
        
        with open(output_path, 'w', encoding='utf-8') as f:
            for data in training_data:
                f.write(json.dumps(data, ensure_ascii=False) + '\n')
        
        return str(output_path)
    
    def import_from_diff_report(self, diff_report_path: str,
                               reviewer: str = "anonymous") -> int:
        """
        从对比报告导入反馈
        
        Args:
            diff_report_path: 对比报告路径
            reviewer: 审核人
            
        Returns:
            导入的反馈数量
        """
        with open(diff_report_path, 'r', encoding='utf-8') as f:
            report = json.load(f)
        
        count = 0
        for item in report.get('items', []):
            if item.get('needs_review') is False:  # 已审核的项
                feedback_id = self.collect_case_feedback(
                    original_case=item.get('original_value'),
                    ai_case=item.get('converted_value'),
                    human_case=item.get('converted_value'),  # 如果通过则相同
                    approved='通过' in item.get('comment', ''),
                    reviewer=reviewer,
                    comment=item.get('comment', ''),
                    tags=[item.get('field', ''), item.get('diff_type', '')]
                )
                count += 1
        
        return count


# ==================== 命令行接口 ====================

def main():
    """命令行入口"""
    import argparse
    
    parser = argparse.ArgumentParser(description='人工反馈收集器')
    subparsers = parser.add_subparsers(dest='command', help='可用命令')
    
    # stats 命令
    subparsers.add_parser('stats', help='显示反馈统计')
    
    # export 命令
    export_parser = subparsers.add_parser('export', help='导出训练数据')
    export_parser.add_argument('--output', help='输出路径')
    export_parser.add_argument('--category', help='筛选分类')
    
    # import 命令
    import_parser = subparsers.add_parser('import', help='从对比报告导入反馈')
    import_parser.add_argument('--report', required=True, help='对比报告路径')
    import_parser.add_argument('--reviewer', default='anonymous', help='审核人')
    
    # collect 命令
    collect_parser = subparsers.add_parser('collect', help='交互式收集反馈')
    collect_parser.add_argument('--diff', required=True, help='对比报告路径')
    
    args = parser.parse_args()
    
    collector = FeedbackCollector()
    
    if args.command == 'stats':
        stats = collector.get_statistics()
        print("📊 反馈统计:")
        print(f"   总数: {stats['total']}")
        print(f"   通过率: {stats['approval_rate']:.1%}")
        print(f"   修正率: {stats['correction_rate']:.1%}")
        print(f"\n   按类型:")
        for fb_type, count in stats['by_type'].items():
            print(f"      {fb_type}: {count}")
        print(f"\n   按分类:")
        for cat, count in stats['by_category'].items():
            print(f"      {cat}: {count}")
    
    elif args.command == 'export':
        output_path = collector.export_training_data(
            output_path=args.output,
            category=args.category
        )
        print(f"✅ 训练数据已导出: {output_path}")
        corrections = collector.get_corrections(args.category)
        print(f"   导出样本数: {len(corrections)}")
    
    elif args.command == 'import':
        count = collector.import_from_diff_report(
            diff_report_path=args.report,
            reviewer=args.reviewer
        )
        print(f"✅ 已导入 {count} 条反馈")
    
    elif args.command == 'collect':
        print("🔄 交互式反馈收集模式")
        print("   请在Web界面或其他工具中完成审核后，使用 import 命令导入")
    
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
