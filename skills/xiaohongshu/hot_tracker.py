#!/usr/bin/env python3
"""
小红书热点自动跟进系统
监控热点 → 生成内容 → 自动发布
"""
import os
import json
import time
import schedule
from datetime import datetime
from pathlib import Path

# 配置
HOT_KEYWORDS = ["宝可梦", "二次元", "Switch2", "游戏推荐", "新游爆料"]
CHECK_INTERVAL = 30  # 每30分钟检查一次
MAX_DAILY_POSTS = 3  # 每天最多发3条

class XHSAutoTracker:
    """热点自动跟进器"""
    
    def __init__(self):
        self.state_file = Path.home() / ".openclaw" / "workspace" / "xhs_tracker_state.json"
        self.state = self.load_state()
        self.today_posts = 0
        
    def load_state(self):
        """加载状态"""
        if self.state_file.exists():
            with open(self.state_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {
            "checked_keywords": {},
            "posted_topics": [],
            "hot_trends": []
        }
    
    def save_state(self):
        """保存状态"""
        with open(self.state_file, 'w', encoding='utf-8') as f:
            json.dump(self.state, f, ensure_ascii=False, indent=2)
    
    def check_hot_trends(self, keyword):
        """检查某个关键词的热点"""
        print(f"[{datetime.now().strftime('%H:%M')}] 检查关键词: {keyword}")
        
        # 这里调用小红书 skill 的搜索功能
        # 返回最新的热门笔记和话题
        # 简化版：检测是否有新出现的爆款内容
        
        # 模拟检测到热点
        new_trends = []
        
        # TODO: 集成 cdp_publish.py 的搜索功能
        # 检测点赞数激增、评论多的内容
        
        return new_trends
    
    def generate_content(self, trend):
        """根据热点生成内容"""
        
        content_templates = {
            "宝可梦": {
                "titles": [
                    "刚发现这个宝可梦新玩法，绝了！🔥",
                    "宝可梦玩家集合！这个新技巧你必须知道",
                    "{topic} 真的太香了，附攻略"
                ],
                "topics": ["宝可梦", "宝可梦攻略", "Switch游戏", "游戏推荐"]
            },
            "二次元": {
                "titles": [
                    "二次元狂喜！{topic} 来了",
                    "谁懂啊，这个真的绝了",
                    "刚入坑，这也太{topic}了吧"
                ],
                "topics": ["二次元", "动漫", "cosplay", "谷子"]
            },
            "游戏": {
                "titles": [
                    "新游测评：{topic} 值不值得买？",
                    "这个游戏太上头了！{topic}",
                    "Switch2新作爆料，{topic}"
                ],
                "topics": ["游戏推荐", "Switch2", "新游爆料", "游戏测评"]
            }
        }
        
        # 根据热点类型选择模板
        category = trend.get("category", "游戏")
        template = content_templates.get(category, content_templates["游戏"])
        
        # 生成内容
        title = template["titles"][0].format(topic=trend.get("title", "新发现"))
        content = f"刷到{trend.get('title', '这个')}，赶紧来分享！\n\n{trend.get('summary', '具体内容见图片')}\n\n大家觉得怎么样？评论区聊聊～"
        
        return {
            "title": title,
            "content": content,
            "topics": template["topics"]
        }
    
    def auto_publish(self, content_data, images=None):
        """自动发布"""
        if self.today_posts >= MAX_DAILY_POSTS:
            print(f"[WARN] 今日已发{self.today_posts}条，达到上限")
            return False
        
        # 调用小红书 skill 发布
        print(f"[PUBLISH] 准备发布: {content_data['title'][:30]}...")
        
        # 生成发布命令
        # 简化版：写入文件，后续读取发布
        post_file = Path.home() / ".openclaw" / "workspace" / "xhs_queue" / f"post_{int(time.time())}.json"
        post_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(post_file, 'w', encoding='utf-8') as f:
            json.dump(content_data, f, ensure_ascii=False, indent=2)
        
        self.today_posts += 1
        print(f"[OK] 已加入发布队列: {post_file}")
        return True
    
    def run_check(self):
        """执行一次检查"""
        print(f"\n{'='*50}")
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M')}] 开始热点监控")
        print(f"{'='*50}")
        
        new_hot_found = False
        
        for keyword in HOT_KEYWORDS:
            trends = self.check_hot_trends(keyword)
            
            for trend in trends:
                # 检查是否已经发过
                if trend["id"] not in self.state["posted_topics"]:
                    print(f"[HOT] 发现新热点: {trend['title']}")
                    
                    # 生成内容
                    content = self.generate_content(trend)
                    
                    # 自动发布
                    if self.auto_publish(content):
                        self.state["posted_topics"].append(trend["id"])
                        new_hot_found = True
                        
        if not new_hot_found:
            print("[INFO] 未发现新的可跟进热点")
        
        self.save_state()
        print(f"[DONE] 检查完成，今日已发: {self.today_posts}/{MAX_DAILY_POSTS}")
    
    def run_scheduler(self):
        """启动定时调度"""
        print("🚀 热点自动跟进系统启动")
        print(f"监控关键词: {', '.join(HOT_KEYWORDS)}")
        print(f"检查间隔: {CHECK_INTERVAL}分钟")
        print(f"每日上限: {MAX_DAILY_POSTS}条")
        print("="*50)
        
        # 每30分钟检查一次
        schedule.every(CHECK_INTERVAL).minutes.do(self.run_check)
        
        # 立即执行一次
        self.run_check()
        
        # 持续运行
        while True:
            schedule.run_pending()
            time.sleep(60)

if __name__ == "__main__":
    tracker = XHSAutoTracker()
    tracker.run_scheduler()
