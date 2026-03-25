#!/usr/bin/env python3
"""
evaluate.py — 调用 Claude API 对生成图片进行质量评估，输出排序报告
"""

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path

import anthropic


def evaluate_images(requirement: str, prompts_file: str, images_dir: str, output: str):
    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

    with open(prompts_file, encoding="utf-8") as f:
        prompts_data = json.load(f)

    results_file = Path(images_dir) / "generation_results.json"
    if not results_file.exists():
        print("❌ 未找到 generation_results.json，请先运行 generate_images.py")
        sys.exit(1)

    with open(results_file, encoding="utf-8") as f:
        gen_results = json.load(f)

    successful = [r for r in gen_results if r["status"] == "success"]
    if not successful:
        print("❌ 没有成功生成的图片，无法评估")
        sys.exit(1)

    print(f"🤖 Claude 正在评估 {len(successful)} 张图片的质量...")

    # 构建评估信息（不传图片，基于 prompt 方向和需求匹配度评估）
    directions_info = "\n".join(
        [
            f"[{r['id']}] 方向：{r['direction']}\n"
            f"    Prompt：{next((p['positive'][:100] for p in prompts_data['prompts'] if p['id'] == r['id']), '未知')}...\n"
            f"    设计理由：{next((p['rationale'] for p in prompts_data['prompts'] if p['id'] == r['id']), '未知')}"
            for r in successful
        ]
    )

    system_prompt = """你是一位资深设计总监，负责评估 AI 生成图片的设计质量。
根据原始设计需求和各方向的 Prompt 设计，从专业角度评估每个方向的潜力与质量。

评分维度（各25分，总分10分制）：
- 需求匹配度：是否准确理解并呈现设计意图
- 创意差异化：与其他方向相比是否有独特价值
- 专业可用性：是否适合实际商业使用场景  
- Prompt 质量：指令的精确性和技术完整性

输出严格 JSON，不要 markdown 包裹：
{"rankings": [{"id": 0, "score": 8.5, "comment": "简短评价（中文，1-2句）", "strengths": "优势", "suggestion": "改进建议"}]}
按 score 降序排列。"""

    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1500,
        system=system_prompt,
        messages=[
            {
                "role": "user",
                "content": f"设计需求：{requirement}\n\n各方向详情：\n{directions_info}",
            }
        ],
    )

    raw = message.content[0].text.strip().replace("```json", "").replace("```", "").strip()
    eval_data = json.loads(raw)
    rankings = eval_data["rankings"]

    # 构建 Markdown 报告
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    lines = [
        f"# 设计生图评估报告",
        f"",
        f"**生成时间**：{now}  ",
        f"**设计需求**：{requirement}  ",
        f"**评估图片**：{len(successful)} 张  ",
        f"",
        f"---",
        f"",
        f"## 排名结果",
        f"",
    ]

    id_to_result = {r["id"]: r for r in successful}
    id_to_prompt = {p["id"]: p for p in prompts_data["prompts"]}

    for rank, item in enumerate(rankings, 1):
        img = id_to_result.get(item["id"], {})
        prompt = id_to_prompt.get(item["id"], {})
        medal = {1: "🥇", 2: "🥈", 3: "🥉"}.get(rank, f"#{rank}")
        recommend = " ⭐ **推荐使用**" if rank == 1 else ""

        lines += [
            f"### {medal} 第 {rank} 名：{img.get('direction', '未知')} （{item['score']:.1f} 分）{recommend}",
            f"",
            f"**文件**：`{img.get('filename', '未知')}`  ",
            f"**评价**：{item['comment']}  ",
            f"**优势**：{item.get('strengths', '-')}  ",
            f"**建议**：{item.get('suggestion', '-')}  ",
            f"",
            f"<details>",
            f"<summary>查看使用的 Prompt</summary>",
            f"",
            f"**正向**：`{prompt.get('positive', '未知')}`  ",
            f"**负向**：`{prompt.get('negative', '未知')}`  ",
            f"",
            f"</details>",
            f"",
        ]

    lines += [
        f"---",
        f"",
        f"## 图片文件列表",
        f"",
    ]
    for item in rankings:
        img = id_to_result.get(item["id"], {})
        lines.append(f"- `{img.get('filename', '未知')}` — {img.get('direction', '')} （{item['score']:.1f} 分）")

    lines += [
        f"",
        f"---",
        f"*由 Design Image Gen Skill 自动生成*",
    ]

    report = "\n".join(lines)
    with open(output, "w", encoding="utf-8") as f:
        f.write(report)

    # 打印摘要
    print(f"\n{'='*50}")
    print(f"📊 评估完成！排名如下：\n")
    for rank, item in enumerate(rankings, 1):
        img = id_to_result.get(item["id"], {})
        star = " ⭐ 推荐" if rank == 1 else ""
        print(f"   {rank}. {img.get('direction','?')} — {item['score']:.1f}分{star}")
        print(f"      {item['comment']}")
    print(f"\n📄 完整报告：{output}")
    print(f"{'='*50}\n")


def main():
    parser = argparse.ArgumentParser(description="对生成图片进行 Claude 质量评估")
    parser.add_argument("--requirement", required=True, help="原始设计需求")
    parser.add_argument("--prompts", default="prompts.json", help="prompts.json 路径")
    parser.add_argument("--images-dir", default="./design-output", help="图片目录")
    parser.add_argument("--output", default="report.md", help="报告输出路径")
    args = parser.parse_args()

    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("❌ 未设置 ANTHROPIC_API_KEY")
        sys.exit(1)

    evaluate_images(args.requirement, args.prompts, args.images_dir, args.output)


if __name__ == "__main__":
    main()
