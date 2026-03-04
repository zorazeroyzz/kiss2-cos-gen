#!/usr/bin/env python3
"""
小红书热点自动跟进系统 v2.0
功能：监控热点 → AI生成内容 → 自动配图 → 自动发布
"""
import os
import sys
import json
import time
import base64
import re
import urllib.request
from datetime import datetime
from pathlib import Path

# 添加脚本目录到路径
sys.path.insert(0, str(Path(__file__).parent / "scripts"))

from cdp_publish import XiaohongshuPublisher

# ==================== 配置 ====================
CONFIG = {
    "keywords": ["宝可梦", "二次元", "Switch2", "新游爆料"],
    "check_interval": 30,  # 分钟
    "max_daily_posts": 3,
    "min_likes_threshold": 100,  # 热点判定：点赞数超过100
    "nb_api_url": "https://ai.ajiai.top/v1/chat/completions",
    "nb_api_key": "sk-bwisGwPWmVIrnf6dg7FZzgR9NWYC3Kt2t9tvi3Mjk8h1JOpj",
    "nb_model": "AJbanana3-4k"
}

class HotTrendTracker:
    """热点追踪器"""
    
    def __init__(self):
        self.state_file = Path.home() / ".openclaw/workspace/xiaohongshu/tracker_state.json"
        self.state = self._load_state()
        self.client = None
        self._init_browser()
        
    def _init_browser(self):
        """初始化浏览器连接"""
        try:
            self.client = XiaohongshuPublisher()
            self.client.connect()
            self.client.check_login()
            print("[OK] 浏览器连接成功")
        except Exception as e:
            print(f"[WARN] 浏览器连接失败: {e}")
            self.client = None
    
    def _load_state(self):
        """加载状态"""
        if self.state_file.exists():
            with open(self.state_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {
            "last_check": None,
            "posted_notes": [],
            "hot_cache": {},
            "daily_count": {"date": datetime.now().strftime("%Y-%m-%d"), "count": 0}
        }
    
    def _save_state(self):
        """保存状态"""
        with open(self.state_file, 'w', encoding='utf-8') as f:
            json.dump(self.state, f, ensure_ascii=False, indent=2)
    
    def _call_nanobanana(self, prompt):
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
    
    def search_hot_feeds(self, keyword):
        """搜索热门内容"""
        if not self.client:
            print("[ERROR] 浏览器未连接")
            return []
        
        print(f"[SEARCH] 搜索关键词: {keyword}")
        
        # 使用 cdp_publish 搜索
        feeds = self.client.search_feeds(keyword, sort_by="general")
        
        hot_items = []
        for feed in feeds.get("feeds", []):
            card = feed.get("noteCard", {})
            interact = card.get("interactInfo", {})
            
            likes = int(interact.get("likedCount", "0") or 0)
            comments = int(interact.get("commentCount", "0") or 0)
            
            # 判定为热点：点赞>100 或 评论>20
            if likes >= CONFIG["min_likes_threshold"] or comments >= 20:
                hot_items.append({
                    "id": feed.get("id"),
                    "title": card.get("displayTitle", ""),
                    "likes": likes,
                    "comments": comments,
                    "keyword": keyword,
                    "author": card.get("user", {}).get("nickname", ""),
                    "type": self._detect_type(card.get("displayTitle", ""))
                })
        
        # 按热度排序
        hot_items.sort(key=lambda x: x["likes"] + x["comments"]*3, reverse=True)
        return hot_items[:5]  # 取前5个
    
    def _detect_type(self, title):
        """检测内容类型"""
        if any(w in title for w in ["爆料", "新", "消息", "传闻"]):
            return "news"
        elif any(w in title for w in ["攻略", "技巧", "教程", "怎么"]):
            return "guide"
        elif any(w in title for w in ["测评", "评测", "值不值", "体验"]):
            return "review"
        else:
            return "general"
    
    def generate_content(self, hot_item):
        """根据热点生成内容"""
        
        content_db = {
            "news": {
                "templates": [
                    "刚刷到{title}，赶紧来分享！🔥\n\n根据爆料：\n{points}\n\n大家觉得可信度怎么样？",
                    "{keyword}新消息！{title}\n\n整理了一下重点：\n{points}\n\n期待值拉满！"
                ],
                "points": ["据说会有新机制", "画面会有大提升", "可能支持跨平台联机"]
            },
            "guide": {
                "templates": [
                    "{title} 攻略来了！\n\n整理了几点心得：\n{points}\n\n觉得有用的话点个赞～",
                    "新手必看！{title}\n\n{points}\n\n有问题评论区问我"
                ],
                "points": ["开局建议选草系", "前期多抓几只备用", "记得每天领奖励"]
            },
            "review": {
                "templates": [
                    "{title} 体验报告\n\n优点：\n{points}\n\n缺点：\n{cons}\n\n总结：值得一试！",
                    "实测{title}\n\n{points}\n\n适合人群：{audience}"
                ],
                "points": ["画质确实提升不少", "玩法比前作丰富", "剧情代入感强"],
                "cons": ["偶尔有掉帧", "加载时间稍长"],
                "audience": "喜欢探索的玩家"
            },
            "general": {
                "templates": [
                    "刷到{title}，这也太{emotion}了吧！\n\n{comment}",
                    "谁懂啊，{title}\n\n{comment}"
                ],
                "emotion": "绝",
                "comment": "真的忍不住想分享"
            }
        }
        
        db = content_db.get(hot_item["type"], content_db["general"])
        template = db["templates"][0]
        
        # 填充内容
        content = template.format(
            title=hot_item["title"][:20],
            keyword=hot_item["keyword"],
            points="\n".join([f"• {p}" for p in db.get("points", [])[:3]]),
            emotion=db.get("emotion", "赞"),
            comment=db.get("comment", "")
        )
        
        # 生成标题
        title_templates = [
            f"刚发现{hot_item['keyword']}新热点，{hot_item['title'][:15]}...",
            f"{hot_item['keyword']}玩家集合！{hot_item['title'][:15]}",
            f"刷到这个{hot_item['keyword']}内容，绝了！"
        ]
        
        return {
            "title": title_templates[0],
            "content": content,
            "topics": [hot_item["keyword"], f"{hot_item['keyword']}攻略", "游戏推荐"],
            "hot_item": hot_item
        }
    
    def generate_image(self, content_data):
        """生成配图"""
        prompt_map = {
            "宝可梦": "A Pokemon fan art illustration, colorful, vibrant, anime style, high quality",
            "二次元": "Anime style artwork, colorful illustration, Japanese anime aesthetic, detailed",
            "Switch2": "Nintendo Switch 2 gaming concept art, futuristic console design, vibrant colors",
            "游戏": "Gaming screenshot or artwork, colorful, dynamic composition, video game style"
        }
        
        keyword = content_data["hot_item"]["keyword"]
        prompt = prompt_map.get(keyword, prompt_map["游戏"])
        
        print(f"[GEN] 生成配图: {keyword}")
        image_data = self._call_nanobanana(prompt)
        
        if image_data:
            output_path = Path.home() / f".openclaw/workspace/xiaohongshu/auto_images/{int(time.time())}.png"
            output_path.parent.mkdir(parents=True, exist_ok=True)
            with open(output_path, 'wb') as f:
                f.write(image_data)
            print(f"[OK] 图片已保存: {output_path}")
            return str(output_path)
        return None
    
    def auto_publish(self, content_data, image_path=None):
        """自动发布"""
        # 检查今日限额
        today = datetime.now().strftime("%Y-%m-%d")
        if self.state["daily_count"]["date"] != today:
            self.state["daily_count"] = {"date": today, "count": 0}
        
        if self.state["daily_count"]["count"] >= CONFIG["max_daily_posts"]:
            print(f"[WARN] 今日已发{self.state['daily_count']['count']}条，达到上限")
            return False
        
        if not self.client:
            print("[ERROR] 浏览器未连接，无法发布")
            return False
        
        print(f"[PUBLISH] 准备发布: {content_data['title'][:30]}...")
        
        # 使用 cdp_publish 发布
        try:
            self.client.publish_note(
                title=content_data["title"],
                content=content_data["content"],
                image_paths=[image_path] if image_path else [],
                topics=content_data["topics"]
            )
            
            self.state["daily_count"]["count"] += 1
            self.state["posted_notes"].append({
                "id": content_data["hot_item"]["id"],
                "title": content_data["title"],
                "time": datetime.now().isoformat()
            })
            self._save_state()
            
            print(f"[OK] 发布成功！今日已发: {self.state['daily_count']['count']}/{CONFIG['max_daily_posts']}")
            return True
            
        except Exception as e:
            print(f"[ERROR] 发布失败: {e}")
            return False
    
    def run_once(self):
        """执行一轮检查"""
        print(f"\n{'='*60}")
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 开始热点监控")
        print(f"{'='*60}")
        
        found_new = False
        
        for keyword in CONFIG["keywords"]:
            print(f"\n[CHECK] 关键词: {keyword}")
            hot_items = self.search_hot_feeds(keyword)
            
            for item in hot_items:
                # 检查是否已发布过
                if item["id"] not in [n["id"] for n in self.state["posted_notes"]]:
                    print(f"[HOT] 发现新热点: {item['title'][:30]}... (👍{item['likes']} 💬{item['comments']})")
                    
                    # 生成内容
                    content = self.generate_content(item)
                    
                    # 生成图片
                    image_path = self.generate_image(content)
                    
                    # 发布
                    if self.auto_publish(content, image_path):
                        found_new = True
                        time.sleep(5)  # 间隔5秒，避免太频繁
                        
        if not found_new:
            print("\n[INFO] 未发现新的可跟进热点")
        
        print(f"\n{'='*60}")
        print(f"[DONE] 本轮检查完成")
        print(f"{'='*60}\n")
        
        self.state["last_check"] = datetime.now().isoformat()
        self._save_state()
    
    def run_loop(self):
        """持续运行"""
        print("🚀 小红书热点自动跟进系统启动")
        print(f"监控关键词: {', '.join(CONFIG['keywords'])}")
        print(f"检查间隔: {CONFIG['check_interval']}分钟")
        print(f"每日上限: {CONFIG['max_daily_posts']}条")
        print("="*60)
        
        # 首次执行
        self.run_once()
        
        # 定时循环
        while True:
            time.sleep(CONFIG["check_interval"] * 60)
            self.run_once()

if __name__ == "__main__":
    tracker = HotTrendTracker()
    
    # 命令行参数支持
    if len(sys.argv) > 1 and sys.argv[1] == "--once":
        tracker.run_once()  # 只运行一次
    else:
        tracker.run_loop()  # 持续运行
