# Prompt 工程指南

## 正向 Prompt 结构

```
[主体] [场景] [风格] [灯光] [质量词] [相机参数]
```

示例：
```
a sleek product poster for wireless headphones, minimalist white background,
floating in zero gravity, soft studio lighting with rim light,
masterpiece, ultra detailed, 8k, product photography, commercial style,
shot with Sony A7R IV, 85mm lens, shallow depth of field
```

## 质量词（必选，加在末尾）

- `masterpiece, best quality, ultra detailed`
- `photorealistic, ultra-high resolution, 8k UHD`
- `award winning photography, professional`

## 风格关键词库

| 风格 | 关键词 |
|------|--------|
| 极简 | minimalist, clean lines, white space, geometric, flat design |
| 赛博朋克 | cyberpunk, neon glow, dark atmosphere, holographic, futuristic |
| 写实商业 | photorealistic, commercial photography, studio lighting, product shot |
| 插画 | illustration, flat design, vector art, pastel colors, hand-drawn |
| 电影感 | cinematic, dramatic lighting, film grain, anamorphic lens, bokeh |
| 国风 | traditional Chinese art, ink wash, oriental aesthetics, brush strokes |

## 灯光关键词

- 自然光：`natural lighting, golden hour, soft daylight`
- 棚拍：`studio lighting, softbox, rim light, three-point lighting`
- 戏剧感：`dramatic lighting, chiaroscuro, volumetric light`
- 产品：`product photography lighting, clean background, specular highlight`

## 负向 Prompt（通用）

```
blurry, low quality, bad anatomy, watermark, signature, text, logo,
ugly, deformed, pixelated, oversaturated, bad proportions, extra limbs,
duplicate, mutated, out of frame, poorly drawn
```

## 需求拆解策略

| 需求类型 | 推荐拆解维度 |
|---------|------------|
| 产品海报 | 白底棚拍 / 场景融合 / 悬浮特写 / 品牌故事 |
| 品牌物料 | 现代极简 / 传统温暖 / 活力年轻 / 高端奢华 |
| 概念插画 | 写实风 / 扁平插画 / 厚涂艺术 / 像素风 |
| UI 概念 | Material Design / iOS 风 / 玻璃拟态 / 新拟物 |
| 空间设计 | 白天自然光 / 夜晚氛围 / 鸟瞰视角 / 人视角度 |
