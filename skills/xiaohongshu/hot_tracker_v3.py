#!/usr/bin/env python3
"""
小红书热点自动跟进系统 v3.0 - 简化版
使用命令行调用避免导入问题
"""
import os
import sys
import json
import time
import base64
import re
import subprocess
import urllib.request
from datetime import datetime
from pathlib import Path

# ==================== 配置 ====================
CONFIG = {
    "keywords": ["宝可梦", "二次元", "Switch2", "新游爆料"],
    "check_interval": 30,  # 分钟
    "max_daily_posts": 3,
    "min_likes_threshold": 100,
    "nb_api_url": "https://ai.ajiai.top/v1/chat/completions",
    "nb_api_key": "sk-bwisGwPWmVIrnf6dg7FZzgR9NWYC3Kt2t9tvi3Mjk8h1JOpj",
    "nb_model": "AJbanana3-4k"
}

SCRIPT_DIR = Path(__file__).parent
STATE_FILE = Path.home() / ".openclaw/workspace/xiaohongshu/tracker_state.json"

def load_state():
    """加载状态"""
    if STATE_FILE.exists():
        with open(STATE_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {
        "last_check": None,
        "posted_notes": [],
        "hot_cache": {},
        "daily_count": {"date": datetime.now().strftime("%Y-%m-%d"), "count": 0}
    }

def save_state(state):
    """保存状态"""
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(STATE_FILE, 'w', encoding='utf-8') as f:
        json.dump(state, f, ensure_ascii=False, indent=2)

def call_nanobanana(prompt):
    """调用 NanoBanana 生成图片"""
    url = CONFIG["nb_api_url"]
    api_key = CONFIG["nb_api_key"]
    
    data = {
        "model": CONFIG["nb_model"],
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.8,
        "top_p": 0.95
    }
    
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}"
    }
    
    try:
        req = urllib.request.Request(url, data=json.dumps(data).encode(), headers=headers, method='POST')
        with urllib.request.urlopen(req, timeout=120) as response:
            result = json.loads(response.read().decode())
            content = result['choices'][0]['message']['content']
            match = re.search(r'data:image/[^;]+;base64,([^)\"\']+)', content)
            if match:
                return base64.b64decode(match.group(1))
    except Exception as e:
        print(f"[ERROR] 生成图片失败: {e}")
    return None

def search_hot_feeds(keyword):
    """搜索热门内容 - 使用命令行调用"""
    print(f"[SEARCH] 搜索关键词: {keyword}")
    
    try:
        result = subprocess.run(
            ["python", str(SCRIPT_DIR / "scripts" / "cdp_publish.py"), 
             "search-feeds", "--keyword", keyword, "--sort-by", "最多点赞"],
            capture_output=True,
            text=True,
            encoding='utf-8',
            timeout=60
        )
        
        # 解析输出中的 JSON
        output = result.stdout
        
        # 查找 SEARCH_FEEDS_RESULT 部分
        if "SEARCH_FEEDS_RESULT:" in output:
            json_start = output.find("SEARCH_FEEDS_RESULT:") + len("SEARCH_FEEDS_RESULT:")
            json_str = output[json_start:].strip()
            data = json.loads(json_str)
            
            feeds = data.get("feeds", [])
            hot_items = []
            
            for feed in feeds[:10]:  # 只取前10条
                card = feed.get("noteCard", {})
                interact = card.get("interactInfo", {})
                
                likes = int(interact.get("likedCount", "0") or 0)
                comments = int(interact.get("commentCount", "0") or 0)
                
                if likes >= CONFIG["min_likes_threshold"] or comments >= 20:
                    hot_items.append({
                        "id": feed.get("id"),
                        "title": card.get("displayTitle", ""),
                        "likes": likes,
                        "comments": comments,
                        "keyword": keyword,
                        "author": card.get("user", {}).get("nickname", ""),
                        "type": detect_type(card.get("displayTitle", ""))
                    })
            
            hot_items.sort(key=lambda x: x["likes"] + x["comments"]*3, reverse=True)
            return hot_items[:3]  # 取前3个
            
    except Exception as e:
        print(f"[ERROR] 搜索失败: {e}")
    
    return []

def detect_type(title):
    """检测内容类型"""
    if any(w in title for w in ["爆料", "新", "消息", "传闻"]):
        return "news"
    elif any(w in title for w in ["攻略", "技巧", "教程", "怎么"]):
        return "guide"
    elif any(w in title for w in ["测评", "评测", "值不值", "体验"]):
        return "review"
    else:
        return "general"

