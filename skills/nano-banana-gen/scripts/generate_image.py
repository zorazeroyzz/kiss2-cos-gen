#!/usr/bin/env python3
"""文生图"""
import argparse, sys
from nb_utils import get_config, call_api, save_image

def main():
    parser = argparse.ArgumentParser(description="NB2 文生图")
    parser.add_argument("prompt", help="提示词")
    parser.add_argument("output", help="输出路径")
    parser.add_argument("--aspect", default="2:3")
    parser.add_argument("--size", default="4K", choices=["1K", "2K", "4K"])
    parser.add_argument("--model", default=None)
    args = parser.parse_args()

    cfg = get_config()
    if args.model:
        cfg["model"] = args.model

    messages = [{"role": "user", "content": [
        {"type": "text", "text": args.prompt}
    ]}]

    print(f"Generating: {args.prompt}")
    img_bytes, err = call_api(messages, cfg)
    if img_bytes:
        save_image(img_bytes, args.output)
    else:
        print(f"Failed: {err}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
