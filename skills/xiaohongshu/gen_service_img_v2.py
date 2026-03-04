import os
import json
import base64
import urllib.request
import re

# 第二个中转站
url = "https://nn.147ai.com/v1/chat/completions"
api_key = "sk-U7ETaNFjsOJwLcPIW6BFqvt8sodcWzWZGDU9wjHux5DFCiGh"

prompt = "A cute AI assistant robot mascot, friendly and helpful appearance, blue and orange colors, holding a claw tool, digital tech background with code and network lines, modern flat design style, suitable for a tech service poster, high quality illustration"

data = {
    "model": "gemini-3.1-flash-image-preview",
    "messages": [{"role": "user", "content": prompt}],
    "temperature": 0.8,
    "top_p": 0.95
}

headers = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {api_key}"
}

output_path = os.path.expanduser("~/.openclaw/workspace/xiaohongshu/openclaw_service_v2.png")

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
            print(f"响应: {content[:500]}")
except Exception as e:
    print(f"[ERROR] {e}")
