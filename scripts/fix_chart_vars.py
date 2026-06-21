#!/usr/bin/env python3
"""修复 HTML 报告中的 ECharts 图表变量——将 var cN= 改为 window.cN ="""
import sys, re

def fix_chart_vars(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # 只替换在 DOMContentLoaded 内部的 var cN= 声明
    pattern = re.compile(r'(?<=\n)\s{2}var (c\d+)=echarts\.init', re.MULTILINE)
    replacement = r'  window.\1 = echarts.init'
    content, count = pattern.subn(replacement, content)

    # 也替换 var c0= 等
    pattern2 = re.compile(r'(?<=\n)\s{2}var (c\d+) = echarts\.init', re.MULTILINE)
    content, count2 = pattern2.subn(r'  window.\1 = echarts.init', content)

    total = count + count2
    if total == 0:
        print(f'{filepath}: 未找到需要修复的 var cN')
        return

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f'{filepath}: 已修复 {total} 个图表变量 (var → window)')

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print('用法: python3 fix_chart_vars.py <html文件路径>')
        sys.exit(1)
    fix_chart_vars(sys.argv[1])
