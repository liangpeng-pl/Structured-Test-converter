#!/usr/bin/env python3
"""
结构化测试用例 → Playwright脚本 转换器
使用示例: python main.py [csv_file] [output_file]
"""
import sys
from pathlib import Path
from converter.asset_loader import AssetLoader
from converter.script_generator import ScriptGenerator

def main():
    print("="*50)
    print("🤖 结构化测试用例转换器 v1.0")
    print("="*50)
    
    # 验证配置文件存在
    config_dir = Path("config")
    required_files = ["elements.yaml", "actions.yaml", "test_data.yaml"]
    for f in required_files:
        if not (config_dir / f).exists():
            print(f"❌ 配置缺失: {f}")
            sys.exit(1)
    
    # 初始化
    asset_loader = AssetLoader(str(config_dir))
    generator = ScriptGenerator(asset_loader)
    
    # 处理命令行参数
    if len(sys.argv) >= 2:
        input_file = sys.argv[1]
    else:
        input_file = "test_cases/todomvc_test_cases.csv"
    
    if len(sys.argv) >= 3:
        output_py = sys.argv[2]
    else:
        # 根据输入文件名自动生成输出文件名
        file_name = Path(input_file).stem
        output_py = f"output/test_{file_name}_generated.py"
    
    # 检查输入文件是否存在
    if not Path(input_file).exists():
        print(f"❌ 输入文件不存在: {input_file}")
        print(f"💡 可用的测试用例文件:")
        test_cases_dir = Path("test_cases")
        if test_cases_dir.exists():
            for test_file in test_cases_dir.glob("*.csv"):
                print(f"   - {test_file}")
            for test_file in test_cases_dir.glob("*.xlsx"):
                print(f"   - {test_file}")
        sys.exit(1)
    
    # 检查文件格式
    file_ext = Path(input_file).suffix.lower()
    if file_ext not in ['.csv', '.xlsx', '.xls']:
        print(f"❌ 不支持的文件格式: {file_ext}")
        print(f"💡 支持的格式: .csv, .xlsx, .xls")
        sys.exit(1)
    
    # 转换
    Path("output").mkdir(exist_ok=True)
    generator.generate(input_file, output_py)
    
    # 使用提示
    print("\n" + "="*50)
    print("🚀 下一步操作:")
    print(f"1. 查看生成脚本: cat {output_py}")
    print(f"2. 使用pytest运行: pytest {output_py} -v -s")
    print(f"3. 使用playwright运行: playwright test {output_py} --headed")
    print(f"4. 调试单例: pytest {output_py}::test_tc_todo_01 -v -s")
    print("="*50)

if __name__ == "__main__":
    main()