# -*- coding: utf-8 -*-
import json, pathlib
from _content import *
from _repos import REPOS
H = pathlib.Path(__file__).parent
J = lambda p: json.loads((H/p).read_text(encoding='utf-8'))
raw = {x['full']: x for x in J('samples/raw-info.json') if x.get('ok')}
for x in J('samples/raw-info-clone.json'):
    raw[x['full']] = x
t1, t2, t3, t4, t5 = [J(f'trials/t{i}_out.json') for i in (1, 2, 3, 4, 5)]
t5l = J('trials/t5_live_out.json')
t6 = J('trials/t6_redesign_out.json') if (H/'trials/t6_redesign_out.json').exists() else None
t6l = J('trials/t6_live_out.json') if (H/'trials/t6_live_out.json').exists() else None
lh = J('trials/live_head.json')
rounds = J('iterations/rounds.json')


def tb(head, rows):
    return '| ' + ' | '.join(head) + ' |\n|' + '---|' * len(head) + '\n' + ''.join('| ' + ' | '.join(str(c).replace('|', '／') for c in r) + ' |\n' for r in rows)


L = [f'# {TITLE} — 完整报告\n', f'在线页面：{URL}  \n仓库：{REPO}\n', '> 示例数据全部虚构；价格为建议值；判断标推断；时间均为上海时间（初始核验 2026-12-17）。\n', f'**结论：**{LEAD}\n']
L.append('## 01 需求\n\n### 专家 4 问\n')
for q, a in EXPERT4:
    L.append(f'**{q}**\n' + ''.join(f'- {x}\n' for x in a))
