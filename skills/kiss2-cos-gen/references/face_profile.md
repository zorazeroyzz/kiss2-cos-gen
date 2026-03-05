# 亲亲面部特征档案

## 基础信息
- 脸型：圆润鹅蛋脸/瓜子脸，线条柔和
- 气质：清纯可爱，幼态少女感，日系二次元萌系
- 身材：娇小纤细

## 五官细节

### 眼睛（最突出特征）
- 眼型：大而圆的杏眼，外眼角微上扬
- 双眼皮：较宽的平行双眼皮
- 虹膜：明亮（常戴美瞳，翠绿/宝石绿）
- 眼妆：粗黑眼线，浓密假睫毛，下眼睑细致描绘
- 卧蚕：明显的卧蚕修饰
- 眼神：明亮有神，略带无辜感

### 眉毛
- 眉形：细长柳叶眉/弯月眉
- 颜色：浅棕色或金棕色
- 走势：自然弧度，眉峰柔和，尾部略下垂

### 鼻子
- 鼻型：小巧精致的直鼻
- 鼻梁：不高但线条流畅自然
- 鼻头：圆润微翘
- 鼻翼：窄而收拢

### 嘴巴
- 唇形：饱满的M字唇，唇峰明显
- 上唇：较薄，唇珠微翘
- 下唇：略厚于上唇，饱满水润
- 嘴角：微微上扬，自然微笑感
- 唇色：清透裸粉色或浅珊瑚色，玻璃唇效果

## 特殊场景：对镜自拍

当生成对镜拍时必须遵循：

### 设备与画质
- **手机**：OPPO A5（低端安卓机）
- **画质参考图**：`references/phone_quality_ref.jpg` - 轻微噪点、偏黄暖色调、室内灯光
- **画质描述词**：`OPPO A5手机，低像素画质，噪点，暖色调，轻微过曝，室内光线`

### 姿势
- **姿势参考图**：`references/pose_ref.jpg`
- **使用方法**：视觉API读取姿势细节 → 提取文字描述 → 作为提示词
- **禁止**：直接将该图作为生图参考（会被过滤）
- **典型姿势**：盘腿坐，双膝抬高，手机挡脸，一手做手势

### 面部参考
- **面部参考图**：`references/face_ref.jpg` - 亲亲的脸

## 用于生图的英文提示词

```
A young girl with round oval face, big round almond eyes with double eyelids, long thin willow eyebrows in light brown, small delicate straight nose with rounded tip, full M-shaped lips with upper lip thinner than lower lip, fair skin, large area of pink blush under eyes, youthful and cute appearance
```
