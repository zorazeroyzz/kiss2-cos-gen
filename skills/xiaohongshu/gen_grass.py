import os, json, base64, urllib.request, re
url = os.environ.get('NB_API_URL')
api_key = os.environ.get('NB_API_KEY')
data = {'model': os.environ.get('NB_MODEL'), 'messages': [{'role': 'user', 'content': 'A Pokemon-style Grass-type starter, cute deer with leaf antlers, green fur, big eyes, official Pokemon art style, white background'}], 'temperature': 0.8, 'top_p': 0.95}
headers = {'Content-Type': 'application/json', 'Authorization': f'Bearer {api_key}'}
req = urllib.request.Request(url, data=json.dumps(data).encode(), headers=headers, method='POST')
try:
    with urllib.request.urlopen(req, timeout=120) as response:
        result = json.loads(response.read().decode())
        content = result['choices'][0]['message']['content']
        match = re.search(r'data:image/[^;]+;base64,([^)\"\']+)', content)
        if match:
            path = os.path.expanduser('~/.openclaw/workspace/xiaohongshu/pokemon_images/grass_starter.png')
            with open(path, 'wb') as f:
                f.write(base64.b64decode(match.group(1)))
            print(f'Saved: {path}')
        else:
            print('No image found')
except Exception as e:
    print(f'Error: {e}')
