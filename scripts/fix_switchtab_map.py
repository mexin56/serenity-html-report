#!/usr/bin/env python3
"""修复 switchTab 映射表——确保映射 ID 与 window.cN 一致"""
import sys, re

def fix_switchtab_map(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # 检测 window.c5/c6/c7/c8 对应的 DOM ID
    has_c5 = 'window.c5' in content
    has_c6 = 'window.c6' in content
    has_c7 = 'window.c7' in content
    has_c8 = 'window.c8' in content

    # 找到 switchTab 内部的 var m = {...} 映射
    pattern = r"var m = \{([^}]+)\};"
    match = re.search(pattern, content)
    if not match:
        print(f'{filepath}: 未找到 switchTab 映射表')
        return

    old_map = match.group(0)
    new_map = old_map

    # 标准映射（按 chart-box 的 id 属性对应 window 变量名）
    # chart-box id="c_dupont" → window.c5 (杜邦)
    # chart-box id="c_margin" → window.c6 (利润率)
    # chart-box id="c_liquidity" → window.c7 (偿债)
    # chart-box id="c_outlook" → window.c8 (潜力)

    if has_c5 and "c_dupont" in old_map:
        new_map = new_map.replace("c_dupont", "c5")
    if has_c6 and "c_margin" in old_map:
        new_map = new_map.replace("c_margin", "c6")
    if has_c7 and "c_liquidity" in old_map:
        new_map = new_map.replace("c_liquidity", "c7")
    if has_c8 and "c_outlook" in old_map:
        new_map = new_map.replace("c_outlook", "c8")

    # 确保有双 requestAnimationFrame
    has_raf = 'requestAnimationFrame' in content

    if new_map == old_map and has_raf:
        print(f'{filepath}: 映射表已正确，无需修复')
        return

    content = content.replace(old_map, new_map)

    # 加双 rAF 包裹
    if not has_raf:
        old_resize = "cs.split(',').forEach(function(id){\n    if(id && window[id] && window[id].resize) try{window[id].resize()}catch(ex){}\n  });"
        new_resize = "requestAnimationFrame(function(){\n    requestAnimationFrame(function(){\n      cs.split(',').forEach(function(id){\n        if(id && window[id] && window[id].resize) try{window[id].resize()}catch(ex){}\n      });\n    });\n  });"
        content = content.replace(old_resize, new_resize)
        print(f'{filepath}: 已添加双 requestAnimationFrame')

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f'{filepath}: switchTab 映射已修复\n  {old_map}\n  →\n  {new_map}')

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print('用法: python3 fix_switchtab_map.py <html文件路径>')
        sys.exit(1)
    fix_switchtab_map(sys.argv[1])
