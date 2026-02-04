"""
用例管理API
提供测试用例的CRUD和生成功能
"""
import json
import pandas as pd
from pathlib import Path
from typing import List, Optional
from datetime import datetime
from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from converter.asset_loader import AssetLoader
from converter.script_generator import ScriptGenerator

router = APIRouter()

# 项目根目录
ROOT_DIR = Path(__file__).parent.parent.parent
CONFIG_DIR = ROOT_DIR / "config"
OUTPUT_DIR = ROOT_DIR / "output"
TEMP_DIR = ROOT_DIR / "temp"

# 确保目录存在
OUTPUT_DIR.mkdir(exist_ok=True)
TEMP_DIR.mkdir(exist_ok=True)


# ==================== 数据模型 ====================

class TestStep(BaseModel):
    """测试步骤"""
    step_no: int
    action_id: str
    element_id: str
    data_ref: Optional[str] = ""
    expected: Optional[str] = ""


class TestCase(BaseModel):
    """测试用例"""
    case_id: str
    case_name: str
    precondition: Optional[str] = "无"
    steps: List[TestStep]
    post_action: Optional[str] = ""
    priority: Optional[str] = "medium"


class GenerateRequest(BaseModel):
    """生成请求"""
    cases: List[TestCase]
    output_format: str = "both"  # excel, playwright, both


# ==================== API端点 ====================

@router.get("/template")
async def get_template():
    """获取用例模板结构"""
    return {
        "columns": [
            {"key": "case_id", "name": "用例ID", "required": True, "example": "TC_001"},
            {"key": "case_name", "name": "用例名称", "required": True, "example": "登录测试"},
            {"key": "precondition", "name": "前置条件", "required": False, "example": "无"},
            {"key": "step_no", "name": "步骤序号", "required": True, "example": "1"},
            {"key": "action_id", "name": "操作ID", "required": True, "example": "navigate.to"},
            {"key": "element_id", "name": "目标元素ID", "required": True, "example": "login_page.url"},
            {"key": "data_ref", "name": "数据引用", "required": False, "example": "users.admin.username"},
            {"key": "expected", "name": "预期结果ID", "required": False, "example": ""},
            {"key": "post_action", "name": "后置动作", "required": False, "example": "logout"},
            {"key": "priority", "name": "优先级", "required": False, "example": "high"}
        ]
    }


