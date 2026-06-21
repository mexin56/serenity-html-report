---
name: serenity-html-report
description: "生成 Serenity 风格的 A 股深度分析 HTML 报告。基于思源电气/赛力斯的 9 模块模板（综合结论→公司概览→Serenity评分→产品认知→行业分析→财务分析→论证分析→风险警示→估值前瞻），含 ECharts 图表、Tab 切换、移动端自适应。触发词：serenity分析、生成serenity报告、按思源模板分析。"
---

# Serenity HTML Report — A股深度分析报告生成器

基于 Serenity (@aleabitoreddit) 供应链卡点方法论，生成与 [[思源电气_002028.SZ_serenity.html]] 同款的交互式深度分析 HTML 报告。

## 模板特性

- **9 模块结构**：综合结论 → 公司概览 → Serenity 评分(雷达图) → 产品认知(Tab) → 行业分析(Tab) → 财务分析(Tab) → 论证分析(Tab) → 风险警示(Tab) → 估值前瞻(Tab)
- **8 个 ECharts 图表**：雷达图、产品饼图、收入增速、净利毛利率、估值情景、杜邦分析、利润率趋势、现金流对比
- **深色主题 UI**：毛玻璃卡片 + 固定侧边栏 + 底部移动导航
- **移动端自适应**：`@media (max-width:820px)` 完整适配小屏
- **数据源**：公开年报、券商研报、财经平台数据

## 生成流程

### 1. 数据收集（WebSearch × 3-4 轮）

```
- 搜索1: {股票名} {代码} 历年营收 净利润 毛利率 ROE 财务数据
- 搜索2: {股票名} 最新季度 营收 净利润 销量/业务数据
- 搜索3: {股票名} 行业竞争格局 市场份额 对比
- 搜索4(可选): {股票名} 最新动态 产品线 第二曲线
```

### 2. 填充模板

用 `template.html` 作为骨架，以下变量需要替换：

| 变量 | 说明 |
|------|------|
| `{{TICKER}}` | 股票代码，如 002028.SZ |
| `{{STOCK_NAME}}` | 股票简称，如 思源电气 |
| `{{PRICE}}` | 当前股价 |
| `{{MKT_CAP}}` | 总市值(亿) |
| `{{INDUSTRY}}` | 申万行业 |
| `{{CORE_TAGS}}` | span tag 标签 |
| `{{SERENITY_SCORE}}` | 总分/81 |
| `{{RADAR_VALUES}}` | 9 个维度评分数组 |
| `{{REVENUE_DATA}}` | 历年营收数组 |
| `{{PROFIT_DATA}}` | 历年净利润数组 |
| `{{MARGIN_DATA}}` | 历年毛利率数组 |
| `{{ROE_DATA}}` | 历年 ROE 数组 |
| `{{PIE_DATA}}` | 产品占比数组 |

### 3. 写入手动分析内容

9 个模块的卡片正文需根据公司实际情况撰写，不可用 placeholder。

### 4. 质量检查（写完后必须执行）

```bash
python3 check_report.py <报告路径>
```

检查清单：
- [ ] `<div>` 标签数量匹配（opens == closes）
- [ ] 8 个 `window.cN` 图表实例已挂到全局
- [ ] `switchTab` 映射表 ID 与 `window.cN` 一致
- [ ] 双 `requestAnimationFrame` 包裹 resize 调用
- [ ] 无重复 ID
- [ ] `@media` 移动端适配包含关键覆盖项
- [ ] `mobile-brand` 顶部栏已插入 `<body>` 开头

## 已知坑点 & 修复脚本

### 坑1：`var cN` 局部变量 → 图表不显示
**现象**：切换 Tab 后图表缩成一小团或空白  
**原因**：`var c5 = echarts.init(...)` 在 `DOMContentLoaded` 回调内，`window.c5` 为 `undefined`，`switchTab` 的 `window[id].resize()` 无效  
**修复**：将所有 `var cN=` 改为 `window.cN =`，并给 switchTab 加双 `requestAnimationFrame`

```bash
# 自动修复脚本
python3 fix_chart_vars.py <文件路径>
```

### 坑2：switchTab 映射 ID 与 window 变量名不一致
**现象**：Tab 切换后 resize 依然无效  
**原因**：`var m = {t2:'c_dupont', t3:'c_margin', t4:'c_liquidity'}` 但 window 上变量是 `c5/c6/c7`  
**修复**：对齐映射表

### 坑3：移动端内容挤在一起
**现象**：小屏上表格溢出、图表宽度为0、卡片间距过大  
**原因**：`@media` 适配不完整，缺少 `max-width:100vw`、`overflow-x:auto`、图表 `width:100%` 等关键规则  
**修复**：应用 `fix_mobile.css` 中的完整 `@media` 块

### 坑4：移动端所有图表不显示（iOS/WebKit 致命 bug）
**现象**：桌面端全部正常，手机端所有 ECharts 图表空白，echarts 脚本已加载但 canvas 不绘制  
**根因链有三层**：
1. **CSS 层**：`.card { backdrop-filter:blur(16px); overflow:hidden }` → WebKit 创建独立 GPU 合成层 + 裁剪 → canvas 子元素永不绘制（WebKit bug #224683）
2. **初始化时序**：手机浏览器 `DOMContentLoaded` 触发时 `<body>` 的实际渲染宽度可能仍未稳定 → `echarts.init()` 拿到容器 0×0 → 后续 `resize()` 也无法恢复（ECharts 已知限制）
3. **CDN**：`cdn.jsdelivr.net` 在某些移动网络环境下不可达
**修复方案（全部必须做）**：
1. 去除全部 `backdrop-filter`，移动端用纯色 `background:#12161f` 替代
2. 图表初始化包裹 `if(typeof echarts==='undefined'){ setTimeout(init,300); return; }` 轮询检查
3. 整个 `initAllCharts()` 外包裹 `try{...}catch(e){...}`
4. `DOMContentLoaded` → `initAllCharts()` + 400ms 延迟 `resize()` 所有图表
5. `window.addEventListener('orientationchange',...)` 内 200ms 延迟再次 resize
6. CDN 双重备份：首选 `jsdelivr`，`onerror` 时注入 `bootcdn` 备用 script
7. `if(document.readyState==='complete'||document.readyState==='interactive'){initAllCharts()}` 兜底，防止 DOMContentLoaded 已错过

## 文件清单

```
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
```

## 命名规范

产出文件命名：`{股票简称}_{代码}_serenity.html`

例如：
- `思源电气_002028.SZ_serenity.html`
- `赛力斯_601127.SH_serenity.html`

## 依赖

- ECharts 5.4.3 (CDN)
- 无需 Node.js / Python 运行时（生成的是纯静态 HTML）
- WebSearch 工具获取财经数据
