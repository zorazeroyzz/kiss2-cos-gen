#!/usr/bin/env python3
"""批量生成多个cosplay角色"""

import os
import sys
import json
from generate_cos import generate_cosplay

def batch_generate(json_file):
    """从JSON文件批量生成角色
    
    JSON格式:
    [
        {"character": "蕾姆cosplay", "output": "rem.jpg"},
        {"character": "时雨羽衣", "output": "uiha.jpg"}
    ]
    """
    with open(json_file, 'r', encoding='utf-8') as f:
        characters = json.load(f)
    
    results = []
    for item in characters:
        char_desc = item["character"]
        output = item["output"]
        print(f"\n[{len(results)+1}/{len(characters)}] {char_desc}")
        success = generate_cosplay(char_desc, output)
        results.append({
            "character": char_desc,
            "output": output,
            "success": success
        })
    
    # 汇总
    print("\n" + "="*40)
    print("生成完成:")
    success_count = sum(1 for r in results if r["success"])
    print(f"成功: {success_count}/{len(results)}")
    for r in results:
        status = "✓" if r["success"] else "✗"
        print(f"  {status} {r['character']} -> {r['output']}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python batch_generate.py 角色列表.json")
        print("")
        print("JSON格式示例:")
        print('''[
  {"character": "蕾姆cosplay，蓝发女仆装", "output": "rem.jpg"},
  {"character": "时雨羽衣，紫色双马尾", "output": "uiha.jpg"},
  {"character": "帽子米塔，黄发双马尾", "output": "mita.jpg"}
]''')
        sys.exit(1)
    
    batch_generate(sys.argv[1])
