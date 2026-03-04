import os
import json
import base64
import urllib.request
import re

def generate_pokemon_image(prompt, output_path):
    """使用 NanoBanana API 生成图片"""
    
    url = os.environ.get('NB_API_URL')
    api_key = os.environ.get('NB_API_KEY')
    model = os.environ.get('NB_MODEL', 'AJbanana3-4k')
    
    data = {
        'model': model,
        'messages': [
            {'role': 'user', 'content': prompt}
        ],
        'temperature': 0.8,
        'top_p': 0.95
    }
    
    headers = {
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {api_key}'
    }
    
    req = urllib.request.Request(url, data=json.dumps(data).encode(), headers=headers, method='POST')
    
    try:
        with urllib.request.urlopen(req, timeout=120) as response:
            result = json.loads(response.read().decode())
            
            # 提取 base64 图片数据
            content = result['choices'][0]['message']['content']
            
            # 查找 base64 图片
            match = re.search(r'data:image/[^;]+;base64,([^)\"\']+)', content)
            if match:
                image_data = base64.b64decode(match.group(1))
                with open(output_path, 'wb') as f:
                    f.write(image_data)
                print(f'[OK] 已保存: {output_path}')
                return True
            else:
                print(f'[FAIL] 未找到图片数据')
                return False
                
    except Exception as e:
        print(f'[ERROR] {e}')
        return False

# 御三家生成提示词
pokemons = [
    {
        'name': '草系御三家',
        'filename': 'grass_starter.png',
        'prompt': 'A Pokemon-style creature, Grass-type starter Pokemon. A cute small deer-like creature with leaf-shaped antlers, emerald green fur with vine patterns, big expressive eyes, standing pose. Official Pokemon art style, clean anime lines, vibrant colors, pure white background, game sprite style, digital art'
    },
    {
        'name': '火系御三家',
        'filename': 'fire_starter.png',
        'prompt': 'A Pokemon-style creature, Fire-type starter Pokemon. A cute fox-like creature with flame patterns on its fur, orange and red colors, bushy tail with fire tip, big eyes, dynamic pose. Official Pokemon art style, clean anime lines, vibrant colors, pure white background, game sprite style, digital art'
    },
    {
        'name': '水系御三家',
        'filename': 'water_starter.png',
        'prompt': 'A Pokemon-style creature, Water-type starter Pokemon. A cute sea turtle with water droplet patterns on its shell, blue and turquoise colors, small fins, big eyes, swimming pose. Official Pokemon art style, clean anime lines, vibrant colors, pure white background, game sprite style, digital art'
    }
]

output_dir = os.path.expanduser('~/.openclaw/workspace/xiaohongshu/pokemon_images')
os.makedirs(output_dir, exist_ok=True)

print('[INFO] 正在生成宝可梦御三家...')
print('=' * 50)

success_count = 0
for pokemon in pokemons:
    output_path = os.path.join(output_dir, pokemon['filename'])
    print(f'\n[GEN] {pokemon["name"]}')
    
    if generate_pokemon_image(pokemon['prompt'], output_path):
        success_count += 1
    else:
        print(f'[FAIL] {pokemon["name"]}')

print('\n' + '=' * 50)
print(f'[DONE] 成功生成 {success_count}/3 张图片')
print(f'[PATH] {output_dir}')

# 列出生成的文件
if success_count > 0:
    print('\n文件列表:')
    for f in os.listdir(output_dir):
        filepath = os.path.join(output_dir, f)
        size = os.path.getsize(filepath)
        print(f'  - {f} ({size/1024:.1f} KB)')
