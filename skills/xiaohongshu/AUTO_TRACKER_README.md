# 小红书热点自动跟进系统

监控热点话题 → AI生成内容 → 自动配图 → 自动发布

## 🚀 快速开始

### 1. 确保前置条件
- ✅ 小红书 skill 已安装
- ✅ Chrome 浏览器已登录小红书
- ✅ NanoBanana API 已配置

### 2. 启动方式

**方式A：手动运行一次**
```bash
# Windows
.\start_tracker.bat --once

# Mac/Linux
./start_tracker.sh --once
```

**方式B：持续自动运行**
```bash
# Windows
.\start_tracker.bat

# Mac/Linux
./start_tracker.sh
```

### 3. 配置自定义

编辑 `auto_hot_tracker.py` 中的 `CONFIG`：

```python
CONFIG = {
    "keywords": ["宝可梦", "二次元", "Switch2"],  # 监控的关键词
    "check_interval": 30,  # 检查间隔（分钟）
    "max_daily_posts": 3,  # 每天最多发几条
    "min_likes_threshold": 100  # 判定为热点的点赞数门槛
}
```

## 📋 工作流程

```
每30分钟执行一次：
  ├─ 搜索关键词（宝可梦/二次元/Switch2...）
  ├─ 分析热门笔记（点赞>100 or 评论>20）
  ├─ 检测是否已发布过
  ├─ 生成内容标题+正文
  ├─ AI生成配图
  └─ 自动发布到小红书
```

## 📁 文件说明

| 文件 | 说明 |
|------|------|
| `auto_hot_tracker.py` | 主程序 |
| `start_tracker.bat` | Windows启动脚本 |
| `start_tracker.sh` | Mac/Linux启动脚本 |
| `tracker_state.json` | 状态记录（自动创建）|
| `auto_images/` | 自动生成的配图 |

## ⚠️ 注意事项

1. **每日限额**：默认每天最多发3条，防止被封号
2. **Chrome必须保持运行**：浏览器要一直开着
3. **热点判定**：点赞>100 或 评论>20 才算热点
4. **已发布去重**：同一热点不会重复发布

## 🛠️ 高级用法

### 添加到系统定时任务

**Windows (任务计划程序)**：
```bash
schtasks /create /tn "XHS_HotTracker" /tr "C:\path\to\start_tracker.bat --once" /sc hourly
```

**Mac/Linux (crontab)**：
```bash
# 每小时运行一次
0 * * * * /path/to/start_tracker.sh --once
```

### 作为 OpenClaw Heartbeat

编辑 `HEARTBEAT.md`：
```markdown
## 小红书热点监控
- 每30分钟检查热点
- 发现热点自动生成内容并发布
```

然后配置 cron：
```bash
openclaw cron add --name xhs-tracker --interval "*/30 * * * *" --command "cd skills/xiaohongshu && python auto_hot_tracker.py --once"
```

## 📝 自定义内容模板

在 `generate_content()` 方法中修改：

```python
content_db = {
    "news": {
        "templates": [
            "你的标题模板{title}",
            "另一个模板{keyword}"
        ],
        "points": ["要点1", "要点2", "要点3"]
    }
}
```

## 🎯 效果示例

当监控到「宝可梦30周年」成为热点时：

1. 系统自动搜索到相关热门笔记
2. 检测到点赞数>100，判定为热点
3. 生成内容：
   - 标题：「宝可梦30周年了！这些回忆你还记得吗？」
   - 正文：整理历年经典游戏+个人感想
   - 配图：AI生成宝可梦风格图
4. 自动发布到小红书

## 🐛 故障排除

**Q: 提示浏览器未连接**
A: 确保 Chrome 在 9222 端口运行，且已登录小红书

**Q: 图片生成失败**
A: 检查 NB_API_KEY 是否有效

**Q: 发布失败**
A: 检查小红书是否被风控，降低发布频率

## 📊 状态查看

查看 `tracker_state.json`：
```json
{
  "last_check": "2026-03-01T12:00:00",
  "posted_notes": [...],
  "daily_count": {"date": "2026-03-01", "count": 2}
}
```
