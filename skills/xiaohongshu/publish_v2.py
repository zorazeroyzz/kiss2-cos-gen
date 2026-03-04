import subprocess
from pathlib import Path

script_dir = Path.home() / ".openclaw/workspace/skills/xiaohongshu/scripts"
image_path = Path.home() / ".openclaw/workspace/xiaohongshu/pokemon_images/fire_starter.png"
title_file = Path.home() / ".openclaw/workspace/skills/xiaohongshu/title_service_v2.txt"
content_file = Path.home() / ".openclaw/workspace/skills/xiaohongshu/content_service_v2.txt"

# 读取
with open(title_file, 'r', encoding='utf-8') as f:
    title = f.read().strip()

with open(content_file, 'r', encoding='utf-8') as f:
    content = f.read().strip()

print(f"Title: {title}")

# 发布
cmd = [
    "python", str(script_dir / "cdp_publish.py"),
    "fill",
    "--title", title,
    "--content", content,
    "--images", str(image_path)
]

result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8')
print("Result:", result.stdout[-300:] if len(result.stdout) > 300 else result.stdout)
if result.stderr:
    print("Error:", result.stderr[-300:] if len(result.stderr) > 300 else result.stderr)
