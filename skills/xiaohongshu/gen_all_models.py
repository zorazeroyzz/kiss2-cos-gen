import os
import json
import base64
import urllib.request
import re
import time

url = "https://ai.ajiai.top/v1/chat/completions"
api_key = "sk-bwisGwPWmVIrnf6dg7FZzgR9NWYC3Kt2t9tvi3Mjk8h1JOpj"

prompt = "A cute AI assistant robot mascot, blue and orange colors, digital tech background, modern flat design"

# 所有可能的模型名称
models = [
    "gemini-2.0-flash-exp",
    "gemini-2.0-flash",
    "gemini-2.0-pro",
    "gemini-1.5-flash",
    "gemini-1.5-pro",
    "gemini-pro",
    "gemini-flash",
    "gemini-2.5-flash",
    "gemini-2.5-pro",
    "gemini-3.0-pro",
    "gemini-3.5-pro",
    "gemini-3.5-flash",
    "gemini-ultra",
    "gemini-nano",
    "AJ-banana",
    "AJ-banana-pro",
    "banana",
    "banana-pro",
    "gpt-4o-image",
    "dall-e-3",
    "kling-image",
    "stable-diffusion-xl"
]

output_path = os.path.expanduser("~/.openclaw/workspace/xiaohongshu/openclaw_img.png")

for model in models:
    print(f"[TRY] {model}")
    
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
        with urllib.request.urlopen(req, timeout=30) as response:
            result = json.loads(response.read().decode())
            
            # 检查是否有图片
            content = result['choices'][0]['message']['content']
            match = re.search(r'data:image/[^;]+;base64,([^)\"\']+)', content)
            
            if match:
                with open(output_path, 'wb') as f:
                    f.write(base64.b64decode(match.group(1)))
                print(f"[OK] 成功！模型: {model}")
                print(f"[OK] 已保存: {output_path}")
                exit(0)
            else:
                print(f"[SKIP] {model}: 无图片数据")
                
    except urllib.error.HTTPError as e:
        print(f"[FAIL] {model}: HTTP {e.code}")
    except Exception as e:
        print(f"[FAIL] {model}: {str(e)[:50]}")
    
    time.sleep(1)  # 间隔1秒

print("[ERROR] 所有模型都失败")
