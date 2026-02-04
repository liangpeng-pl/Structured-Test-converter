"""
Web应用主入口
提供测试用例编辑、转换、对比的Web界面
"""
import os
import sys
from pathlib import Path

# 添加项目根目录到路径
ROOT_DIR = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT_DIR))

from fastapi import FastAPI, Request, UploadFile, File, HTTPException, Form
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

# 创建FastAPI应用
app = FastAPI(
    title="结构化测试用例转换器",
    description="将Excel/CSV测试用例转换为Playwright自动化脚本",
    version="1.0.0"
)

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 静态文件和模板配置
web_dir = Path(__file__).parent
templates = Jinja2Templates(directory=web_dir / "templates")

# 延迟导入API路由（避免循环导入）
def setup_routes():
    try:
        from web.api import case_api, asset_api, convert_api
        app.include_router(case_api.router, prefix="/api/cases", tags=["用例管理"])
        app.include_router(asset_api.router, prefix="/api/assets", tags=["资产管理"])
        app.include_router(convert_api.router, prefix="/api/convert", tags=["转换功能"])
        print("✅ 所有API路由注册成功")
    except Exception as e:
        print(f"❌ 路由注册失败: {str(e)}")
        import traceback
        traceback.print_exc()
        # 至少注册基本路由
        try:
            from web.api import case_api, asset_api
            app.include_router(case_api.router, prefix="/api/cases", tags=["用例管理"])
            app.include_router(asset_api.router, prefix="/api/assets", tags=["资产管理"])
            print("⚠️ 仅注册基本API路由，convert_api有问题")
        except Exception as e2:
            print(f"❌ 基本路由注册也失败: {str(e2)}")


# ==================== 页面路由 ====================

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """主页"""
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/editor", response_class=HTMLResponse)
async def case_editor(request: Request):
    """用例编辑器页面"""
    return templates.TemplateResponse("case_editor.html", {"request": request})


@app.get("/compare", response_class=HTMLResponse)
async def compare_page(request: Request):
    """对比页面"""
    return templates.TemplateResponse("compare.html", {"request": request})


@app.get("/assets", response_class=HTMLResponse)
async def assets_page(request: Request):
    """资产管理页面"""
    return templates.TemplateResponse("assets.html", {"request": request})


# ==================== 下载路由 ====================

@app.get("/download/{filename}")
async def download_file(filename: str):
    """下载生成的文件"""
    output_dir = Path(__file__).parent.parent / "output"
    file_path = output_dir / filename
    
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="文件不存在")
    
    return FileResponse(
        path=file_path,
        filename=filename,
        media_type="application/octet-stream"
    )


# ==================== 健康检查 ====================

@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy", "version": "1.0.0"}


@app.on_event("startup")
async def startup_event():
    """启动时注册路由"""
    setup_routes()


if __name__ == "__main__":
    import uvicorn
    print("="*50)
    print("🚀 结构化测试用例转换器 Web服务")
    print("="*50)
    print("📍 访问地址: http://localhost:8000")
    print("📚 API文档: http://localhost:8000/docs")
    print("="*50)
    
    uvicorn.run(
        "web.app:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