@router.post("/generate")
async def generate_cases(request: GenerateRequest):
    """
    根据用例数据生成Excel和Playwright脚本
    """
    try:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        results = {"success": True, "files": []}
        
        # 加载资产信息用于解析
        asset_loader = AssetLoader(str(CONFIG_DIR))
        
        # 转换为DataFrame格式
        rows = []
        for case in request.cases:
            for step in case.steps:
                # 获取操作描述而不是ID
                action_desc = step.action_id
                if step.action_id in asset_loader.actions.get('actions', {}):
                    action_desc = asset_loader.actions['actions'][step.action_id].get('desc', step.action_id)
                
                # 解析数据引用为实际值
                data_value = step.data_ref or ""
                if data_value and data_value.strip():
                    resolved_value = asset_loader.resolve_data_ref(data_value)
                    data_value = resolved_value if resolved_value != data_value else data_value
                
                # 解析预期结果
                expected_value = step.expected or ""
                if expected_value and expected_value.strip():
                    resolved_expected = asset_loader.resolve_data_ref(expected_value)
                    expected_value = resolved_expected if resolved_expected != expected_value else expected_value
                
                rows.append({
                    "用例ID": case.case_id,
                    "用例名称": case.case_name,
                    "前置条件": case.precondition or "无",
                    "步骤序号": step.step_no,
                    "操作ID": action_desc,  # 使用中文描述
                    "目标元素ID": step.element_id,
                    "数据引用": data_value,  # 使用解析后的实际值
                    "预期结果ID": expected_value,  # 使用解析后的实际值
                    "后置动作": case.post_action or "",
                    "优先级": case.priority or "medium"
                })
        
        df = pd.DataFrame(rows)
        
        # 生成Excel
        if request.output_format in ["excel", "both"]:
            excel_path = OUTPUT_DIR / f"test_cases_{timestamp}.xlsx"
            df.to_excel(excel_path, index=False, sheet_name="test_cases")
            results["files"].append({
                "type": "excel",
                "filename": excel_path.name,
                "path": f"/download/{excel_path.name}"
            })
        
        # 生成Playwright脚本
        if request.output_format in ["playwright", "both"]:
            # 先保存临时CSV（使用原始ID进行脚本生成）
            temp_csv = TEMP_DIR / f"temp_{timestamp}.csv"
            
            # 为脚本生成创建原始数据格式（保留ID）
            script_rows = []
            for case in request.cases:
                for step in case.steps:
                    script_rows.append({
                        "用例ID": case.case_id,
                        "用例名称": case.case_name,
                        "前置条件": case.precondition or "无",
                        "步骤序号": step.step_no,
                        "操作ID": step.action_id,  # 保持原始ID用于脚本生成
                        "目标元素ID": step.element_id,
                        "数据引用": step.data_ref or "",
                        "预期结果ID": step.expected or "",
                        "后置动作": case.post_action or "",
                        "优先级": case.priority or "medium"
                    })
            
            script_df = pd.DataFrame(script_rows)
            script_df.to_csv(temp_csv, index=False, encoding='utf-8-sig')
            
            # 使用现有的转换器 - 重要：传递绝对路径的配置目录
            generator = ScriptGenerator(asset_loader)
            
            script_path = OUTPUT_DIR / f"test_generated_{timestamp}.py"
            
            # 临时改变工作目录确保模板能找到
            import os
            original_cwd = os.getcwd()
            try:
                os.chdir(str(ROOT_DIR))  # 切换到项目根目录
                generator.generate(str(temp_csv), str(script_path))
            finally:
                os.chdir(original_cwd)  # 恢复原工作目录
            
            # 清理临时文件
            temp_csv.unlink()
            
            results["files"].append({
                "type": "playwright",
                "filename": script_path.name,
                "path": f"/download/{script_path.name}"
            })
        
        return results
        
    except Exception as e:
        import traceback
        print(f"❌ API错误详情: {str(e)}")
        print(f"❌ 错误堆栈: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"生成失败: {str(e)}")


@router.post("/upload")
async def upload_cases(file: UploadFile = File(...)):
    """
    上传Excel/CSV用例文件并解析
    """
    try:
        # 保存上传的文件
        suffix = Path(file.filename).suffix.lower()
        if suffix not in ['.csv', '.xlsx', '.xls']:
            raise HTTPException(status_code=400, detail="只支持CSV和Excel格式")
        
        temp_path = TEMP_DIR / f"upload_{datetime.now().strftime('%Y%m%d_%H%M%S')}{suffix}"
        
        content = await file.read()
        with open(temp_path, 'wb') as f:
            f.write(content)
        
        # 读取文件
        if suffix == '.csv':
            df = pd.read_csv(temp_path)
        else:
            df = pd.read_excel(temp_path)
        
        # 清理临时文件
        temp_path.unlink()
        
        # 转换为用例结构
        cases = _parse_dataframe_to_cases(df)
        
        return {
            "success": True,
            "filename": file.filename,
            "total_cases": len(cases),
            "total_steps": sum(len(c["steps"]) for c in cases),
            "cases": cases,
            "raw_columns": list(df.columns),
            "raw_data": df.head(20).to_dict(orient='records')
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/validate")
async def validate_cases(request: GenerateRequest):
    """
    验证用例配置是否正确
    """
    try:
        asset_loader = AssetLoader(str(CONFIG_DIR))
        errors = []
        warnings = []
        
        for case in request.cases:
            for step in case.steps:
                # 验证操作ID
                if step.action_id and step.action_id not in asset_loader.actions.get('actions', {}):
                    errors.append(f"用例 {case.case_id} 步骤 {step.step_no}: 操作 '{step.action_id}' 未定义")
                
                # 验证元素ID
                if step.element_id:
                    found = False
                    for page_name, page_data in asset_loader.elements.get('pages', {}).items():
                        for elem_name, elem_data in page_data.get('elements', {}).items():
                            if elem_data.get('semantic_id') == step.element_id:
                                found = True
                                break
                        # 也检查页面URL
                        if step.element_id == f"{page_name}.url":
                            found = True
                    
                    if not found and not step.element_id.endswith('.url'):
                        warnings.append(f"用例 {case.case_id} 步骤 {step.step_no}: 元素 '{step.element_id}' 可能未定义")
        
        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ==================== 辅助函数 ====================

def _parse_dataframe_to_cases(df: pd.DataFrame) -> List[dict]:
    """将DataFrame解析为用例列表"""
    # 列名映射
    column_map = {
        '用例ID': 'case_id',
        '用例名称': 'case_name', 
        '前置条件': 'precondition',
        '步骤序号': 'step_no',
        '操作ID': 'action_id',
        '目标元素ID': 'element_id',
        '数据引用': 'data_ref',
        '预期结果ID': 'expected',
        '后置动作': 'post_action',
        '优先级': 'priority'
    }
    
    # 重命名列
    df_renamed = df.rename(columns=column_map)
    
    # 按用例ID分组
    cases = []
    for case_id, group in df_renamed.groupby('case_id', sort=False):
        first_row = group.iloc[0]
        steps = []
        
        for _, row in group.iterrows():
            steps.append({
                "step_no": int(row.get('step_no', len(steps) + 1)),
                "action_id": str(row.get('action_id', '')),
                "element_id": str(row.get('element_id', '')),
                "data_ref": str(row.get('data_ref', '')) if pd.notna(row.get('data_ref')) else '',
                "expected": str(row.get('expected', '')) if pd.notna(row.get('expected')) else ''
            })
        
        cases.append({
            "case_id": str(case_id),
            "case_name": str(first_row.get('case_name', '')),
            "precondition": str(first_row.get('precondition', '无')) if pd.notna(first_row.get('precondition')) else '无',
            "post_action": str(first_row.get('post_action', '')) if pd.notna(first_row.get('post_action')) else '',
            "priority": str(first_row.get('priority', 'medium')) if pd.notna(first_row.get('priority')) else 'medium',
            "steps": steps
        })
    
    return cases
