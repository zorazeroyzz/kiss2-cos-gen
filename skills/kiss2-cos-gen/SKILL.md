---
name: kiss2-cos-gen
description: 使用亲亲的面部特征生成不同cosplay角色的AI图像。当用户想要用亲亲的脸生成动漫/游戏角色cosplay时使用此skill。
---

# Kiss2 Cos Gen

## Overview

用亲亲的面部特征生成各种cosplay角色的AI图像。保持脸部一致性，换装换造型。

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

### 多角色批量生成

```bash
python scripts/batch_generate.py 角色列表文件
```

## 亲亲面部特征参考

参见 [references/face_profile.md](references/face_profile.md) 获取详细的面部特征描述。

## 提示词模板

### 普通cosplay（非对镜拍）

**正确写法：**
```
用图一角色的脸cos图二的[角色名]，[角色服装描述]，[动作描述]，动作和图二一致，真人写实风格
```

**示例：**
```
用图一女孩的脸cos图二阿罗娜，蓝白连帽外套，伸手触碰屏幕姿势，动作和图二一致，真人写实风格
```

**要点：**
- 明确指定"用图一的脸cos图二的角色"
- 描述角色服装特征
- 描述动作，并强调"动作和图二一致"
- 指定"真人写实风格"

### 对镜自拍

**正确写法：**
```
用图一角色的脸cos[角色名]对镜自拍，[服装描述]，[姿势描述]，OPPO A5手机，垃圾手机画质，动作和姿势参考图一致
```

**要点：**
- 必须包含"OPPO A5手机"
- 必须包含"垃圾手机画质"或"手机画质，噪点，色偏"
- 姿势必须和参考图一致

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

## Resources

### scripts/
- `generate_cos.py` - 单角色生成
- `batch_generate.py` - 批量生成

### references/
- `face_profile.md` - 亲亲面部特征详细描述
