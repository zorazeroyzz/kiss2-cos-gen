import os
import json
import base64
import urllib.request
import re

url = "https://ai.ajiai.top/v1/chat/completions"
api_key = "sk-bwisGwPWmVIrnf6dg7FZzgR9NWYC3Kt2t9tvi3Mjk8h1JOpj"

prompt = "A cute AI assistant robot mascot, friendly and helpful appearance, blue and orange colors, holding a claw tool, digital tech background with code and network lines, modern flat design style, suitable for a tech service poster, high quality illustration"

data = {
    "model": "AJbanana3-4k",
    "messages": [{"role": "user", "content": prompt}],
    "temperature": 0.8,
    "top_p": 0.95
}

headers = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {api_key}"
}

output_path = os.path.expanduser("~/.openclaw/workspace/xiaohongshu/openclaw_service.png")

try:
    req = urllib.request.Request(url, data=json.dumps(data).encode(), headers=headers, method='POST')
    with urllib.request.urlopen(req, timeout=120) as response:
        result = json.loads(response.read().decode())
        content = result['choices'][0]['message']['content']
        match = re.search(r'data:image/[^;]+;base64,([^)\"\']+)', content)
        if match:
            with open(output_path, 'wb') as f:
                f.write(base64.b64decode(match.group(1)))
            print(f"[OK] 图片已生成: {output_path}")
        else:
            print("[FAIL] 未找到图片数据")
except Exception as e:
    print(f"[ERROR] {e}")
