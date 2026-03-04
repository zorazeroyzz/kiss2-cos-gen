import os
import json
import base64
import urllib.request
import re

url = "https://nn.147ai.com/v1/chat/completions"
api_key = "sk-U7ETaNFjsOJwLcPIW6BFqvt8sodcWzWZGDU9wjHux5DFCiGh"

prompt = "A cute AI assistant robot mascot, friendly and helpful appearance, blue and orange colors, holding a claw tool, digital tech background, modern flat design style"

# 尝试不同的模型
models = [
    "gemini-2.0-flash-exp-image-generation",
    "gemini-2.0-flash-image-preview", 
    "gemini-3.0-flash-image",
    "gemini-3.5-flash-image",
    "gemini-pro-image",
    "gemini-flash-image"
]

output_path = os.path.expanduser("~/.openclaw/workspace/xiaohongshu/openclaw_service_v3.png")

for model in models:
    print(f"[TRY] 尝试模型: {model}")
    
    data = {
        "model": model,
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
        with urllib.request.urlopen(req, timeout=60) as response:
            result = json.loads(response.read().decode())
            content = result['choices'][0]['message']['content']
            match = re.search(r'data:image/[^;]+;base64,([^)\"\']+)', content)
            if match:
                with open(output_path, 'wb') as f:
                    f.write(base64.b64decode(match.group(1)))
                print(f"[OK] 成功！模型: {model}")
                print(f"[OK] 图片已保存: {output_path}")
                break
            else:
                print(f"[SKIP] {model}: 响应中没有图片")
    except Exception as e:
        print(f"[FAIL] {model}: {e}")
        continue
else:
    print("[ERROR] 所有模型都失败了")