L.append(f'\n**重写后的需求：**{REWRITE}\n\n### 和方向 01、03 的分工\n' + tb(['方向', '管什么', '怎么配合'], SPLIT))
L.append('\n### ① 场景、听众、付费触发\n' + tb(['场景', '听众', '评委关注', '付费触发', '定位'], SCENES_TABLE))
L.append('\n已知证据（任务书）：闲鱼「Lin素材」全店卖出 65,790（全店累计）；小红书职场汇报类 16 商品累计已售 12,493、中位 14.99 元（第三方榜单）。29–59 元逻辑型模板：无样本，未知。\n')
L.append('\n### ② MVP\n' + tb(['交付物', '内容'], MVP) + '\n不做：\n' + ''.join(f'- {x}\n' for x in NOT_DO))
L.append('\n### ③ 定价（建议值）\n' + tb(['档位', '价格', '包含', '差异'], PRICING) + '\n' + ''.join(f'- {x}\n' for x in AFTER_SALE))
L.append('\n### ④ 7 天验证\n' + tb(['天', '做什么', '产出'], PLAN7) + ''.join(f'\n- **{a}**：{b}' for a, b in LINES) + '\n')
L.append('\n### ⑤ 标题、预览图、风险\n' + ''.join(f'{i+1}. {t}\n' for i, t in enumerate(TITLES)) + '\n' + ''.join(f'- {x}\n' for x in PREVIEW) + '\n' + ''.join(f'- {x}\n' for x in RISKS5))
L.append('\n## 02 年薪四档 AI 思维（推断）\n' + tb(['档位', '问题', '评估闭环', '对抗检查', '目标函数'], MINDSET))
rows = sorted(REPOS, key=lambda r: -sum(r[2]))
L.append('\n## 03 仓库（20 个，本次核验）\n\n评分：业务适配 40 / 本地远程协同 30 / 运行追踪恢复 20 / 维护许可 10。后 5 个仓库因 API 限流，用 git clone 取 commit，没取到 star。\n\n')
L.append(tb(['#', '仓库', '标签', '总分', '最新 commit（UTC 原值）', '许可', 'star', '实测 / 说明'], [[i + 1, f, t, sum(s), (raw.get(f, {}).get('sha') or '')[:7] + ' ' + (raw.get(f, {}).get('commitDate') or ''), raw.get(f, {}).get('license') or '未知', raw.get(f, {}).get('stars') or '未取到', tr] for i, (f, t, s, ro, tr, po) in enumerate(rows)]))
L.append('\n**最值得移植的机制：**Marp 把讲述提示写在 HTML 注释里、导出时变成演讲者备注。本方向扩成「一份故事线 → 网页预览 / PptxGenJS .pptx / python-pptx 可编辑源文件 / Marp Markdown」，备注逐字相同（第 4 轮核对）。下一步：pandoc reference-doc / pptx-automizer 的套用企业母版。\n\n**排除：**' + '；'.join(f'{f}（{tr}）' for f, t, s, ro, tr, po in rows if po == '排除') + '\n')
L.append('\n**Top 3 实测要点：**\n- PptxGenJS：' + '；'.join(f"{r['scene']} {r['slides']} 页 / 备注 {r['notes']}" for r in t2) + f"。网页导出文件 LibreOffice 打开 {t5['exportPdfPages']} 页。\n" + f"- Marp CLI：图片型 pptx 文字 {t4['pptx'][0]['text_chars']} 字（每页是图）；--pptx-editable 备注 {t4['pptx'][1]['notes']}、康熙部首替换 {t4['pptx'][1]['kangxi_radicals']} 个；HTML 备注保留。\n" + '- python-pptx：' + '；'.join(f"{r['scene']} {r['slides']} 页 / 备注 {r['notes']}" for r in t3) + '。\n')
L.append('\n## 04 第一性原理 7 问\n' + ''.join(f'{i+1}. **{q}** {a}\n' for i, (q, a) in enumerate(SEVEN)) + '\n结论和行动：\n' + ''.join(f'- {x}\n' for x in ACTIONS))
L.append('\n## 05 网站和工具（改版）\n\n- 视觉：Apple Keynote 深色舞台 + bento 画廊；参考 appleslides.com 的深色 bento 展陈与「一页一个观点」；不使用 AI 插图。\n- 样例预览：30 张图片全部由 examples/样例-*.pptx 经 LibreOffice 渲染（中文预览以 Noto Sans CJK 代替微软雅黑），位于 media/slides/。\n- 交互：六段故事线标签页、样例画廊 + 原生 dialog 灯箱（方向键 / Esc / 圆点跳页 / 下载对应样例）、仓库筛选与可展开实测记录、生成器实时页序与检查结果。\n- 动效：Primer token 风格 —— 100 / 200 / 300ms 交互与 500ms 入场、ease-out、只看 transform / opacity、尊重 prefers-reduced-motion、所有交互可键盘操作。\n- 结构生成器：场景 → 要点 → 页序 + 讲述提示 + 说过头 / 证据检查 → 导出 .pptx（浏览器端 PptxGenJS）/ Markdown（Marp 语法）；输入存在本机浏览器。\n- 样例文件：examples/样例-*.pptx（python-pptx，可编辑，数据虚构）；旧的 base64 内嵌数据与 20 张仓库 SVG 已移除。\n- 构建：python3 _gen_site.py && python3 _gen_report.py；重新渲染预览图：./render_slides.sh（需 LibreOffice + pdftoppm）；测试：cd trials && npm i && node t1_core.mjs && node t6_redesign_tool.mjs。\n')
L.append('\n## 06 100 倍放大（只分析）\n' + tb(['放大什么', '现在', '先坏在哪'], SCALE))
L.append('\n## 07 20 项风险\n' + tb(['#', '风险', '对策', 'HMI 主线'], [[i + 1, *r] for i, r in enumerate(RISKS)]))
L.append('\n## 08 思维模型\n' + ''.join(f'- **{a}**：{b}\n' for a, b in MODELS) + ''.join(f'- 补充 · **{a}**：{b}\n' for a, b in MODELS_EXTRA))
L.append('\n## 09 去 AI 味\n' + ''.join(f"- R{r['n']} {r['title']}：{r['found']} → {r['fix']}（{r['metric']}）\n" for r in rounds))

