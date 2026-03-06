#!/usr/bin/env python3
"""用亲亲的脸生成cosplay角色图像 - 支持双图模式"""

import os
import sys
import json
import base64
import re
from pathlib import Path

# 加载配置文件获取正确的参考图路径
CONFIG_PATH = Path(__file__).parent.parent / "profiles.json"

def get_default_face_ref():
    """从配置文件获取默认面部参考图"""
    try:
        if CONFIG_PATH.exists():
            with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
                config = json.load(f)
                default_profile = config.get("default_profile", "亲亲")
                profile = config["profiles"].get(default_profile, {})
                face_ref = profile.get("face_ref", "~/.openclaw/workspace/skills/kiss2-cos-gen/references/face_ref.jpg")
                expanded_path = os.path.expanduser(face_ref)
                if os.path.exists(expanded_path):
                    return expanded_path
    except Exception as e:
        print(f"警告: 读取配置文件失败 ({e}), 使用默认路径")
    
    # 备用默认路径
    return os.path.expanduser("~/.openclaw/workspace/skills/kiss2-cos-gen/references/face_ref.jpg")

# 亲亲参考图路径（从配置文件读取）
FACE_REF_PATH = get_default_face_ref()

# API配置
DEFAULT_CONFIG = {
    "url": "https://nn.147ai.com/v1/chat/completions",
    "api_key": "sk-U7ETaNFjsOJwLcPIW6BFqvt8sodcWzWZGDU9wjHux5DFCiGh",
    "model": "gemini-3.1-flash-image-preview"
}

def encode_image(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode()

def generate_cosplay(prompt, output_path, face_ref=None, char_ref=None):
    """生成cosplay图像
    
    Args:
        prompt: 提示词（角色描述）
        output_path: 输出文件路径
        face_ref: 面部参考图路径（图一，默认亲亲）
        char_ref: 角色参考图路径（图二，可选）
    """
    import requests
    
    face_ref = face_ref or FACE_REF_PATH
    
    if not os.path.exists(face_ref):
        print(f"错误: 面部参考图不存在 {face_ref}")
        return False
    
    # 准备消息内容
    content = [{"type": "text", "text": prompt}]
    
    # 添加图一（面部参考）
    img1_b64 = encode_image(face_ref)
    content.append({
        "type": "image_url",
        "image_url": {"url": f"data:image/jpeg;base64,{img1_b64}"}
    })
    
    # 添加图二（角色参考，可选）
    if char_ref and os.path.exists(char_ref):
        img2_b64 = encode_image(char_ref)
        content.append({
            "type": "image_url",
            "image_url": {"url": f"data:image/png;base64,{img2_b64}"}
        })
    
    messages = [{"role": "user", "content": content}]
    
    # API调用
    cfg = DEFAULT_CONFIG
    headers = {
        "Authorization": f"Bearer {cfg['api_key']}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": cfg["model"],
        "messages": messages,
        "temperature": 0.8,
        "responseModalities": ["IMAGE"]
    }
    
    print(f"生成中: {prompt[:50]}...")
    resp = requests.post(cfg["url"], headers=headers, json=payload, timeout=180)
    
    if resp.status_code != 200:
        print(f"API错误: {resp.status_code} - {resp.text}")
        return False
    
    # 保存图像
    data = resp.json()
    content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
    
    # 从 markdown 提取 base64 图像
    match = re.search(r'!\[image\]\(data:image/[^;]+;base64,([A-Za-z0-9+/=]+)\)', content)
    if match:
        b64 = match.group(1)
        img_bytes = base64.b64decode(b64)
        with open(output_path, "wb") as f:
            f.write(img_bytes)
        print(f"已保存: {output_path} ({len(img_bytes)/1024:.1f} KB)")
        return True
    
    print("错误: 未找到图像数据")
    return False

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("用法: python generate_cos.py \"提示词\" 输出路径 [角色参考图路径]")
        print("")
        print("示例（普通cosplay）:")
        print('  python generate_cos.py "用图一女孩的脸cos图二阿罗娜" arona.jpg C:/path/to/arona_ref.png')
        print("")
        print("示例（对镜自拍）:")
        print('  python generate_cos.py "用图一女孩的脸cos蕾姆对镜自拍，OPPO A5手机，垃圾手机画质" rem_mirror.jpg')
        sys.exit(1)
    
    prompt = sys.argv[1]
    output_path = sys.argv[2]
    char_ref = sys.argv[3] if len(sys.argv) > 3 else None
    
    success = generate_cosplay(prompt, output_path, char_ref=char_ref)
    sys.exit(0 if success else 1)
