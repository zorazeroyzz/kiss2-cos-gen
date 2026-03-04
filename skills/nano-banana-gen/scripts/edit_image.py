#!/usr/bin/env python3
"""编辑图片"""
import argparse, sys
from nb_utils import get_config, call_api, save_image, make_image_content

def main():
    parser = argparse.ArgumentParser(description="NB2 图片编辑")
    parser.add_argument("input", help="输入图片路径")
    parser.add_argument("prompt", help="编辑指令")
    parser.add_argument("output", help="输出路径")
    parser.add_argument("--model", default=None)
    args = parser.parse_args()

    cfg = get_config()
    if args.model:
        cfg["model"] = args.model

    messages = [{"role": "user", "content": [
        make_image_content(args.input),
        {"type": "text", "text": args.prompt}
    ]}]

    print(f"Editing: {args.input} -> {args.prompt}")
    img_bytes, err = call_api(messages, cfg)
    if img_bytes:
        save_image(img_bytes, args.output)
    else:
        print(f"Failed: {err}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
