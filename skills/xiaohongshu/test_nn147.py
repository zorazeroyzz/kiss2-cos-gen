import urllib.request
import json
import base64
import re

# nn.147ai.com 配置
url = "https://nn.147ai.com/v1/chat/completions"
api_key = "sk-U7ETaNFjsOJwLcPIW6BFqvt8sodcWzWZGDU9wjHux5DFCiGh"

prompt = "A cute AI assistant robot mascot, blue and orange colors, digital tech background"

# 标准 OpenAI 格式请求
data = {
    "model": "gemini-3.1-flash-image-preview",
    "messages": [
        {"role": "user", "content": prompt}
    ],
    "temperature": 0.8,
    "top_p": 0.95
}

headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}

print(f"[INFO] URL: {url}")
print(f"[INFO] Model: {data['model']}")
print(f"[INFO] Prompt: {prompt[:50]}...")

try:
    req = urllib.request.Request(
        url, 
        data=json.dumps(data).encode('utf-8'),
        headers=headers,
        method='POST'
    )
    
    print("[INFO] Sending request...")
    
    with urllib.request.urlopen(req, timeout=60) as response:
        result = json.loads(response.read().decode('utf-8'))
        
        print(f"[INFO] Response received")
        print(f"[INFO] Result keys: {result.keys()}")
        
        # 提取图片
        if 'choices' in result and len(result['choices']) > 0:
            content = result['choices'][0]['message']['content']
            
            # 找 base64 图片
            match = re.search(r'data:image/[^;]+;base64,([^)\"\'\s]+)', content)
            
            if match:
                import os
                image_data = base64.b64decode(match.group(1))
                output_path = os.path.expanduser("~/.openclaw/workspace/xiaohongshu/openclaw_img.png")
                os.makedirs(os.path.dirname(output_path), exist_ok=True)
                with open(output_path, 'wb') as f:
                    f.write(image_data)
                print(f"[OK] 图片已保存: {output_path}")
            else:
                print(f"[WARN] 未找到图片数据")
                print(f"[DEBUG] Content: {content[:500]}")
        else:
            print(f"[ERROR] 无效的响应: {result}")
            
except urllib.error.HTTPError as e:
    print(f"[ERROR] HTTP {e.code}: {e.reason}")
    try:
        error_body = e.read().decode()
        print(f"[ERROR] Body: {error_body[:500]}")
    except:
        pass
except Exception as e:
    print(f"[ERROR] {type(e).__name__}: {e}")
