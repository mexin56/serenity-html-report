#!/usr/bin/env python3
"""Serenity HTML 报告质量检查脚本"""
import sys, re, os

sys.stdout.reconfigure(encoding='utf-8')

def check_report(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    issues = []

    # 1. div 标签平衡
    opens = content.count('<div')
    closes = content.count('</div>')
    if opens != closes:
        issues.append(f'❌ <div> 不平衡: 开 {opens} / 闭 {closes} (差 {opens-closes})')
    else:
        issues.append(f'✅ <div> 平衡: {opens}:{closes}')

    # 2. 图表实例挂 window
    window_charts = re.findall(r'window\.(c\d+)', content)
    if len(window_charts) < 7:
        issues.append(f'❌ window.cN 图表不足: 已挂 {len(window_charts)} 个 (预期 >=7)')
    else:
        issues.append(f'✅ window.cN 图表: {len(window_charts)} 个 (c0-c{len(window_charts)-1})')

    # 3. switchTab 有 requestAnimationFrame
    if 'requestAnimationFrame' not in content:
        issues.append('❌ switchTab 缺少 requestAnimationFrame 延迟 resize')
    else:
        rAF_count = content.count('requestAnimationFrame')
        issues.append(f'✅ requestAnimationFrame: {rAF_count} 处')

    # 4. switchTab 映射 ID 与 window 变量对齐
    map_match = re.search(r"var m = \{([^}]+)\};", content)
    if map_match:
        map_str = map_match.group(1)
        map_ids = re.findall(r"t\d+:'([^']+)'", map_str)
        all_chart_ids = set()
        for ids in map_ids:
            for cid in ids.split(','):
                all_chart_ids.add(cid.strip())

        window_ids = set(window_charts)
        missing = all_chart_ids - window_ids
        if missing:
            issues.append(f'❌ switchTab 映射引用了不存在的 window 变量: {missing}')
        else:
            issues.append(f'✅ switchTab 映射 {len(all_chart_ids)} 个 ID 全部指向 window 变量')
    else:
        issues.append('⚠️ 未找到 switchTab var m = {...} 映射语句')

    # 5. 移动端 @media
    media_blocks = re.findall(r'@media\s*\(max-width[^)]+\)\s*\{', content)
    if not media_blocks:
        issues.append('❌ 缺少 @media (max-width) 移动端适配')
    else:
        issues.append(f'✅ @media 移动端适配: {len(media_blocks)} 个断点')
        # 检查关键规则
        for rule in ['max-width:100vw', 'overflow-x:auto', 'position:sticky', 'mobile-brand']:
            if rule not in content:
                issues.append(f'⚠️ 移动端 CSS 缺少关键规则: {rule}')
        # 检查移动端卡片 overflow:visible (否则雷达图被裁剪)
        if '.card { border-radius:10px; margin-bottom:8px; overflow:visible; }' not in content and '.card { background:#12161f; border-radius:10px; margin-bottom:8px; overflow:visible;' not in content:
            issues.append('⚠️ 移动端卡片缺少 overflow:visible — 雷达图/蛛网图可能被裁剪')

    # 6. mobile-brand 存在
    if 'mobile-brand' not in content:
        issues.append('❌ 缺少 mobile-brand 移动端顶部栏')
    else:
        issues.append('✅ mobile-brand 移动端顶部栏: 存在')

    # 7. 重复 ID
    ids = re.findall(r'id="([^"]+)"', content)
    dupes = [id for id in set(ids) if ids.count(id) > 1]
    if dupes:
        issues.append(f'❌ 重复 ID: {dupes}')
    else:
        issues.append(f'✅ 无重复 ID (共 {len(ids)} 个)')

    # 8. 文件命名规范
    import os
    basename = os.path.basename(filepath)
    if re.match(r'.+_\d{6}\.(SZ|SH)_serenity\.html$', basename):
        issues.append(f'✅ 文件命名规范: {basename}')
    else:
        issues.append(f'⚠️ 文件命名不规范: {basename} (建议: 股票名_代码_serenity.html)')

    # 输出结果
    print(f'=== Serenity 报告质量检查: {basename} ===')
    for issue in issues:
        print(f'  {issue}')

    error_count = sum(1 for i in issues if i.startswith('❌'))
    warn_count = sum(1 for i in issues if i.startswith('⚠️'))
    print(f'\n结果: {len(issues)} 项检查, ❌{error_count} 个错误, ⚠️{warn_count} 个警告')
    return error_count == 0

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print('用法: python3 check_report.py <html文件路径>')
        sys.exit(1)
    ok = check_report(sys.argv[1])
    sys.exit(0 if ok else 1)
