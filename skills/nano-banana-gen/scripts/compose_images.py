#!/usr/bin/env python3
"""多图合成（最多14张）"""
import argparse, sys
from nb_utils import get_config, call_api, save_image, make_image_content

def main():
    parser = argparse.ArgumentParser(description="NB2 多图合成")
    parser.add_argument("prompt", help="合成指令")
    parser.add_argument("output", help="输出路径")
    parser.add_argument("images", nargs="+", help="输入图片（最多14张）")
    parser.add_argument("--model", default=None)
    args = parser.parse_args()

    if len(args.images) > 14:
        print("Error: 最多14张图", file=sys.stderr)
        sys.exit(1)

    cfg = get_config()
    if args.model:
        cfg["model"] = args.model

    content = [make_image_content(p) for p in args.images]
    content.append({"type": "text", "text": args.prompt})

    messages = [{"role": "user", "content": content}]

    print(f"Composing {len(args.images)} images: {args.prompt}")
    img_bytes, err = call_api(messages, cfg)
    if img_bytes:
        save_image(img_bytes, args.output)
    else:
        print(f"Failed: {err}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
