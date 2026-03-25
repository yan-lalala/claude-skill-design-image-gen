# Design Image Gen — Claude Code 安装说明

## 安装到 Claude Code

### 方式 A：项目级（推荐，只对当前项目生效）

```bash
mkdir -p .claude/skills
cp -r design-image-gen-cc .claude/skills/design-image-gen
```

### 方式 B：全局（对所有项目生效）

```bash
mkdir -p ~/.claude/skills
cp -r design-image-gen-cc ~/.claude/skills/design-image-gen
```

## 配置 API Key

```bash
# 永久写入 shell 配置（推荐）
echo 'export ANTHROPIC_API_KEY="sk-ant-..."' >> ~/.zshrc
echo 'export JIMENG_API_KEY="your-jimeng-key"' >> ~/.zshrc
source ~/.zshrc

# 或临时设置（当前终端有效）
export ANTHROPIC_API_KEY="sk-ant-..."
export JIMENG_API_KEY="your-jimeng-key"
```

即梦 AI Key 申请：https://platform.jimeng.ai

## 安装依赖

```bash
pip install anthropic requests
```

## 使用方式

在 Claude Code 中，直接用自然语言描述需求：

```
帮我生图：设计一款运动饮料的产品海报，目标人群是年轻运动爱好者，
品牌色橙色和深蓝色，需要传达活力和专业感
```

Claude Code 会自动触发此 skill，执行完整流水线。

或者手动调用脚本：

```bash
python .claude/skills/design-image-gen/scripts/run_pipeline.py \
  --requirement "你的设计需求" \
  --count 4 \
  --size 1024x1024 \
  --output-dir ./my-designs
```

## 输出结构

```
./design-output/
├── prompts.json              # Claude 拆解的方向
├── generation_results.json   # 生图结果记录
├── report.md                 # 质量评估报告
├── 00_极简风.png
├── 01_赛博朋克风.png
├── 02_写实商业风.png
└── 03_插画风.png
```
