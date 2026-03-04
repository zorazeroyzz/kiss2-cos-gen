#!/usr/bin/env python3
"""NB2 通用工具函数"""
import requests, base64, json, re, os, sys

DEFAULT_URL = "https://ai.ajiai.top/v1/chat/completions"
DEFAULT_KEY = "sk-bwisGwPWmVIrnf6dg7FZzgR9NWYC3Kt2t9tvi3Mjk8h1JOpj"
DEFAULT_MODEL = "AJbanana3-4k"

def get_config():
    return {
        "url": os.environ.get("NB_API_URL", DEFAULT_URL),
        "key": os.environ.get("NB_API_KEY", DEFAULT_KEY),
        "model": os.environ.get("NB_MODEL", DEFAULT_MODEL),
    }

def image_to_b64(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode()

def make_image_content(path):
    b64 = image_to_b64(path)
    ext = path.rsplit(".", 1)[-1].lower()
    mime = {"jpg": "jpeg", "jpeg": "jpeg", "png": "png", "webp": "webp"}.get(ext, "jpeg")
    return {"type": "image_url", "image_url": {"url": f"data:image/{mime};base64,{b64}"}}

def call_api(messages, config=None, temperature=0.8, top_p=0.95):
    cfg = config or get_config()
    headers = {
        "Authorization": f"Bearer {cfg['key']}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": cfg["model"],
        "messages": messages,
        "temperature": temperature,
        "top_p": top_p,
        "response_modalities": ["IMAGE"]
    }
    resp = requests.post(cfg["url"], headers=headers, json=payload, timeout=180)
    if resp.status_code != 200:
        print(f"API Error ({resp.status_code}): {resp.text[:300]}", file=sys.stderr)
        return None, None
    data = resp.json()
    choices = data.get("choices", [])
    for choice in choices:
        finish = choice.get("finish_reason", "")
        if finish == "content_filter":
            print("BLOCKED by content filter", file=sys.stderr)
            return None, "blocked"
        msg = choice.get("message", {})
        content = msg.get("content", "")
        if isinstance(content, str):
            match = re.search(r'data:image/[^;]+;base64,([A-Za-z0-9+/=]+)', content)
            if match:
                return base64.b64decode(match.group(1)), None
    return None, "no_image"

def save_image(img_bytes, output_path):
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    with open(output_path, "wb") as f:
        f.write(img_bytes)
    print(f"Saved: {output_path} ({len(img_bytes)} bytes)")
