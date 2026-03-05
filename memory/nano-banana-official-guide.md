# Nano Banana Pro (Gemini 3.1 Flash Image) 官方生图技巧

> 来源: Google 官方博客 "7 tips to get the most out of Nano Banana Pro"
> 日期: 2025-11-20
> 模型: Gemini 3 Pro Image (Nano Banana Pro)

---

## 一、提示词六大要素

完整提示词应包含以下元素：

### 1. Subject（主体）
谁在画面里？要具体描述。
- ✅ "a stoic robot barista with glowing blue optics"
- ✅ "a fluffy calico cat wearing a tiny wizard hat"
- ✅ "亲亲 cosplay Arona，浅蓝色短发"

### 2. Composition（构图）
怎么取景？什么角度？
- extreme close-up（特写）
- wide shot（广角）
- low angle shot（仰拍）
- portrait（人像）

### 3. Action（动作）
在做什么？动态描述。
- brewing a cup of coffee
- casting a magical spell
- mid-stride running through a field
- barefoot光脚，脚趾点击屏幕

### 4. Location（场景）
在哪里？环境描述。
- a futuristic cafe on Mars
- a cluttered alchemist's library
- a sun-drenched meadow at golden hour
- 漫展摄影棚

### 5. Style（风格）
什么美学风格？
- 3D animation
- film noir（黑色电影）
- watercolor painting（水彩画）
- photorealistic（照片级写实）
- 1990s product photography
- 真人cosplay，8K高清

### 6. Editing Instructions（编辑指令）
修改现有图片时要直接明确。
- change the man's tie to green
- remove the car in the background
- 把人物的脸换成图二的面部特征

---

## 二、高级参数（专业级控制）

| 参数类型 | 示例 | 用途 |
|---------|------|------|
| **画幅/比例** | "A 9:16 vertical poster"<br>"A cinematic 21:9 wide shot" | 定义输出尺寸 |
| **相机镜头** | "A low-angle shot with shallow depth of field (f/1.8)" | 控制景深 |
| **光线** | "Golden hour backlighting creating long shadows" | 氛围营造 |
| **调色** | "Cinematic color grading with muted teal tones" | 色彩风格 |
| **文字** | "The headline 'URBAN EXPLORER' in bold white sans-serif font at the top" | 图文排版 |
| **多图参考** | "Use Image A for pose, Image B for art style, Image C for background" | 多图融合 |

---

## 三、7大核心能力

### 1. 文字渲染
- 生成海报、图表、产品原型
- 支持多种语言的清晰可读文字

### 2. 世界知识
- 基于 Gemini 3 Pro 的准确知识
- 科学图表、历史场景更精准

### 3. 翻译本地化
- 多语言文本生成和翻译
- 适合国际市场物料制作

### 4. 工作室级控制
- 精确控制光线、相机角度、对焦、调色
- 专业摄影参数可用

### 5. 精准调整尺寸
- 支持 1K / 2K / 4K 分辨率
- 多种比例可选

### 6. 图像融合
- 支持 6-14 张图片混合（根据平台不同）
- 保持多角色一致性

### 7. 品牌一致性
- 保持品牌风格
- 应用到3D物体、服装、包装等

---

## 四、分步生成最佳实践（双图换脸）

当需要"保持A的脸 + B的服装姿势"时，推荐分步处理：

### Step 1: 生成角色底图
```
真人cosplay照片，Arona角色，浅蓝色短发波波头内侧粉色渐变，
蓝色眼睛，白色水手服配蓝色装饰，白色项圈带蓝色圆环，
发光的青绿色光环，barefoot光脚，脚趾点击屏幕姿势，
漫展摄影棚，8K高清
```

### Step 2: 编辑换脸
```
编辑这张照片，把人物的脸换成图二的面部特征，
保持图一的姿势、服装、发型、背景完全不变，
只改变脸部，确保替换后的脸与图二的脸部特征一致
```

**原理：** 分步处理比一次性双图输入更可控，脸部保真度更高。

---

## 五、官方承认的限制 ⚠️

> "While usually reliable, character consistency across edits may vary."

| 限制类型 | 说明 | 应对策略 |
|---------|------|---------|
| **小文字/精细细节** | 可能渲染不完美 | 放大检查，必要时后期修复 |
| **数据准确性** | 图表类需要人工核对 | 事实核查后再使用 |
| **翻译质量** | 可能有语法错误或文化差异 | 母语者审核 |
| **复杂编辑/图像混合** | 可能产生不自然瑕疵 | 多尝试几次选最佳 |
| **角色特征一致性** | 跨编辑的一致性可能有变化 | 分步生成更可控 |

---

## 六、最佳提示词模板

### Cosplay生成模板
```
[角色名] cosplay，[头发颜色/发型]，[眼睛颜色]，
[服装描述]，[配饰描述]，[特殊特征如光环/角等]，
[姿势/动作描述]，[场景/背景]，
真人coser，[光线/相机参数]，[分辨率]
```

### 示例1：Arona
```
Arona cosplay，浅蓝色短发波波头内侧粉色渐变，蓝色眼睛，
白色水手服配蓝色装饰，白色项圈带蓝色圆环，发光的青绿色光环，
barefoot光脚，脚趾点击屏幕姿势，全息界面特效，
漫展摄影棚，8K高清
```

### 示例2：对镜自拍
```
[角色名]对镜自拍，[服装描述]，[姿势描述]，
OPPO A5手机，垃圾手机画质，噪点，色偏，过曝，低像素，
动作和姿势参考图一致
```

---

## 七、常见错误与修正

| ❌ 错误写法 | ✅ 正确写法 | 原因 |
|-----------|-----------|------|
| "用图一的脸cos图二" | "Use Image A for the character's face, Image B for the pose and outfit" | 官方推荐明确分工 |
| 一次性双图输入 | 分步生成（先生成底图再换脸） | 脸部一致性更高 |
| 模糊的风格描述 | 具体的相机参数和光线 | 专业级控制 |
| 忽略负面约束 | 添加"NOT 改变面部特征"等约束 | 防止模型跑偏 |

---

## 参考资料

- [Google Nano Banana Pro 官方提示技巧](https://blog.google/products-and-platforms/products/gemini/prompting-tips-nano-banana-pro/)
- [Google AI Studio - Gemini 3.1 Flash Image](https://aistudio.google.com/models/gemini-3-1-flash-image)
- r/Bard NanoBanana 讨论区

---

## 更新记录

- 2026-03-06: 整理自 Google 官方博客，添加分步生成最佳实践
