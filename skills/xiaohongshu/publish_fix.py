import subprocess
import sys
from pathlib import Path

# 读取内容
title_file = Path.home() / ".openclaw/workspace/skills/xiaohongshu/title_service.txt"
content_file = Path.home() / ".openclaw/workspace/skills/xiaohongshu/content_service.txt"
image_path = Path.home() / ".openclaw/workspace/xiaohongshu/pokemon_images/fire_starter.png"
script_dir = Path.home() / ".openclaw/workspace/skills/xiaohongshu/scripts"

with open(title_file, 'r', encoding='utf-8') as f:
    title = f.read().strip()

with open(content_file, 'r', encoding='utf-8') as f:
    content = f.read().strip()

print(f"Title: {title}")
print(f"Content length: {len(content)}")

# 发布
cmd = [
    "python", str(script_dir / "cdp_publish.py"),
    "fill",
    "--title", title,
    "--content", content,
    "--images", str(image_path)
]

result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8')
print("STDOUT:", result.stdout[-500:] if len(result.stdout) > 500 else result.stdout)
print("STDERR:", result.stderr[-500:] if len(result.stderr) > 500 else result.stderr)
print("Return code:", result.returncode)
