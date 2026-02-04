#!/usr/bin/env python3
"""
Web服务启动脚本
一键启动结构化测试用例转换器Web服务
"""
import os
import sys
from pathlib import Path

# 添加项目根目录到路径
ROOT_DIR = Path(__file__).parent
sys.path.insert(0, str(ROOT_DIR))
os.chdir(ROOT_DIR)

def main():
    print("="*60)
    print("🚀 结构化测试用例转换器 Web服务")
    print("="*60)
    print()
    print("📍 主页:        http://localhost:8000")
    print("📝 用例编辑器:  http://localhost:8000/editor")
    print("🔄 对比转换:    http://localhost:8000/compare")
    print("📦 资产管理:    http://localhost:8000/assets")
    print("📚 API文档:     http://localhost:8000/docs")
    print()
    print("="*60)
    print("按 Ctrl+C 停止服务")
    print("="*60)
    print()
    
    import uvicorn
    
    uvicorn.run(
        "web.app:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        reload_dirs=[str(ROOT_DIR / "web")]
    )


if __name__ == "__main__":
    main()
