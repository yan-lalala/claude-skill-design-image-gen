---
name: design-image-gen
description: >
  AI 驱动的设计需求拆解与批量生图 skill，专为 Claude Code 命令行环境设计。
  当用户提出任何设计生图需求时触发，包括："帮我生图"、"设计海报"、"出图"、
  "批量生图"、"用 Nano Banana 生图"、"即梦生图"、"帮我做 XX 的设计图"等。
  自动将设计需求拆解为多个差异化 Prompt，并发调用 Nano Banana 2（即梦 AI）
  批量生图，Claude 评估质量后将最优图片保存到本地目录并生成报告。
---

# Design Image Gen — Claude Code 版

## 工作流

```
用户描述设计需求
    ↓
检查环境变量（API Keys）
    ↓
运行 scripts/split_prompts.py   ← Claude API 拆解需求
    ↓
运行 scripts/generate_images.py ← 并发调用 Nano Banana 2
    ↓
运行 scripts/evaluate.py        ← Claude API 质量评估
    ↓
输出报告 + 图片保存到 ./design-output/
```

---

## Step 0：环境检查

在开始前，检查以下环境变量是否已配置。如果没有，提示用户设置后再继续。

```bash
echo $ANTHROPIC_API_KEY    # Claude API，用于拆解 & 评估
echo $JIMENG_API_KEY       # 即梦 AI API，用于生图
```

如果变量未设置，告知用户：
```
请先设置环境变量：
export ANTHROPIC_API_KEY="sk-ant-..."
export JIMENG_API_KEY="your-jimeng-key"
```

即梦 AI Key 申请：https://platform.jimeng.ai

---

## Step 1：需求拆解

运行脚本，将用户需求拆解为多个差异化 Prompt：

```bash
python scripts/split_prompts.py \
  --requirement "用户的设计需求" \
  --count 4 \
  --output prompts.json
```

脚本会：
- 调用 Claude API（claude-sonnet-4-20250514）分析需求
- 输出 3-5 个不同方向（风格/构图/色调/氛围各有差异）
- 每个方向包含正向 prompt、负向 prompt、方向说明

查看拆解结果：`cat prompts.json`

---

## Step 2：并发生图

```bash
python scripts/generate_images.py \
  --prompts prompts.json \
  --size 1024x1024 \
  --output-dir ./design-output
```

参数说明：
- `--size`：`1024x1024`（方形）/ `1024x1792`（竖版）/ `1792x1024`（横版）
- `--output-dir`：图片保存目录，默认 `./design-output`

脚本会并发生成所有方向的图片，实时显示进度。

---

## Step 3：质量评估

```bash
python scripts/evaluate.py \
  --requirement "用户的设计需求" \
  --prompts prompts.json \
  --images-dir ./design-output \
  --output report.md
```

Claude 对各方向评分，生成 `report.md` 报告，包含：
- 每张图片评分（满分 10 分）
- 推荐图片标注
- 优化建议

---

## Step 4：查看结果

```bash
cat report.md              # 查看评估报告
ls -la ./design-output/    # 查看生成的图片文件
open ./design-output/      # macOS 打开目录
```

---

## 一键运行（推荐）

如果用户想快速执行，直接运行主脚本：

```bash
python scripts/run_pipeline.py \
  --requirement "用户的设计需求" \
  --count 4 \
  --size 1024x1024 \
  --output-dir ./design-output
```

---

## 参考

- `references/prompt-guide.md`：Prompt 工程详细指南（风格词库、构图技巧）
- `references/jimeng-api.md`：即梦 AI API 文档与错误处理
