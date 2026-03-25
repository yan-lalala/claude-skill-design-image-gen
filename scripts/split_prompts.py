#!/usr/bin/env python3
"""
split_prompts.py — 调用 Claude API 将设计需求拆解为多个生图 Prompt
"""

import argparse
import json
import os
import sys
import anthropic


def split_prompts(requirement: str, count: int) -> dict:
    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

    system_prompt = f"""你是一位资深 AI 生图 Prompt 工程师，专注于将设计需求转化为高质量的图像生成指令。

接收用户的设计需求后，你需要：
1. 分析核心设计意图（风格、用途、目标受众）
2. 拆解成 {count} 个不同方向的 Prompt，各方向在构图/风格/色调/氛围等维度上有明显差异
3. 每个 Prompt 必须包含：
   - 主体描述（what）
   - 风格修饰（style keywords）
   - 技术质量词（masterpiece, ultra detailed, 8k 等）
   - 负向提示词（negative prompt）

输出严格 JSON，不要任何 markdown 包裹或额外文字：
{{
  "analysis": "需求分析摘要（中文，2-3句话）",
  "prompts": [
    {{
      "id": 0,
      "direction": "方向名称（中文，如：极简风、赛博朋克风）",
      "positive": "正向 prompt（英文，详细，50-100词）",
      "negative": "负向 prompt（英文）",
      "rationale": "选择此方向的理由（中文）"
    }}
  ]
}}"""

    print(f"🤖 Claude 正在分析需求并拆解 {count} 个生图方向...")

    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=2000,
        system=system_prompt,
        messages=[{"role": "user", "content": f"设计需求：{requirement}"}],
    )

    raw = message.content[0].text.strip()
    raw = raw.replace("```json", "").replace("```", "").strip()

    data = json.loads(raw)
    data["prompts"] = data["prompts"][:count]

    return data


def main():
    parser = argparse.ArgumentParser(description="将设计需求拆解为生图 Prompt")
    parser.add_argument("--requirement", required=True, help="设计需求描述")
    parser.add_argument("--count", type=int, default=4, help="生成方向数量（默认4）")
    parser.add_argument("--output", default="prompts.json", help="输出文件路径")
    args = parser.parse_args()

    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("❌ 错误：未设置 ANTHROPIC_API_KEY 环境变量")
        print("   请运行：export ANTHROPIC_API_KEY='sk-ant-...'")
        sys.exit(1)

    result = split_prompts(args.requirement, args.count)

    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    print(f"\n✅ 需求分析：{result['analysis']}\n")
    print(f"📋 已拆解 {len(result['prompts'])} 个方向：")
    for p in result["prompts"]:
        print(f"   [{p['id']}] {p['direction']} — {p['rationale']}")
    print(f"\n💾 已保存至 {args.output}")


if __name__ == "__main__":
    main()
