import os
import base64
import json
import urllib.request
import urllib.error

def generate_pokemon_image(prompt, output_path):
    """使用 Gemini API 生成图片"""
    
    # 获取 API key
    api_key = os.environ.get('GEMINI_API_KEY', '')
    if not api_key:
        print("❌ 请设置 GEMINI_API_KEY 环境变量")
        return False
    
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash-exp-image-generation:generateContent?key={api_key}"
    
    data = {
        "contents": [{
            "parts": [{
                "text": prompt
            }]
        }],
        "generationConfig": {
            "responseModalities": ["Text", "Image"]
        }
    }
    
    headers = {
        'Content-Type': 'application/json'
    }
    
    try:
        req = urllib.request.Request(
            url,
            data=json.dumps(data).encode('utf-8'),
            headers=headers,
            method='POST'
        )
        
        with urllib.request.urlopen(req, timeout=120) as response:
            result = json.loads(response.read().decode('utf-8'))
            
            # 解析响应，提取图片
            if 'candidates' in result and len(result['candidates']) > 0:
                candidate = result['candidates'][0]
                if 'content' in candidate and 'parts' in candidate['content']:
                    for part in candidate['content']['parts']:
                        if 'inlineData' in part:
                            # 找到图片数据
                            image_data = base64.b64decode(part['inlineData']['data'])
                            with open(output_path, 'wb') as f:
                                f.write(image_data)
                            print(f"✅ 图片已保存: {output_path}")
                            return True
                        elif 'text' in part:
                            print(f"📝 AI回复: {part['text']}")
            
            print("❌ 响应中没有找到图片数据")
            print(f"完整响应: {json.dumps(result, indent=2)[:500]}")
            return False
            
    except urllib.error.HTTPError as e:
        print(f"❌ HTTP Error: {e.code} - {e.reason}")
        error_body = e.read().decode('utf-8')
        print(f"错误详情: {error_body[:500]}")
        return False
    except Exception as e:
        print(f"❌ 错误: {e}")
        return False

# 生成三张御三家进化形态图
pokemon_prompts = [
    {
        "name": "草系御三家进化形态",
        "prompt": "A Pokemon-style creature, Grass-type starter final evolution. A majestic deer-like creature with antlers made of blooming flowers and vines, emerald green fur with leaf patterns, standing proudly in a forest setting. Official Pokemon art style, clean lines, vibrant colors, white background, suitable for a game sprite."
    },
    {
        "name": "火系御三家进化形态", 
        "prompt": "A Pokemon-style creature, Fire-type starter final evolution. A fierce fox/wolf-like creature with flames flowing from its body like a mane, orange and red fur with fire patterns, dynamic pose showing power. Official Pokemon art style, clean lines, vibrant colors, white background, suitable for a game sprite."
    },
    {
        "name": "水系御三家进化形态",
        "prompt": "A Pokemon-style creature, Water-type starter final evolution. An elegant sea turtle or dolphin-like creature with water flowing around its body, blue and turquoise colors with wave patterns, swimming pose. Official Pokemon art style, clean lines, vibrant colors, white background, suitable for a game sprite."
    }
]

output_dir = os.path.expanduser("~/.openclaw/workspace/xiaohongshu/pokemon_images")
os.makedirs(output_dir, exist_ok=True)

print("🎨 正在生成宝可梦御三家进化形态...")
print("=" * 50)

success_count = 0
for pokemon in pokemon_prompts:
    output_path = os.path.join(output_dir, f"{pokemon['name']}.png")
    print(f"\n🖼️ 生成: {pokemon['name']}")
    print(f"提示词: {pokemon['prompt'][:80]}...")
    
    if generate_pokemon_image(pokemon['prompt'], output_path):
        success_count += 1
        print(f"✅ 成功生成: {output_path}")
    else:
        print(f"❌ 生成失败: {pokemon['name']}")

print("\n" + "=" * 50)
print(f"🎉 完成! 成功生成 {success_count}/3 张图片")
print(f"📁 图片保存在: {output_dir}")
