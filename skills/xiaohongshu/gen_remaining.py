import os
import json
import base64
import urllib.request
import re

def generate(prompt, output_path):
    url = os.environ.get('NB_API_URL')
    api_key = os.environ.get('NB_API_KEY')
    data = {'model': os.environ.get('NB_MODEL'), 'messages': [{'role': 'user', 'content': prompt}], 'temperature': 0.8, 'top_p': 0.95}
    headers = {'Content-Type': 'application/json', 'Authorization': f'Bearer {api_key}'}
    req = urllib.request.Request(url, data=json.dumps(data).encode(), headers=headers, method='POST')
    try:
        with urllib.request.urlopen(req, timeout=120) as response:
            result = json.loads(response.read().decode())
            content = result['choices'][0]['message']['content']
            match = re.search(r'data:image/[^;]+;base64,([^)\"\']+)', content)
            if match:
                with open(output_path, 'wb') as f:
                    f.write(base64.b64decode(match.group(1)))
                print(f'OK: {output_path}')
                return True
    except Exception as e:
        print(f'ERROR: {e}')
    return False

output_dir = os.path.expanduser('~/.openclaw/workspace/xiaohongshu/pokemon_images')

# 生成草系
print('Generating grass starter...')
generate('A Pokemon-style creature, Grass-type starter Pokemon. A cute small deer-like creature with leaf-shaped antlers, emerald green fur with vine patterns, big expressive eyes, standing pose. Official Pokemon art style, clean anime lines, vibrant colors, pure white background, game sprite style, digital art', os.path.join(output_dir, 'grass_starter.png'))

# 生成火系
print('Generating fire starter...')
generate('A Pokemon-style creature, Fire-type starter Pokemon. A cute fox-like creature with flame patterns on its fur, orange and red colors, bushy tail with fire tip, big eyes, dynamic pose. Official Pokemon art style, clean anime lines, vibrant colors, pure white background, game sprite style, digital art', os.path.join(output_dir, 'fire_starter.png'))

print('Done!')