def generate_content(hot_item):
    """生成内容"""
    templates = {
        "news": {
            "title": f"{hot_item['keyword']}新消息！{hot_item['title'][:20]}...",
            "content": f"刷到{hot_item['keyword']}新动态：\n\n{hot_item['title']}\n\n根据目前的消息：\n• 可能会有新玩法\n• 画面会有提升\n• 值得持续关注\n\n大家怎么看？",
            "topics": [hot_item["keyword"], f"{hot_item['keyword']}爆料", "游戏推荐"]
        },
        "guide": {
            "title": f"{hot_item['keyword']}攻略：{hot_item['title'][:15]}...",
            "content": f"整理了一下{hot_item['title'][:20]}的心得：\n\n• 新手建议先熟悉基础操作\n• 多尝试不同搭配\n• 记得关注活动奖励\n\n觉得有用的话点个赞～",
            "topics": [hot_item["keyword"], f"{hot_item['keyword']}攻略", "新手教程"]
        },
        "review": {
            "title": f"{hot_item['keyword']}实测：{hot_item['title'][:15]}...",
            "content": f"体验了{hot_item['title'][:20]}，简单说下感受：\n\n优点：\n• 内容丰富\n• 画面不错\n• 值得尝试\n\n缺点：\n• 还有优化空间\n\n总体来说值得一玩！",
            "topics": [hot_item["keyword"], "游戏测评", "体验分享"]
        },
        "general": {
            "title": f"刷到这个{hot_item['keyword']}内容，绝了！",
            "content": f"{hot_item['title']}\n\n真的忍不住想分享！\n\n{hot_item['keyword']}玩家懂的都懂\n\n评论区聊聊你的想法～",
            "topics": [hot_item["keyword"], "日常分享", "游戏生活"]
        }
    }
    
    t = templates.get(hot_item["type"], templates["general"])
    t["hot_item"] = hot_item
    return t

def publish_note(content_data, image_path=None):
    """发布笔记 - 使用命令行"""
    print(f"[PUBLISH] 准备发布: {content_data['title'][:30]}...")
    
    # 如果没有图片，使用一个默认图片
    if not image_path or not Path(image_path).exists():
        # 使用之前生成的AI图或下载一个默认图
        img_dir = Path.home() / ".openclaw/workspace/xiaohongshu/pokemon_images"
        if img_dir.exists():
            pngs = list(img_dir.glob("*.png"))
            if pngs:
                image_path = pngs[0]
                print(f"[INFO] 使用默认图片: {image_path}")
    
    if not image_path or not Path(image_path).exists():
        print("[ERROR] 没有可用的图片，无法发布")
        return False
    
    # 构建命令 - 使用 fill 命令的正确格式
    cmd = [
        "python", str(SCRIPT_DIR / "scripts" / "cdp_publish.py"),
        "fill",
        "--title", content_data["title"],
        "--content", content_data["content"],
        "--images", str(image_path)
    ]
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', timeout=180)
        
        if "FILL_STATUS: READY_TO_PUBLISH" in result.stdout:
            print("[OK] 内容已填写，准备发布")
            
            # 点击发布
            click_result = subprocess.run(
                ["python", str(SCRIPT_DIR / "scripts" / "cdp_publish.py"), "click-publish"],
                capture_output=True,
                text=True,
                encoding='utf-8',
                timeout=60
            )
            
            if "PUBLISH_STATUS: PUBLISHED" in click_result.stdout or "published" in click_result.stdout.lower():
                print("[OK] 发布成功！")
                return True
            else:
                print(f"[WARN] 点击发布结果: {click_result.stdout[:200]}")
                return False
        else:
            print(f"[ERROR] 填写内容失败: {result.stderr[:200]}")
            return False
            
    except Exception as e:
        print(f"[ERROR] 发布失败: {e}")
        return False

def run_once():
    """执行一轮检查"""
    print(f"\n{'='*60}")
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 开始热点监控")
    print(f"{'='*60}")
    
    state = load_state()
    
    # 检查今日限额
    today = datetime.now().strftime("%Y-%m-%d")
    if state["daily_count"]["date"] != today:
        state["daily_count"] = {"date": today, "count": 0}
    
    if state["daily_count"]["count"] >= CONFIG["max_daily_posts"]:
        print(f"[WARN] 今日已发{state['daily_count']['count']}条，达到上限")
        return
    
    found_new = False
    
    for keyword in CONFIG["keywords"]:
        print(f"\n[CHECK] 关键词: {keyword}")
        hot_items = search_hot_feeds(keyword)
        
        if not hot_items:
            print(f"[INFO] {keyword} 暂无热点")
            continue
        
        for item in hot_items:
            posted_ids = [n.get("id") for n in state["posted_notes"]]
            
            if item["id"] not in posted_ids:
                print(f"\n[HOT] 发现新热点: {item['title'][:40]}...")
                print(f"      👍{item['likes']} 💬{item['comments']} 类型:{item['type']}")
                
                # 生成内容
                content = generate_content(item)
                
                # 生成图片 (暂时跳过，网络问题)
                print("[GEN] 跳过图片生成，使用纯文字")
                image_path = None
                
                # 发布
                if publish_note(content, image_path):
                    state["daily_count"]["count"] += 1
                    state["posted_notes"].append({
                        "id": item["id"],
                        "title": content["title"],
                        "time": datetime.now().isoformat()
                    })
                    save_state(state)
                    found_new = True
                    print(f"[OK] 发布成功！今日已发: {state['daily_count']['count']}/{CONFIG['max_daily_posts']}")
                    
                    if state["daily_count"]["count"] >= CONFIG["max_daily_posts"]:
                        print("[INFO] 达到今日上限，停止")
                        break
                else:
                    print("[ERROR] 发布失败")
        
        if state["daily_count"]["count"] >= CONFIG["max_daily_posts"]:
            break
    
    if not found_new:
        print("\n[INFO] 未发现新的可跟进热点")
    
    state["last_check"] = datetime.now().isoformat()
    save_state(state)
    
    print(f"\n{'='*60}")
    print(f"[DONE] 本轮检查完成")
    print(f"{'='*60}\n")

if __name__ == "__main__":
    run_once()
