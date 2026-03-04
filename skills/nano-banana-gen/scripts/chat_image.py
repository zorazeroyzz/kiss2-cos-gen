#!/usr/bin/env python3
"""多轮对话迭代优化图片"""
import sys, os, time, base64, re
from nb_utils import get_config, call_api, save_image, make_image_content

def main():
    cfg = get_config()
    history = []  # 维护对话历史
    current_image_path = None
    iteration = 0
    output_dir = os.environ.get("NB_OUTPUT_DIR", ".")

    print("=" * 50)
    print("NB2 多轮迭代图片生成")
    print("=" * 50)
    print("\n命令:")
    print("  save <文件名>  — 保存当前图片")
    print("  reset         — 重新开始")
    print("  load <图片>   — 加载图片到对话")
    print("  quit          — 退出")
    print("\n输入提示词开始:\n")

    while True:
        try:
            user_input = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n退出")
            break

        if not user_input:
            continue

        if user_input.lower() in ('quit', 'exit', 'q'):
            break

        if user_input.lower() == 'reset':
            history = []
            current_image_path = None
            iteration = 0
            print("已重置。输入新提示词开始。")
            continue

        if user_input.lower().startswith('save '):
            filename = user_input[5:].strip()
            if current_image_path and os.path.exists(current_image_path):
                import shutil
                shutil.copy2(current_image_path, filename)
                print(f"已保存: {filename}")
            else:
                print("没有图片可保存。")
            continue

        if user_input.lower().startswith('load '):
            img_path = user_input[5:].strip()
            if os.path.exists(img_path):
                current_image_path = img_path
                print(f"已加载: {img_path}")
            else:
                print(f"文件不存在: {img_path}")
            continue

        # 构建本轮消息
        iteration += 1
        content = []
        if current_image_path and os.path.exists(current_image_path):
            content.append(make_image_content(current_image_path))
        content.append({"type": "text", "text": user_input})

        # 只发当前轮（带上一轮的图片结果）
        messages = [{"role": "user", "content": content}]

        print(f"\n[第{iteration}轮] 生成中...")
        img_bytes, err = call_api(messages, cfg)

        if img_bytes:
            ts = time.strftime("%Y%m%d_%H%M%S")
            out_path = os.path.join(output_dir, f"chat_iter{iteration}_{ts}.jpg")
            save_image(img_bytes, out_path)
            current_image_path = out_path
            print(f"生成成功！用 'save <文件名>' 保存，或继续输入修改指令。")
        else:
            print(f"失败: {err}")

        print()

if __name__ == "__main__":
    main()
