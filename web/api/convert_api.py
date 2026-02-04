"""
转换功能API
提供Excel转换、对比等功能
"""
import json
import pandas as pd
from pathlib import Path
from typing import List, Optional, Dict, Any
from datetime import datetime
from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from fastapi.responses import FileResponse
from pydantic import BaseModel

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

# 尝试导入AI功能，如果失败则使用简化版本
try:
    from ai.ai_case_converter import AICaseConverter
    from ai.case_diff_checker import CaseDiffChecker
    AI_AVAILABLE = True
except ImportError as e:
    print(f"⚠️ AI功能不可用: {e}")
    AI_AVAILABLE = False

router = APIRouter()

# 项目根目录
ROOT_DIR = Path(__file__).parent.parent.parent
CONFIG_DIR = ROOT_DIR / "config"
OUTPUT_DIR = ROOT_DIR / "output"
TEMP_DIR = ROOT_DIR / "temp"

# 确保目录存在
OUTPUT_DIR.mkdir(exist_ok=True)
TEMP_DIR.mkdir(exist_ok=True)

def clean_nan_values(obj):
    """
    递归清理对象中的NaN值，将其转换为None或空字符串
    """
    if isinstance(obj, dict):
        return {k: clean_nan_values(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [clean_nan_values(item) for item in obj]
    elif pd.isna(obj):  # 处理NaN值
        return None
    else:
        return obj


# ==================== 数据模型 ====================

class ConvertRequest(BaseModel):
    """转换请求"""
    source_file: str
    use_ai: bool = True
    column_mapping: Optional[Dict[str, str]] = None


class CompareRequest(BaseModel):
    """对比请求"""
    original_file: str
    converted_file: str
    format: str = "json"  # json, html


# ==================== API端点 ====================

@router.post("/upload-and-analyze")
async def upload_and_analyze(
    file: UploadFile = File(...),
    convert_format: str = Form("none")  # none, excel, playwright
):
    """
    上传原始Excel并分析格式，可选进行转换
    """
    global AI_AVAILABLE
    try:
        # 保存上传的文件
        suffix = Path(file.filename).suffix.lower()
        if suffix not in ['.csv', '.xlsx', '.xls']:
            raise HTTPException(status_code=400, detail="只支持CSV和Excel格式")
            raise HTTPException(status_code=400, detail="只支持CSV和Excel格式")
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        temp_path = TEMP_DIR / f"original_{timestamp}{suffix}"
        
        content = await file.read()
        with open(temp_path, 'wb') as f:
            f.write(content)
        
        print(f"🐛 调试信息: 文件已保存到 {temp_path}")
        
        # 读取文件数据
        if suffix == '.csv':
            df = pd.read_csv(temp_path, nrows=20)
        else:
            df = pd.read_excel(temp_path, nrows=20)
        
        columns = list(df.columns)
        # 处理NaN值，避免JSON序列化错误
        sample_data = df.head(5).fillna('').to_dict(orient='records')
        
        # 尝试使用AI分析，失败时使用简化版本
        analysis = None
        if AI_AVAILABLE:
            try:
                converter = AICaseConverter(str(CONFIG_DIR))
                analysis = converter.analyze_source_format(str(temp_path))
                print("✅ 使用AI分析成功")
            except Exception as ai_error:
                print(f"⚠️ AI分析失败，使用简化版本: {ai_error}")
                AI_AVAILABLE = False
        
        if not AI_AVAILABLE or not analysis:
            # 简化版分析
            standard_columns = [
                '用例ID', '用例名称', '前置条件', '步骤序号', 
                '操作ID', '目标元素ID', '数据引用', '预期结果ID', 
                '后置动作', '优先级'
            ]
            
            missing_cols = [col for col in standard_columns if col not in columns]
            is_standard = len(missing_cols) == 0
            
            # 简单的列映射猜测
            column_mapping = {}
            mapping_rules = {
                '用例ID': ['用例ID', '用例编号', '测试用例ID', 'ID', 'testcase', 'case_id', '编号', '案例编号', '用例号', 'TC', 'Test Case ID'],
                '用例名称': ['用例名称', '测试用例名称', '用例标题', '名称', 'testcase', 'case_name', 'name', '标题', '案例名称', '测试名称', '测试点', '子测试点'],
                '模块': ['模块', 'module', '功能模块', '业务模块'],
                '前置条件': ['前置条件', '预置条件', '前置', 'precondition', '预条件'],
                '步骤序号': ['步骤序号', '步骤', '序号', 'step', '步骤号', '操作序号'],
                '操作ID': ['操作ID', '操作', '操作步骤', 'action', 'step', 'operation', '动作', '操作类型'],
                '目标元素ID': ['目标元素ID', '元素', '定位器', 'element', 'locator', '元素ID', '目标元素'],
                '数据引用': ['数据引用', '测试数据', '数据', 'data', '输入数据', '参数'],
                '预期结果ID': ['预期结果ID', '预期结果', '期望结果', 'expected', 'result', '结果', '预期'],
                '后置动作': ['后置动作', '后置条件', '清理', 'cleanup', '后置'],
                '优先级': ['优先级', '重要性', 'priority', '级别'],
                '是否自动化': ['是否自动化', '自动化', 'automation', '是否自动'],
                '自动化名称': ['自动化名称', '自动化脚本名称', 'automation_name', '脚本名称'],
                '实际结果': ['实际结果', '实际', 'actual', 'actual_result'],
                '备注': ['备注', '说明', 'note', 'comment', 'remark', '注释']
            }
            
            print(f"🐛 开始列映射匹配:")
            print(f"   原始列名: {list(columns)}")
            
            for std_col, possible_names in mapping_rules.items():
                matched = False
                for src_col in columns:
                    src_col_lower = str(src_col).strip().lower()
                    for possible_name in possible_names:
                        possible_name_lower = possible_name.lower()
                        
                        # 精确匹配
                        if src_col_lower == possible_name_lower:
                            column_mapping[std_col] = src_col
                            print(f"   ✅ {std_col} ← {src_col} (精确匹配)")
                            matched = True
                            break
                        # 包含匹配
                        elif possible_name_lower in src_col_lower or src_col_lower in possible_name_lower:
                            column_mapping[std_col] = src_col
                            print(f"   ✅ {std_col} ← {src_col} (包含匹配)")
                            matched = True
                            break
                
                if matched:
                    break
                else:
                    print(f"   ❌ {std_col} - 未找到匹配")
            
            print(f"🐛 最终映射结果: {column_mapping}")
            
            analysis = {
                "success": True,
                "file_path": str(temp_path),
                "file_type": suffix,
                "columns": columns,
                "row_count": len(df),
                "sample_data": sample_data,
                "is_standard_format": is_standard,
                "missing_standard_columns": missing_cols,
                "suggested_mapping": column_mapping
            }
            print("✅ 使用简化分析成功")
        
        # 读取预览数据
        preview_data = df.fillna('').to_dict(orient='records')
        print(f"🐛 预览数据读取完成，行数: {len(preview_data)}")
        
        # 执行转换（如果需要）
        converted_data = None
        download_url = None
        script_content = None
        
        if convert_format != "none":
            try:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                
                if convert_format == "excel":
                    # 转换为标准Excel格式
                    converted_path = OUTPUT_DIR / f"converted_{timestamp}.xlsx"
                    
                    print(f"🐛 开始Excel转换:")
                    print(f"   - 源文件: {temp_path}")
                    print(f"   - 目标文件: {converted_path}")
                    print(f"   - AI可用: {AI_AVAILABLE}")
                    
                    # 使用AI或简化转换
                    if AI_AVAILABLE:
                        try:
                            converter = AICaseConverter(str(CONFIG_DIR))
                            result = converter.convert(
                                str(temp_path),
                                str(converted_path),
                                use_ai=True
                            )
                            print("✅ 使用AI转换成功")
                        except Exception as ai_error:
                            print(f"⚠️ AI转换失败，使用简化转换: {ai_error}")
                            suggested_mapping = analysis.get('suggested_mapping', {}) if analysis else {}
                            result = _simple_convert(temp_path, converted_path, suggested_mapping)
                    else:
                        suggested_mapping = analysis.get('suggested_mapping', {}) if analysis else {}
                        result = _simple_convert(temp_path, converted_path, suggested_mapping)
                    
                    # 验证转换后的文件是否存在
                    if not converted_path.exists():
                        raise FileNotFoundError(f"转换后的文件不存在: {converted_path}")
                    
                    # 读取转换后的数据作为预览
                    converted_df = pd.read_excel(converted_path)
                    converted_data = converted_df.fillna('').to_dict(orient='records')
                    download_url = f"/api/convert/download/{converted_path.name}"
                    
                    print(f"🐛 Excel转换完成:")
                    print(f"   - 转换文件路径: {converted_path}")
                    print(f"   - 文件存在: {converted_path.exists()}")
                    print(f"   - 转换后DataFrame形状: {converted_df.shape}")
                    print(f"   - 转换后数据行数: {len(converted_data)}")
                    print(f"   - 转换后列名: {list(converted_df.columns)}")
                    if converted_data:
                        print(f"   - 第一行数据: {converted_data[0]}")
                    else:
                        print("   - ⚠️ 转换后数据为空!")
                    
                elif convert_format == "playwright":
                    # 转换为Playwright脚本
                    from converter.script_generator import ScriptGenerator
                    from converter.asset_loader import AssetLoader
                    
                    # 先转换为标准格式
                    converted_path = OUTPUT_DIR / f"converted_{timestamp}.xlsx"
                    if AI_AVAILABLE:
                        try:
                            converter = AICaseConverter(str(CONFIG_DIR))
                            result = converter.convert(
                                str(temp_path),
                                str(converted_path),
                                use_ai=True
                            )
                        except Exception:
                            suggested_mapping = analysis.get('suggested_mapping', {}) if analysis else {}
                            result = _simple_convert(temp_path, converted_path, suggested_mapping)
                    else:
                        suggested_mapping = analysis.get('suggested_mapping', {}) if analysis else {}
                        result = _simple_convert(temp_path, converted_path, suggested_mapping)
                    
                    # 生成Playwright脚本
                    script_path = OUTPUT_DIR / f"test_generated_{timestamp}.py"
                    asset_loader = AssetLoader(str(CONFIG_DIR))
                    generator = ScriptGenerator(asset_loader)
                    generator.generate(str(converted_path), str(script_path))
                    
                    # 读取生成的脚本内容
                    with open(script_path, 'r', encoding='utf-8') as f:
                        script_content = f.read()
                    
                    download_url = f"/api/convert/download/{script_path.name}"
                    
                    # 也读取转换的数据
                    converted_df = pd.read_excel(converted_path)
                    converted_data = converted_df.fillna('').to_dict(orient='records')
                    
            except Exception as convert_error:
                print(f"⚠️ 转换过程出错: {convert_error}")
                # 转换失败时继续返回分析结果
        
        # 清理返回数据中的NaN值
        result = {
            "success": True,
            "filename": file.filename,
            "temp_path": str(temp_path),
            "analysis": clean_nan_values(analysis),
            "preview": preview_data,
            "columns": columns,
            "converted_data": converted_data,
            "download_url": download_url,
            "script_content": script_content
        }
        
        return result
        
    except Exception as e:
        import traceback
        print(f"❌ upload_and_analyze 错误: {str(e)}")
        print(f"❌ 错误堆栈: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"分析失败: {str(e)}")


@router.post("/transform")
async def transform_cases(
    file: UploadFile = File(...),
    use_ai: bool = Form(True),
    column_mapping: str = Form(None)
):
    """
    转换非标准用例为标准格式
    """
    try:
        # 保存上传的文件
        suffix = Path(file.filename).suffix.lower()
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        original_path = TEMP_DIR / f"original_{timestamp}{suffix}"
        converted_path = OUTPUT_DIR / f"converted_{timestamp}.xlsx"
        
        content = await file.read()
        with open(original_path, 'wb') as f:
            f.write(content)
        
        # 解析列映射
        mapping = None
        if column_mapping:
            try:
                mapping = json.loads(column_mapping)
            except:
                pass
        
        # 执行转换
        if AI_AVAILABLE:
            try:
                converter = AICaseConverter(str(CONFIG_DIR))
                result = converter.convert(
                    str(original_path),
                    str(converted_path),
                    use_ai=use_ai,
                    column_mapping=mapping
                )
            except Exception as ai_error:
                print(f"⚠️ AI转换失败，使用简化转换: {ai_error}")
                result = _simple_convert(original_path, converted_path, mapping)
        else:
            result = _simple_convert(original_path, converted_path, mapping)
        
        # 读取转换后的数据
        converted_df = pd.read_excel(converted_path)
        converted_preview = converted_df.head(20).fillna('').to_dict(orient='records')
        
        return {
            "success": True,
            "original_file": file.filename,
            "converted_file": converted_path.name,
            "download_path": f"/download/{converted_path.name}",
            "original_path": str(original_path),
            "converted_path": str(converted_path),
            "conversion_result": result,
            "converted_preview": converted_preview,
            "total_rows": len(converted_df)
        }
        
    except Exception as e:
        import traceback
        print(f"❌ transform_cases 错误: {str(e)}")
        print(f"❌ 错误堆栈: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"转换失败: {str(e)}")


def _simple_convert(original_path: Path, converted_path: Path, mapping: Optional[Dict] = None) -> Dict:
    """简化版转换函数"""
    # 读取原始文件
    suffix = original_path.suffix.lower()
    if suffix == '.csv':
        df = pd.read_csv(original_path)
    else:
        df = pd.read_excel(original_path)
    
    # 标准列定义 - 包含用户需要的新列
    standard_columns = [
        '用例ID', '用例名称', '模块', '前置条件', '步骤序号', 
        '操作ID', '目标元素ID', '数据引用', '预期结果ID', 
        '后置动作', '优先级', '是否自动化', '自动化名称', 
        '实际结果', '备注'
    ]
    
    # 创建标准格式的DataFrame
    converted_data = []
    
    for idx, row in df.iterrows():
        converted_row = {}
        
        for std_col in standard_columns:
            if mapping and std_col in mapping and mapping[std_col] in df.columns:
                src_col = mapping[std_col]
                converted_row[std_col] = str(row[src_col]).strip() if pd.notna(row[src_col]) else ''
            else:
                # 尝试自动匹配
                matched_col = None
                
                # 扩展的列匹配规则
                matching_rules = {
                    '用例ID': ['用例ID', '用例编号', '测试用例ID', 'ID', 'testcase', 'case_id', '编号', '案例编号', '用例号', 'TC', 'Test Case ID'],
                    '用例名称': ['用例名称', '测试用例名称', '用例标题', '名称', 'testcase', 'case_name', 'name', '标题', '案例名称', '测试名称', '测试点', '子测试点'],
                    '模块': ['模块', 'module', '功能模块', '业务模块'],
                    '前置条件': ['前置条件', '预置条件', '前置', 'precondition', '预条件'],
                    '步骤序号': ['步骤序号', '步骤', '序号', 'step', '步骤号', '操作序号'],
                    '操作ID': ['操作ID', '操作', '操作步骤', 'action', 'step', 'operation', '动作', '操作类型'],
                    '目标元素ID': ['目标元素ID', '元素', '定位器', 'element', 'locator', '元素ID', '目标元素'],
                    '数据引用': ['数据引用', '测试数据', '数据', 'data', '输入数据', '参数'],
                    '预期结果ID': ['预期结果ID', '预期结果', '期望结果', 'expected', 'result', '结果', '预期'],
                    '后置动作': ['后置动作', '后置条件', '清理', 'cleanup', '后置'],
                    '优先级': ['优先级', '重要性', 'priority', '级别'],
                    '是否自动化': ['是否自动化', '自动化', 'automation', '是否自动'],
                    '自动化名称': ['自动化名称', '自动化脚本名称', 'automation_name', '脚本名称'],
                    '实际结果': ['实际结果', '实际', 'actual', 'actual_result'],
                    '备注': ['备注', '说明', 'note', 'comment', 'remark', '注释']
                }
                
                if std_col in matching_rules:
                    possible_names = matching_rules[std_col]
                    for col in df.columns:
                        col_str = str(col).strip().lower()
                        
                        for possible_name in possible_names:
                            possible_name_lower = possible_name.lower()
                            
                            # 精确匹配
                            if col_str == possible_name_lower:
                                matched_col = col
                                break
                            # 包含匹配  
                            elif possible_name_lower in col_str or col_str in possible_name_lower:
                                matched_col = col
                                break
                        
                        if matched_col:
                            break
                
                if matched_col:
                    converted_row[std_col] = str(row[matched_col]).strip() if pd.notna(row[matched_col]) else ''
                elif std_col == '用例名称':
                    # 特殊处理：融合测试点和子测试点为用例名称
                    test_point_col = None
                    sub_test_point_col = None
                    
                    # 查找测试点列
                    for col in df.columns:
                        if '测试点' in str(col) and '子' not in str(col):
                            test_point_col = col
                            break
                    
                    # 查找子测试点列
                    for col in df.columns:
                        if '子测试点' in str(col):
                            sub_test_point_col = col
                            break
                    
                    # 融合测试点和子测试点
                    test_point_value = str(row[test_point_col]).strip() if test_point_col and pd.notna(row[test_point_col]) else ''
                    sub_test_point_value = str(row[sub_test_point_col]).strip() if sub_test_point_col and pd.notna(row[sub_test_point_col]) else ''
                    
                    if test_point_value and sub_test_point_value:
                        converted_row[std_col] = f"{test_point_value}-{sub_test_point_value}"
                    elif test_point_value:
                        converted_row[std_col] = test_point_value
                    elif sub_test_point_value:
                        converted_row[std_col] = sub_test_point_value
                    else:
                        converted_row[std_col] = f'测试用例_{idx+1}'
                else:
                    # 使用默认值
                    if std_col == '用例ID':
                        converted_row[std_col] = f"TC_{str(idx+1).zfill(3)}"
                    elif std_col == '步骤序号':
                        converted_row[std_col] = str(idx + 1)
                    elif std_col == '前置条件':
                        converted_row[std_col] = '无'
                    elif std_col == '优先级':
                        converted_row[std_col] = 'medium'
                    elif std_col == '模块':
                        converted_row[std_col] = '默认模块'
                    elif std_col == '是否自动化':
                        converted_row[std_col] = '否'
                    elif std_col == '自动化名称':
                        converted_row[std_col] = ''
                    elif std_col == '实际结果':
                        converted_row[std_col] = ''
                    elif std_col == '备注':
                        converted_row[std_col] = ''
                    elif std_col == '用例名称':
                        # 尝试从第一列获取用例名称
                        first_col = df.columns[0] if len(df.columns) > 0 else None
                        if first_col:
                            converted_row[std_col] = str(row[first_col]).strip() if pd.notna(row[first_col]) else f'测试用例_{idx+1}'
                        else:
                            converted_row[std_col] = f'测试用例_{idx+1}'
                    else:
                        converted_row[std_col] = ''
        
        converted_data.append(converted_row)
    
    # 保存转换后的文件
    converted_df = pd.DataFrame(converted_data)
    converted_df.to_excel(converted_path, index=False, sheet_name="test_cases")
    
    return {
        "method": "simple_conversion",
        "total_rows": len(converted_data),
        "applied_mapping": mapping or {},
        "message": "使用简化转换方法"
    }


@router.post("/compare")
async def compare_files(
    original: UploadFile = File(...),
    converted: UploadFile = File(...)
):
    """
    对比原始文件和转换后的文件
    """
    try:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # 保存原始文件
        original_suffix = Path(original.filename).suffix.lower()
        original_path = TEMP_DIR / f"cmp_original_{timestamp}{original_suffix}"
        original_content = await original.read()
        with open(original_path, 'wb') as f:
            f.write(original_content)
        
        # 保存转换文件
        converted_suffix = Path(converted.filename).suffix.lower()
        converted_path = TEMP_DIR / f"cmp_converted_{timestamp}{converted_suffix}"
        converted_content = await converted.read()
        with open(converted_path, 'wb') as f:
            f.write(converted_content)
        
        # 执行对比
        checker = CaseDiffChecker()
        result = checker.compare(str(original_path), str(converted_path))
        
        # 生成HTML报告
        report_path = OUTPUT_DIR / f"diff_report_{timestamp}.html"
        checker.export_report(str(report_path), format="html")
        
        # 读取两个文件的数据用于前端展示
        if original_suffix == '.csv':
            original_df = pd.read_csv(original_path)
        else:
            original_df = pd.read_excel(original_path)
        
        if converted_suffix == '.csv':
            converted_df = pd.read_csv(converted_path)
        else:
            converted_df = pd.read_excel(converted_path)
        
        return {
            "success": True,
            "comparison": result,
            "report_file": report_path.name,
            "report_path": f"/download/{report_path.name}",
            "original_data": original_df.fillna('').to_dict(orient='records'),
            "converted_data": converted_df.fillna('').to_dict(orient='records'),
            "original_columns": list(original_df.columns),
            "converted_columns": list(converted_df.columns)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/compare-by-path")
async def compare_by_path(request: CompareRequest):
    """
    根据文件路径对比
    """
    try:
        original_path = Path(request.original_file)
        converted_path = Path(request.converted_file)
        
        if not original_path.exists():
            raise HTTPException(status_code=404, detail=f"原始文件不存在: {original_path}")
        if not converted_path.exists():
            raise HTTPException(status_code=404, detail=f"转换文件不存在: {converted_path}")
        
        # 执行对比
        checker = CaseDiffChecker()
        result = checker.compare(str(original_path), str(converted_path))
        
        # 生成报告
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        if request.format == "html":
            report_path = OUTPUT_DIR / f"diff_report_{timestamp}.html"
            checker.export_report(str(report_path), format="html")
        else:
            report_path = OUTPUT_DIR / f"diff_report_{timestamp}.json"
            checker.export_report(str(report_path), format="json")
        
        return {
            "success": True,
            "comparison": result,
            "report_file": report_path.name,
            "report_path": f"/download/{report_path.name}"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/download-template")
async def download_template():
    """
    下载标准用例模板
    """
    try:
        # 创建模板
        template_data = {
            "用例ID": ["TC_DEMO_01", "TC_DEMO_01", "TC_DEMO_01"],
            "用例名称": ["演示用例", "演示用例", "演示用例"],
            "前置条件": ["无", "无", "无"],
            "步骤序号": [1, 2, 3],
            "操作ID": ["navigate.to", "wait.for", "click.button"],
            "目标元素ID": ["todomvc_page.url", "todo.input.new", "todo.input.new"],
            "数据引用": ["environments.staging.base_url", "", ""],
            "预期结果ID": ["", "3000", ""],
            "后置动作": ["", "", ""],
            "优先级": ["high", "", ""]
        }
        
        df = pd.DataFrame(template_data)
        template_path = OUTPUT_DIR / "test_case_template.xlsx"
        df.to_excel(template_path, index=False, sheet_name="test_cases")
        
        return FileResponse(
            path=template_path,
            filename="test_case_template.xlsx",
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/download/{filename}")
async def download_file(filename: str):
    """
    下载生成的文件
    """
    try:
        file_path = OUTPUT_DIR / filename
        
        if not file_path.exists():
            raise HTTPException(status_code=404, detail="文件不存在")
        
        # 根据文件扩展名确定媒体类型
        if filename.endswith('.xlsx'):
            media_type = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        elif filename.endswith('.csv'):
            media_type = "text/csv"
        elif filename.endswith('.py'):
            media_type = "text/plain"
        elif filename.endswith('.html'):
            media_type = "text/html"
        else:
            media_type = "application/octet-stream"
        
        return FileResponse(
            path=file_path,
            filename=filename,
            media_type=media_type
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"下载失败: {str(e)}")
