#!/usr/bin/env python3
"""
run_pipeline.py — 一键运行完整生图流水线
用法：python scripts/run_pipeline.py --requirement "你的设计需求"
"""

import argparse
import subprocess
import sys
import os
from pathlib import Path


def run(cmd: list, desc: str) -> bool:
    """运行子命令，返回是否成功"""
    print(f"\n{'─'*50}")
    print(f"▶  {desc}")
    print(f"{'─'*50}")
    result = subprocess.run(cmd, text=True)
    return result.returncode == 0


def check_env():
    missing = []
    if not os.environ.get("ANTHROPIC_API_KEY"):
        missing.append("ANTHROPIC_API_KEY")
    if not os.environ.get("JIMENG_API_KEY"):
        missing.append("JIMENG_API_KEY")
    if missing:
        print("❌ 缺少以下环境变量，请先配置：")
        for k in missing:
            print(f"   export {k}='your-key-here'")
        if "JIMENG_API_KEY" in missing:
            print("\n   即梦 AI Key 申请：https://platform.jimeng.ai")
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description="设计需求 → Claude 拆解 → Nano Banana 2 生图 → Claude 评估"
    )
    parser.add_argument("--requirement", "-r", required=True, help="设计需求描述")
    parser.add_argument("--count", "-n", type=int, default=4, help="生成方向数量（默认4）")
    parser.add_argument(
        "--size",
        "-s",
        default="1024x1024",
        choices=["1024x1024", "1024x1792", "1792x1024"],
        help="图片尺寸（默认 1024x1024）",
    )
    parser.add_argument("--output-dir", "-o", default="./design-output", help="输出目录")
    args = parser.parse_args()

    # 确定脚本目录
    script_dir = Path(__file__).parent

    print(f"\n🚀 设计生图流水线启动")
    print(f"   需求：{args.requirement}")
    print(f"   方向：{args.count} 个  尺寸：{args.size}")
    print(f"   输出：{args.output_dir}")

    check_env()

    prompts_file = Path(args.output_dir) / "prompts.json"
    report_file = Path(args.output_dir) / "report.md"
    Path(args.output_dir).mkdir(parents=True, exist_ok=True)

    # Step 1: 拆解 Prompt
    ok = run(
        [
            sys.executable, str(script_dir / "split_prompts.py"),
            "--requirement", args.requirement,
            "--count", str(args.count),
            "--output", str(prompts_file),
        ],
        "Step 1 / 3  Claude 分析需求 · 拆解生图方向",
    )
    if not ok:
        print("\n❌ Step 1 失败，流水线中止")
        sys.exit(1)

    # Step 2: 生图
    ok = run(
        [
            sys.executable, str(script_dir / "generate_images.py"),
            "--prompts", str(prompts_file),
            "--size", args.size,
            "--output-dir", args.output_dir,
        ],
        "Step 2 / 3  Nano Banana 2 并发生图",
    )
    if not ok:
        print("\n❌ Step 2 失败，流水线中止")
        sys.exit(1)

    # Step 3: 评估
    ok = run(
        [
            sys.executable, str(script_dir / "evaluate.py"),
            "--requirement", args.requirement,
            "--prompts", str(prompts_file),
            "--images-dir", args.output_dir,
            "--output", str(report_file),
        ],
        "Step 3 / 3  Claude 评估质量 · 生成报告",
    )
    if not ok:
        print("\n⚠️  评估步骤失败，但图片已生成")

    print(f"\n{'='*50}")
    print(f"🎉 流水线完成！")
    print(f"   图片目录：{Path(args.output_dir).resolve()}")
    print(f"   评估报告：{report_file.resolve()}")
    print(f"{'='*50}\n")

    # macOS 自动打开目录
    if sys.platform == "darwin":
        subprocess.run(["open", args.output_dir])


if __name__ == "__main__":
    main()