vrows = [
    ['t1 核心逻辑', f"{t1['summary']['pass']}/{t1['summary']['total']}，负样本 {t1['summary']['negatives']}", 'trials/t1_out.json'],
    ['t2 PptxGenJS', '全部通过' if all(r['pass'] for r in t2) else '有失败', 'trials/t2_out.json'],
    ['t3 python-pptx', '；'.join(f"{r['scene']} {r['slides']}/{r['expect']}" for r in t3), 'trials/t3_out.json'],
    ['t4 Marp 读回', '见上', 'trials/t4_out.json'],
    ['t5 网页工具（改版前基线）', f"{t5['summary']['pass']}/{t5['summary']['total']}；对外请求 {t5['externalRequests']}", 'trials/t5_out.json'],
    ['axe（改版前）', f"critical {t5['axe']['critical']} / serious {t5['axe']['serious']}", 'trials/t5_out.json'],
    ['375px 溢出（改版前）', f"{t5['mobileOverflow']} px", 'trials/t5_out.json'],
    ['线上复测 t5（改版前）', f"{t5l['summary']['pass']}/{t5l['summary']['total']}", 'trials/t5_live_out.json'],
]
if t6:
    vrows.append(['t6 改版后复测（本地）', t6.get('summary_text', ''), 'trials/t6_redesign_out.json'])
    vrows.append(['axe（改版后）', f"critical {t6['axe']['critical']} / serious {t6['axe']['serious']}；手机 critical {t6['mobileAxe']['critical']} / serious {t6['mobileAxe']['serious']}", 'trials/t6_redesign_out.json'])
if t6l:
    vrows.append(['t6 改版后复测（线上）', t6l.get('summary_text', ''), 'trials/t6_live_out.json'])
vrows.append(['线上 HEAD', f"{lh['http200']}/{lh['files']} HTTP 200（{lh['checked_at']}）", 'trials/live_head.json'])
vrows.append(['PowerPoint / WPS / Keynote', '受限：未测', '—'])
vrows.append(['真实成交', '无数据', '—'])
L.append('\n## 10 验证\n' + tb(['检查', '结果', '记录'], vrows))
L.append('\n## 需要你确认\n\n- 在自己电脑的 PowerPoint / WPS 打开 3 套样例（examples/样例-promo.pptx、样例-review.pptx、样例-kickoff.pptx）\n- 定价（建议值）和 7 天验证要不要启动；上架、发帖由你本人操作\n- 模板默认字体「微软雅黑」是否保留\n')
(H / 'report.md').write_text('\n'.join(L), encoding='utf-8')
(H / 'README.md').write_text(f'''# {TITLE}

{LEAD}

- 页面：{URL}
- 生成器核心：lib/deck-core.js（浏览器与 Node 共用）；页面交互：site.js；生成器：app.js
- 样例：examples/样例-*.pptx（python-pptx 生成，文字可编辑，数据虚构）
- 样例预览图：media/slides/（由 examples 下真实 .pptx 经 LibreOffice 渲染；重新渲染见 render_slides.sh）
- 报告：report.md；迭代记录：iterations/ROUND_LOG.md
- 重建页面与报告：./build.sh（默认只运行 python3 _gen_site.py 和 _gen_report.py）
- 测试：cd trials && npm i && node t1_core.mjs && node t6_redesign_tool.mjs（t5_tool.mjs 是改版前基线）

页面为深色 Keynote 舞台 + bento 画廊，不含 AI 生成插图；所有幻灯片图片来自真实样例 .pptx 渲染。示例数据全部虚构；价格为建议值。代码 MIT；vendor/pptxgen.bundle.js 为 PptxGenJS（MIT，见 vendor/PPTXGENJS-LICENSE）。
''', encoding='utf-8')
print('ok', len('\n'.join(L)))
