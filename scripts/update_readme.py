#!/usr/bin/env python3
"""修复 SKILL.md 中的路径引用，适配新项目结构"""
import re

with open('E:/hermes/serenity-html-report/README.md', 'r', encoding='utf-8') as f:
    content = f.read()

# 更新文件清单路径
old_tree = '''```
serenity-html-report/
├── SKILL.md              # 本文件
├── template.html         # HTML 模板骨架
├── fix_chart_vars.py     # 批量修复 var→window 的脚本
├── fix_switchtab_map.py  # 批量修复 switchTab 映射的脚本
├── fix_all.py            # 综合修复：dup var + try/catch + CDN fallback
├── fix_mobile.css        # 完整移动端 @media CSS
├── check_report.py       # 报告质量检查脚本
└── examples/
    ├── 思源电气_002028.SZ_serenity.html  # 成品示例1
    └── 赛力斯_601127.SH_serenity.html    # 成品示例2
```'''

new_tree = '''```
serenity-html-report/
├── README.md
├── scripts/
│   ├── check_report.py       # 报告质量检查脚本
│   ├── fix_all.py            # 综合修复
│   ├── fix_chart_vars.py     # 批量修复 var→window
│   └── fix_switchtab_map.py  # 批量修复 switchTab 映射
├── templates/
│   ├── css_base.txt          # 基础 CSS 模板
│   ├── fix_mobile.css        # 完整移动端 @media CSS
│   └── footer_js.html        # 页脚 JS 模板
└── examples/
    ├── 赛力斯_601127.SH_serenity.html    # 成品示例1
    ├── 思源电气_002028.SZ_serenity.html  # 成品示例2
    └── echarts.min.js                    # 内联依赖
```'''

content = content.replace(old_tree, new_tree)

# 更新脚本调用路径
content = content.replace('```bash\n# 自动修复脚本\npython3 fix_chart_vars.py <文件路径>\n```',
                          '```bash\n# 自动修复脚本\npython3 scripts/fix_chart_vars.py <文件路径>\n```')
content = content.replace('python3 check_report.py',
                          'python3 scripts/check_report.py')
content = content.replace('[[思源电气_002028.SZ_serenity.html]]',
                          '`examples/思源电气_002028.SZ_serenity.html`')
content = content.replace('[[赛力斯_601127.SH_serenity.html]]',
                          '`examples/赛力斯_601127.SH_serenity.html`')

# 添加项目说明到开头
header = '''# Serenity HTML Report — A股深度分析报告生成器

> **项目路径**: `E:/hermes/serenity-html-report/`
> **Vault 路径**: `.claude/skills/serenity-html-report/`（Obsidian skill 引用）

'''

# 检查是否已有 frontmatter
if content.startswith('---'):
    # 在第二个 --- 后插入
    end_fm = content.index('---', 3) + 3
    content = content[:end_fm+1] + '\n' + header + content[end_fm+1:]
else:
    content = header + content

with open('E:/hermes/serenity-html-report/README.md', 'w', encoding='utf-8') as f:
    f.write(content)

print('README.md 更新完成')
