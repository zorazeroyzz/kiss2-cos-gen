---
name: kiss2-cos-gen
description: 使用亲亲的面部特征生成不同cosplay角色的AI图像。当用户想要用亲亲的脸生成动漫/游戏角色cosplay时使用此skill。
---

# Kiss2 Cos Gen

## Overview

用亲亲的面部特征生成各种cosplay角色的AI图像。保持脸部一致性，换装换造型。

基于 Google Nano Banana Pro (Gemini 3.1 Flash Image) 最佳实践。

## Usage

### 基本用法

使用 `scripts/generate_cos.py` 脚本：

```bash
python scripts/generate_cos.py "角色描述" 输出路径
```

示例：
```bash
python scripts/generate_cos.py "蕾姆cosplay，蓝发女仆装" rem.jpg
python scripts/generate_cos.py "时雨羽衣，紫色双马尾" uiha.jpg
```

### 双图模式（面部+角色参考）

```bash
python scripts/generate_cos.py "提示词" 输出路径 角色参考图
```

示例：
```bash
python scripts/generate_cos.py "用图一女孩的脸cos图二Arona" arona.jpg /path/to/arona_ref.png
```

### 多角色批量生成

```bash
python scripts/batch_generate.py 角色列表文件
```

---

## 核心技巧（Google 官方指南）

### ✅ 推荐方案：分步生成（最佳脸部一致性）

**Step 1**: 生成高质量角色底图（服装姿势）
```bash
python scripts/generate_cos.py "Arona cosplay，浅蓝色短发波波头，白色水手服，蓝色眼睛， barefoot光脚，脚趾点击屏幕姿势，真人coser，漫展摄影棚" step1.png
```

**Step 2**: 编辑模式换脸（保持服装姿势，只换脸）
```bash
python scripts/generate_cos.py "编辑这张照片，把人物的脸换成图二的面部特征，保持图一的姿势、服装、发型、背景完全不变，只改变脸部" final.png 角色参考图
```

**原理：** 分步处理比一次性双图输入更可控，脸部保真度更高。

---

## 提示词模板

### 普通cosplay（非对镜拍）

**正确写法（官方推荐格式）：**
```
Use Image A for the character's face,
Image B for the pose and outfit,
真人写实风格，漫展摄影棚
```

**示例：**
```
用图一女孩的面部特征，cos图二Arona角色的服装和姿势，
保持图一的脸部完全不变，只换装，真人cosplay照片
```

**要点：**
- 明确定义每张图的角色（Google 官方推荐写法）
- Image A = 面部参考，Image B = 服装/姿势参考
- 强调"保持图一的面部完全不变"

### 对镜自拍

**正确写法：**
```
用图一女孩的脸cos[角色名]对镜自拍，[服装描述]，[姿势描述]，
OPPO A5手机，垃圾手机画质，动作和姿势参考图一致
```

**要点：**
- 必须包含"OPPO A5手机"
- 必须包含"垃圾手机画质"或"手机画质，噪点，色偏"
- 姿势必须和参考图一致

---

## ⚠️ 已知限制（Google 官方说明）

> "Character features: While usually reliable, character consistency across edits may vary."
> 
> 角色一致性在跨编辑时可能变化，这是 NB2 的已知限制。

**应对策略：**
1. **分步生成** 比 **一次性双图** 更可控
2. **单图+文字描述** 脸部保真度最高（但服装细节可能不准）
3. **多尝试几次** 选最佳结果

---

## 特殊规则

### 对镜自拍
当生成**对镜拍**时：
- 必须使用 **OPPO A5 手机**
- 必须使用 **垃圾手机画质**（噪点、色偏、过曝、低像素）
- 参考图：`references/mirror_style_ref.jpg`
- 姿势：手机挡脸、盘腿坐或站立、一手拿手机一手做手势

### 普通cosplay
非对镜拍时：
- 正常高清画质
- 无需手机元素
- 保持面部特征即可

---

## Resources

### scripts/
- `generate_cos.py` - 单角色生成，支持双图模式
- `batch_generate.py` - 批量生成

### references/
- `face_profile.md` - 亲亲面部特征详细描述
- `face_ref.jpg` - 亲亲面部参考图
- `mirror_style_ref.jpg` - 对镜自拍风格参考

---

## 参考资料

- [Google Nano Banana Pro 官方提示技巧](https://blog.google/products-and-platforms/products/gemini/prompting-tips-nano-banana-pro/)
- r/Bard NanoBanana 讨论区

---

## 搜索能力说明

> 当 web_search / web_fetch 工具不可用时（代理/网络问题），
> 使用 browser 工具通过 Chrome 浏览器进行搜索。
> 
> **核心原则：搜索能力故障时必须立即修复或切换备用方案！**
