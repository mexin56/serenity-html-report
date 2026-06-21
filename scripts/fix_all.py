#!/usr/bin/env python3
"""彻底修复赛力斯/思源 HTML 报告的移动端 JS/CSS 渲染问题"""

import sys, re

def fix_all(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # --- Fix 1: Remove duplicate var bg/gr ---
    # The replace() inserted a duplicate line. Remove it.
    old_dup = "  var bg='transparent', gr={top:28,right:12,bottom:26,left:42};\n\n  var bg='transparent', gr={top:28,right:12,bottom:26,left:42};"
    new_uniq = "  var bg='transparent', gr={top:28,right:12,bottom:26,left:42};"
    content = content.replace(old_dup, new_uniq)

    # --- Fix 2: Wrap init in try/catch ---
    old_init = "function initAllCharts(){\n  if(typeof echarts === 'undefined'){ setTimeout(initAllCharts,200); return; }\n  var bg='transparent', gr={top:28,right:12,bottom:26,left:42};"
    new_init = "function initAllCharts(){\n  if(typeof echarts === 'undefined'){\n    setTimeout(initAllCharts,300);\n    return;\n  }\n  try {\n  var bg='transparent', gr={top:28,right:12,bottom:26,left:42};"
    content = content.replace(old_init, new_init)

    # --- Fix 3: Close try/catch ---
    old_close = "  });\n}\n\nif(document.readyState"
    new_close = "  });\n  } catch(e){ console.error('Chart init error:', e); }\n}\n\nif(document.readyState"
    content = content.replace(old_close, new_close)

    # --- Fix 4: CDN fallback chain ---
    old_cdn1 = '<script src="https://cdn.jsdelivr.net/npm/echarts@5.4.3/dist/echarts.min.js" onerror="this.onerror=null;this.src=\'https://cdn.bootcdn.net/ajax/libs/echarts/5.4.3/echarts.min.js\'"></script>'
    old_cdn2 = '<script src="https://cdn.bootcdn.net/ajax/libs/echarts/5.4.3/echarts.min.js" onerror="this.onerror=null;this.src=\'https://cdn.jsdelivr.net/npm/echarts@5.4.3/dist/echarts.min.js\'"></script>'
    new_cdn = '<script src="https://cdn.jsdelivr.net/npm/echarts@5.4.3/dist/echarts.min.js" onerror="var s=document.createElement(\'script\');s.src=\'https://cdn.bootcdn.net/ajax/libs/echarts/5.4.3/echarts.min.js\';document.head.appendChild(s);"></script>'

    if old_cdn1 in content:
        content = content.replace(old_cdn1, new_cdn)
    elif old_cdn2 in content:
        content = content.replace(old_cdn2, new_cdn)

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)

    # Verify
    has_dup = "var bg='transparent', gr={top:28,right:12,bottom:26,left:42};\n\n  var bg=" in content
    has_try = "} catch(e)" in content and "} catch(e){ console.error('Chart init error:'" in content
    has_fallback = "document.head.appendChild(s)" in content
    print(f"  dup_var: {'FIXED' if not has_dup else 'STILL BROKEN'}")
    print(f"  try_catch: {'OK' if has_try else 'MISSING'}")
    print(f"  cdn_fallback: {'OK' if has_fallback else 'MISSING'}")

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("用法: python3 fix_all.py <html文件>")
        sys.exit(1)
    print(f"Fixing: {sys.argv[1]}")
    fix_all(sys.argv[1])
