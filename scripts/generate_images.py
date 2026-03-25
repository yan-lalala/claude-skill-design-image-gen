#!/usr/bin/env python3
"""
generate_images.py — 并发调用 Nano Banana 2（即梦 AI）批量生图
"""

import argparse
import json
import os
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import requests


def generate_one(prompt_item: dict, size: str, output_dir: Path, jimeng_key: str) -> dict:
    """调用即梦 AI 生成单张图片"""
    idx = prompt_item["id"]
    direction = prompt_item["direction"]
    width, height = map(int, size.split("x"))

    try:
        resp = requests.post(
            "https://api.jimeng.ai/mmu_v2/generate",
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {jimeng_key}",
            },
            json={
                "model": "jimeng-2.1",
                "prompt": prompt_item["positive"],
                "negative_prompt": prompt_item["negative"],
                "width": width,
                "height": height,
                "sample_steps": 30,
                "cfg_scale": 7.5,
                "sample_method": "DPM++ 2M Karras",
            },
            timeout=120,
        )
        resp.raise_for_status()
        data = resp.json()

        # 兼容多种响应格式
        image_url = (
            data.get("data", {}).get("image_urls", [None])[0]
            or data.get("url")
            or data.get("image_url")
            or (data.get("images") or [None])[0]
        )

        if not image_url:
            raise ValueError(f"响应中未找到图片 URL，响应：{json.dumps(data)[:200]}")

        # 下载图片到本地
        filename = f"{idx:02d}_{direction.replace('/', '_')}.png"
        filepath = output_dir / filename
        urllib.request.urlretrieve(image_url, filepath)

        return {
            "id": idx,
            "direction": direction,
            "status": "success",
            "filename": filename,
            "filepath": str(filepath),
            "image_url": image_url,
        }

    except Exception as e:
        return {
            "id": idx,
            "direction": direction,
            "status": "error",
            "error": str(e),
        }


def generate_images(prompts_file: str, size: str, output_dir: str) -> list:
    jimeng_key = os.environ.get("JIMENG_API_KEY")
    if not jimeng_key:
        print("❌ 错误：未设置 JIMENG_API_KEY 环境变量")
        print("   请运行：export JIMENG_API_KEY='your-key'")
        sys.exit(1)

    with open(prompts_file, encoding="utf-8") as f:
        data = json.load(f)

    prompts = data["prompts"]
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    print(f"🎨 开始并发生成 {len(prompts)} 张图片（尺寸 {size}）...")
    print(f"📁 输出目录：{out_path.resolve()}\n")

    results = []
    start = time.time()

    with ThreadPoolExecutor(max_workers=5) as executor:
        futures = {
            executor.submit(generate_one, p, size, out_path, jimeng_key): p
            for p in prompts
        }
        for future in as_completed(futures):
            result = future.result()
            if result["status"] == "success":
                print(f"   ✅ [{result['id']}] {result['direction']} → {result['filename']}")
            else:
                print(f"   ❌ [{result['id']}] {result['direction']} 失败：{result['error']}")
            results.append(result)

    elapsed = time.time() - start
    success = [r for r in results if r["status"] == "success"]
    print(f"\n⏱  耗时 {elapsed:.1f}s，成功 {len(success)}/{len(prompts)} 张")

    # 保存生图结果记录
    results_file = out_path / "generation_results.json"
    with open(results_file, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    return results


def main():
    parser = argparse.ArgumentParser(description="并发调用 Nano Banana 2 批量生图")
    parser.add_argument("--prompts", default="prompts.json", help="prompts.json 路径")
    parser.add_argument(
        "--size",
        default="1024x1024",
        choices=["1024x1024", "1024x1792", "1792x1024"],
        help="图片尺寸",
    )
    parser.add_argument("--output-dir", default="./design-output", help="图片输出目录")
    args = parser.parse_args()

    results = generate_images(args.prompts, args.size, args.output_dir)
    success = [r for r in results if r["status"] == "success"]

    if not success:
        print("\n❌ 没有图片生成成功，请检查 API Key 和网络连接")
        sys.exit(1)

    print(f"\n💾 已保存 {len(success)} 张图片至 {args.output_dir}/")


if __name__ == "__main__":
    main()
