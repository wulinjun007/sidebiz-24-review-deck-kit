# -*- coding: utf-8 -*-
# 生成 index.html / styles.css / diagrams / media / assets-data-*.js / report.md / README.md
import json, base64, html, pathlib, datetime, subprocess
from _content import *
from _repos import REPOS
H = pathlib.Path(__file__).parent
e = html.escape
raw = {x['full']: x for x in json.loads((H/'samples/raw-info.json').read_text()) if x.get('ok')}
for x in json.loads((H/'samples/raw-info-clone.json').read_text()): raw[x['full']] = x
def sh_time(iso):
    if not iso: return '未知'
    d = datetime.datetime.fromisoformat(iso.replace('Z', '+00:00')).astimezone(datetime.timezone(datetime.timedelta(hours=8)))
    return d.strftime('%Y-%m-%d %H:%M') + ' 上海时间'
COL = {'cream':'#F4EFE3','ink':'#111111','red':'#D7261E','yellow':'#F2B705','blue':'#1D4E9E'}
TAGCOL = {'实测通过':'#1D4E9E','实测受限':'#D7261E','官方演示可见':'#F2B705','源码或文档可见':'#FFFFFF','待核验':'#BBBBBB'}
rows = []
for i,(full,tag,sc,role,trial,port) in enumerate(REPOS):
    r = raw.get(full, {})
    rows.append(dict(i=i+1, full=full, tag=tag, sc=sc, total=sum(sc), role=role, trial=trial, port=port,
        stars=r.get('stars'), lic=r.get('license') or '未知', sha=(r.get('sha') or '')[:7], date=sh_time(r.get('commitDate')), msg=r.get('commitMsg','')))
rows.sort(key=lambda x: -x['total'])
for n,x in enumerate(rows): x['rank'] = n+1

# ---------- 每个仓库一张 SVG ----------
(H/'diagrams').mkdir(exist_ok=True)
def repo_svg(x):
    dims = [('业务适配',40),('本地远程协同',30),('运行追踪恢复',20),('维护许可',10)]
    bars = ''
    for k,((name,mx),v) in enumerate(zip(dims, x['sc'])):
        y = 128 + k*30
        bars += f'<text x="24" y="{y+15}" font-size="14">{name}</text><rect x="140" y="{y}" width="300" height="20" fill="#fff" stroke="#111" stroke-width="2"/><rect x="140" y="{y}" width="{300*v/mx:.0f}" height="20" fill="{["#D7261E","#1D4E9E","#F2B705","#111"][k]}"/><text x="452" y="{y+15}" font-size="14" font-weight="700">{v}/{mx}</text>'
    tc = TAGCOL[x['tag']]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 260" role="img" aria-label="{e(x['full'])} 在本方向的角色和评分">
<rect width="640" height="260" fill="#F4EFE3"/><rect x="4" y="4" width="632" height="252" fill="none" stroke="#111" stroke-width="6"/>
<rect x="4" y="4" width="70" height="70" fill="#111"/><text x="39" y="50" font-size="28" fill="#F4EFE3" text-anchor="middle" font-weight="900">{x['rank']}</text>
<text x="90" y="34" font-size="20" font-weight="900" font-family="sans-serif">{e(x['full'])}</text>
<text x="90" y="60" font-size="14">{e(x['role'][:34])}</text>
<rect x="24" y="84" width="150" height="28" fill="{tc}" stroke="#111" stroke-width="2"/><text x="99" y="103" font-size="14" text-anchor="middle" font-weight="700" fill="{'#fff' if x['tag']=='实测通过' else '#111'}">{x['tag']}</text>
<text x="190" y="103" font-size="14">本方向用途：{e(x['port'])}</text>
{bars}
<circle cx="572" cy="180" r="44" fill="{'#D7261E' if x['total']>=80 else '#F2B705' if x['total']>=60 else '#fff'}" stroke="#111" stroke-width="4"/><text x="572" y="190" font-size="28" text-anchor="middle" font-weight="900">{x['total']}</text>
</svg>'''
for x in rows:
    (H/f"diagrams/repo-{x['rank']:02d}.svg").write_text(repo_svg(x))

# ---------- 总分图 ----------
(H/'media').mkdir(exist_ok=True)
bh = 26; h = 60 + bh*len(rows)
s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 {h}" role="img" aria-label="20 个仓库总分排序"><rect width="760" height="{h}" fill="#F4EFE3"/>'
s += '<text x="20" y="32" font-size="18" font-weight="900">总分（满分 100）：红 业务适配 · 蓝 协同 · 黄 运行恢复 · 黑 维护许可</text>'
for n,x in enumerate(rows):
    y = 48 + n*bh; xx = 250
    s += f'<text x="20" y="{y+17}" font-size="13">{x["rank"]:>2}. {e(x["full"])}</text>'
    for k,v in enumerate(x['sc']):
        w = v*4.4; s += f'<rect x="{xx:.0f}" y="{y}" width="{w:.0f}" height="20" fill="{["#D7261E","#1D4E9E","#F2B705","#111"][k]}"/>'; xx += w
    s += f'<text x="{xx+8:.0f}" y="{y+16}" font-size="13" font-weight="700">{x["total"]}</text>'
(H/'media/scores.svg').write_text(s + '</svg>')

# ---------- 三分支图 ----------
B = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 420" role="img" aria-label="生成器的三条分支：正常、超时、人工退回">
<rect width="900" height="420" fill="#F4EFE3"/><rect x="4" y="4" width="892" height="412" fill="none" stroke="#111" stroke-width="6"/>
<rect x="30" y="170" width="150" height="80" fill="#111"/><text x="105" y="205" fill="#F4EFE3" font-size="17" text-anchor="middle" font-weight="900">填要点</text><text x="105" y="230" fill="#F4EFE3" font-size="13" text-anchor="middle">自动存本机</text>
<rect x="220" y="170" width="150" height="80" fill="#fff" stroke="#111" stroke-width="4"/><text x="295" y="205" font-size="17" text-anchor="middle" font-weight="900">生成页序</text><text x="295" y="230" font-size="13" text-anchor="middle">+ 说过头 / 证据检查</text>
<path d="M180 210 H220 M370 210 H410" stroke="#111" stroke-width="5"/>
<path d="M410 210 V70 H460 M410 210 H460 M410 210 V350 H460" stroke="#111" stroke-width="5" fill="none"/>
<rect x="460" y="40" width="410" height="80" fill="#1D4E9E"/><text x="480" y="72" fill="#fff" font-size="18" font-weight="900">正常</text><text x="480" y="100" fill="#fff" font-size="14">必须改 = 0 → 导出 .pptx 和 Markdown，讲述提示在备注里</text>
<rect x="460" y="170" width="410" height="80" fill="#F2B705"/><text x="480" y="202" font-size="18" font-weight="900">超时（8 秒）/ 导出库没加载</text><text x="480" y="230" font-size="14">提示改用 Markdown；内容已存在本机，刷新不丢</text>
<rect x="460" y="300" width="410" height="80" fill="#D7261E"/><text x="480" y="332" fill="#fff" font-size="18" font-weight="900">人工退回</text><text x="480" y="360" fill="#fff" font-size="14">你或同事看检查页后退回：点问题跳回对应输入框</text>
<path d="M665 380 V405 H295 V250" stroke="#D7261E" stroke-width="4" fill="none" stroke-dasharray="8 6"/>
</svg>'''
(H/'media/branch.svg').write_text(B)

# ---------- 图片和样例嵌入 ----------
def b64(p): return base64.b64encode(p.read_bytes()).decode()
imgs = {n: 'data:image/jpeg;base64,' + b64(H/f'assets/{n}-sm.jpg') for n in ['hero','stage','scale']}
prev = {}
for p in sorted((H/'assets').glob('prev-*.png')): prev[p.stem] = 'data:image/png;base64,' + b64(p)
(H/'assets-data-img.js').write_text('window.IMG=Object.assign(window.IMG||{},' + json.dumps({**imgs, **prev}) + ');')
samples = {k: b64(H/f'examples/样例-{k}.pptx') for k in ['promo','review','kickoff']}
(H/'assets-data-samples.js').write_text('window.SAMPLES=' + json.dumps(samples) + ';')

# ---------- 验证数据 ----------
def J(p):
    f = H/p
    return json.loads(f.read_text()) if f.exists() else None
t1, t2, t3, t4, t5 = J('trials/t1_out.json'), J('trials/t2_out.json'), J('trials/t3_out.json'), J('trials/t4_out.json'), J('trials/t5_out.json')
rounds = J('iterations/rounds.json') or []

def table(head, body):
    return '<div class="tw"><table><thead><tr>' + ''.join(f'<th>{e(h)}</th>' for h in head) + '</tr></thead><tbody>' + ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in body) + '</tbody></table></div>'
def ul(items): return '<ul>' + ''.join(f'<li>{e(i)}</li>' for i in items) + '</ul>'
def sec(id, no, title, color, body):
    return f'<section id="{id}" class="sec c-{color}"><header class="sh"><span class="sn">{no}</span><h2>{e(title)}</h2></header>{body}</section>'

S = []
S.append(sec('brief','01','需求：专家 4 问，重写，再给 ①–⑤','red',
  '<div class="grid4">' + ''.join(f'<div class="card"><h3>{e(q)}</h3>{ul(a)}</div>' for q,a in EXPERT4) + '</div>'
  + f'<p class="rewrite"><b>重写后的需求：</b>{e(REWRITE)}</p>'
  + '<h3>和方向 01、03 的分工</h3>' + table(['方向','管什么','怎么配合'], [[e(a),e(b),e(c)] for a,b,c in SPLIT])
  + '<h3>① 三类场景：听众、评委关注点、付费触发时间</h3>' + table(['场景','听众','评委关注','付费触发','定位'], [[e(c) for c in r] for r in SCENES_TABLE])
  + '<p class="src">已知证据（来自任务书）：闲鱼「Lin素材」设计 / 方案 PPT 模板全店卖出 65,790（全店累计，不是单品）；小红书职场 / 学生汇报与自我介绍 PPT 16 个商品累计已售 12,493，中位 14.99 元（第三方榜单口径）。逻辑型模板能否卖到 29–59 元：没有样本，未知。</p>'
  + '<h3>② MVP 交付清单</h3>' + table(['交付物','内容'], [[e(a),e(b)] for a,b in MVP]) + '<p><b>不做：</b></p>' + ul(NOT_DO)
  + '<h3>③ 定价阶梯（全部是建议值）</h3>' + table(['档位','价格','包含','和 5–14.99 元样本的差别'], [[e(c) for c in r] for r in PRICING]) + '<p><b>自动发货和售后边界：</b></p>' + ul(AFTER_SALE)
  + '<h3>④ 7 天验证</h3>' + table(['天','做什么','产出'], [[e(c) for c in r] for r in PLAN7]) + '<div class="lines">' + ''.join(f'<div class="line l{n}"><b>{e(a)}</b><span>{e(b)}</span></div>' for n,(a,b) in enumerate(LINES)) + '</div>'
  + '<h3>⑤ 标题、预览图顺序、风险</h3><ol class="titles">' + ''.join(f'<li>{e(t)}</li>' for t in TITLES) + '</ol>' + ul(PREVIEW) + '<p><b>风险：</b></p>' + ul(RISKS5)
  + '<p class="src">上架文案只是草稿：发布、定价、回复买家都由你本人确认后操作。</p>'))

S.append(sec('mindset','02','年薪四档的 AI 思维（全部为推断）','yellow',
  table(['档位','要解决的问题','评估闭环','对抗检查','目标函数'], [[f'<b>{e(a)}</b>'] + [e(c) for c in r] for a,*r in MINDSET])))

cards = ''
for x in rows:
    st = f"{x['stars']:,}" if isinstance(x['stars'], int) else '未取到（API 限流）'
    cards += f'''<article class="repo"><img src="diagrams/repo-{x['rank']:02d}.svg" alt="{e(x['full'])} 评分图" loading="lazy" width="640" height="260">
<p><a href="https://github.com/{e(x['full'])}">{e(x['full'])}</a> · <span class="tag t-{e(x['tag'])}">{e(x['tag'])}</span> · {x['total']} 分</p>
<p class="meta">最新 commit {e(x['sha'])} · {e(x['date'])} · 许可 {e(str(x['lic']))} · star {st}</p><p>{e(x['trial'])}</p></article>'''
top3 = [x for x in rows][:3]
S.append(sec('repos','03','20 个仓库：核验、评分、实测','blue',
  '<p>评分：业务适配 40 · 本地远程协同 30 · 运行追踪恢复 20 · 维护许可 10。commit、许可证、star 都是本次核验的结果（上海时间 2026-12-17）；后 5 个仓库因 GitHub API 限流，用 git clone 取 commit、用原始 LICENSE 文件取许可，没取到 star。分数是针对本方向的主观评分。</p>'
  + '<img class="wide" src="media/scores.svg" alt="20 个仓库总分排序图" width="760" height="580">'
  + '<h3>Top 3 本机实测</h3>' + table(['仓库','结论','记录'], [[e(x['full']), e(x['trial']), 'trials/' + {'gitbrent/PptxGenJS':'t2_out.json、t5_out.json','marp-team/marp-cli':'t4_out.json','scanny/python-pptx':'t3_out.json'}.get(x['full'],'')] for x in top3])
  + '<p class="src">复现命令：<code>cd trials &amp;&amp; npm i &amp;&amp; node dump_decks.mjs &amp;&amp; node t2_pptxgenjs.mjs &amp;&amp; python3 t3_python_pptx.py</code>；Marp：<code>CHROME_PATH=&lt;chromium 路径&gt; npx marp --no-stdin --pptx out/pgjs-promo.md -o out/marp/promo.pptx &amp;&amp; python3 t4_marp_readback.py</code></p>'
  + '<h3>最值得移植的机制</h3><p>Marp 的写法：<b>讲述提示写在 HTML 注释里，导出时变成演讲者备注</b>。本方向把它扩成「一份故事线 → 三个出口」：网页预览、PptxGenJS 的 .pptx（addNotes）、python-pptx 的可编辑源文件（notes_slide），备注文字逐字相同（第 4 轮核对）。下一步移植 pandoc / pptx-automizer 的「套用参考模板」，让企业买家换上自己公司的母版。</p>'
  + '<h3>排除了哪些、为什么</h3>' + ul([f"{x['full']}：{x['trial']}" for x in rows if x['port']=='排除'])
  + '<img class="wide" src="media/branch.svg" alt="三分支图：正常、超时、人工退回" width="900" height="420">'
  + '<div class="repos">' + cards + '</div>'))

S.append(sec('first','04','第一性原理 7 问','red',
  '<ol class="seven">' + ''.join(f'<li><b>{e(q)}</b><span>{e(a)}</span></li>' for q,a in SEVEN) + '</ol><h3>结论和行动</h3>' + ul(ACTIONS)))

TOOL = '''<p id="g-audience" class="aud"></p>
<div class="gen">
<form class="g-in" onsubmit="return false" aria-label="输入要点">
<fieldset class="scenes"><legend>场景</legend>
<label><input type="radio" name="g-scene" value="promo" checked> 晋升答辩</label>
<label><input type="radio" name="g-scene" value="review"> 季度复盘</label>
<label><input type="radio" name="g-scene" value="kickoff"> 立项汇报</label></fieldset>
<div class="row2"><label>名字 / 项目名 <input id="g-name" autocomplete="off"></label><label>时长（分钟） <input id="g-minutes" inputmode="numeric" autocomplete="off"></label></div>
<div id="g-fields"></div>
<div class="btns"><button type="button" id="g-example">载入示例</button><button type="button" id="g-clear">清空</button></div>
</form>
<div class="g-out">
<p class="count" id="g-count" aria-live="polite"></p>
<h3>检查结果</h3><ul id="g-issues" class="issues"></ul>
<h3>页序和讲述提示</h3><ol id="g-pages" class="pages"></ol>
<div class="btns"><button type="button" id="g-pptx" class="b-red">导出 .pptx</button><button type="button" id="g-md" class="b-blue">导出 Markdown</button><button type="button" id="g-copy">复制 Markdown</button></div>
<p id="g-status" class="status" role="status"></p><textarea id="g-mdbox" hidden aria-label="Markdown 文本" rows="6"></textarea>
</div></div>'''
PREV = ''.join(f'<figure><img data-img="{k}" alt="样例页 {k[5:]}" width="500" height="281"><figcaption>{e(c)}</figcaption></figure>' for k,c in [('prev-promo-1','晋升样例：封面'),('prev-promo-4','晋升样例：成果页'),('prev-promo-7','晋升样例：归因页'),('prev-kickoff-8','立项样例：规划页')] if k in prev)
S.append(sec('tool','05','结构生成器（在你的浏览器里运行，填的内容不上传）','yellow',
  '<p>选场景，按提示填要点（每行一条；成果用竖线分 3 段：成果 | 数字 | 证据来源）。右边实时给出页序、讲述提示和检查结果；导出的 .pptx 讲述提示在演讲者备注里，有问题时末尾多一页检查结果。输入自动存在本机浏览器里。</p>' + TOOL
  + '<h3>3 套样例 .pptx（python-pptx 生成，文字可编辑，数据虚构）</h3><div class="btns"><button type="button" data-sample="promo">下载晋升答辩样例</button><button type="button" data-sample="review">下载季度复盘样例</button><button type="button" data-sample="kickoff">下载立项汇报样例</button></div>'
  + '<p class="src">下面 4 张是 LibreOffice 打开样例后的截图（不是 AI 图）。在 PowerPoint、WPS、Keynote 里的效果没有实测。</p><div class="prevs">' + PREV + '</div>'
  + '<div class="ai2"><figure><img data-img="stage" alt="AI 生成插图：几何积木搭成的讲台和投影幕" width="900" height="675"><figcaption>AI 生成</figcaption></figure><figure><img data-img="scale" alt="AI 生成插图：说法和证据的天平" width="900" height="675"><figcaption>AI 生成</figcaption></figure></div>'))

S.append(sec('scale','06','100 倍放大：先坏哪里（只分析，不改代码）','blue',
  table(['放大什么','现在的做法','先坏在哪'], [[e(c) for c in r] for r in SCALE])))
S.append(sec('risks','07','20 项风险，对照 HMI 求职主线','red',
  table(['#','风险','对策','和 HMI 主线的关系'], [[str(i+1)] + [e(c) for c in r] for i,r in enumerate(RISKS)])))
S.append(sec('models','08','20 个思维模型 + 补充','yellow',
  '<ol class="models">' + ''.join(f'<li><b>{e(a)}</b>{e(b)}</li>' for a,b in MODELS) + '</ol><h3>补充</h3><ul class="models">' + ''.join(f'<li><b>{e(a)}</b>{e(b)}</li>' for a,b in MODELS_EXTRA) + '</ul>'))
S.append(sec('rounds','09','5 轮去 AI 味：每轮查出并修掉的问题','blue',
  ('<ol class="rounds">' + ''.join(f'<li><b>R{r["n"]} {e(r["title"])}</b><span>发现：{e(r["found"])}</span><span>改法：{e(r["fix"])}</span><span class="m">数字：{e(r["metric"])}</span></li>' for r in rounds) + '</ol>') if rounds else '<p>（迭代进行中）</p>'))

vr = []
if t1: vr.append(['t1 核心逻辑（Node）', f"{t1['summary']['pass']}/{t1['summary']['total']}，其中负样本 {t1['summary']['negatives']} 个", 'trials/t1_out.json'])
if t2: vr.append(['t2 PptxGenJS 生成 3 套', '；'.join(f"{r['scene']} {r['slides']} 页 / 备注 {r['notes']}" for r in t2), 'trials/t2_out.json'])
if t3: vr.append(['t3 python-pptx 可编辑源文件', '；'.join(f"{r['scene']} {r['slides']} 页 / 备注 {r['notes']}" for r in t3), 'trials/t3_out.json'])
if t4: vr.append(['t4 Marp CLI 读回', f"图片型 pptx 文字 {t4['pptx'][0]['text_chars']} 字、备注 {t4['pptx'][0]['notes']}；可编辑模式备注 {t4['pptx'][1]['notes']}、康熙部首 {t4['pptx'][1]['kangxi_radicals']} 个", 'trials/t4_out.json'])
vr.append(['LibreOffice 打开', '6 个 .pptx 转 PDF，页数与预期一致', 'trials/out/pdf/'])
if t5:
    vr.append(['t5 网页工具（Playwright Chromium）', f"{t5['summary']['pass']}/{t5['summary']['total']}；导出 .pptx 被 LibreOffice 打开 {t5.get('exportPdfPages','?')} 页；对外请求 {t5.get('externalRequests','?')} 个", 'trials/t5_out.json'])
    vr.append(['axe 无障碍', f"critical {t5['axe']['critical']} · serious {t5['axe']['serious']}", 'trials/t5_out.json'])
    vr.append(['手机宽度 375px', f"横向溢出 {t5['mobileOverflow']} px", 'trials/t5_out.json'])
t5l = J('trials/t5_live_out.json'); lh = J('trials/live_head.json')
if t5l: vr.append(['线上页面复测（同一套 t5）', f"{t5l['summary']['pass']}/{t5l['summary']['total']}；axe critical {t5l['axe']['critical']} · serious {t5l['axe']['serious']}；375px 溢出 {t5l['mobileOverflow']} px", 'trials/t5_live_out.json'])
if lh: vr.append(['线上文件 HEAD', f"{lh['http200']}/{lh['files']} 返回 HTTP 200（{lh['checked_at']}）", 'trials/live_head.json'])
vr.append(['PowerPoint / WPS / Keynote 打开', '受限：本机没有，等你在自己电脑打开一次', '—'])
vr.append(['真实成交', '没有数据：还没上架', '—'])
S.append(sec('verify','10','验证','ink', table(['检查','结果','原始记录'], vr) + '<p class="src">本页所有价格为建议值，判断标推断，示例数据虚构。仓库：<a href="' + REPO + '">' + REPO + '</a></p>'))

NAV = ''.join(f'<a href="#{i}">{n}</a>' for i,n in [('brief','需求'),('mindset','四档'),('repos','仓库'),('first','七问'),('tool','生成器'),('scale','100 倍'),('risks','风险'),('models','模型'),('rounds','去 AI 味'),('verify','验证')])
HTML = f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(TITLE)}</title><meta name="description" content="{e(LEAD)}"><link rel="stylesheet" href="styles.css"></head><body>
<a class="skip" href="#tool">跳到生成器</a>
<header class="hero"><div class="hero-t"><p class="kick">副业方向 24 · 包豪斯原色版</p><h1>晋升答辩<br>复盘<br>立项汇报</h1><p class="lead">{e(LEAD)}</p>
<p class="hero-links"><a class="b-red" href="#tool">打开生成器</a><a href="#verify">看验证</a><a href="{REPO}">仓库</a></p></div>
<figure class="hero-i"><img data-img="hero" alt="AI 生成插图：六块几何色块排成一行，像一组幻灯片" width="900" height="506"><figcaption>AI 生成</figcaption></figure></header>
<nav class="nav" aria-label="章节">{NAV}</nav><main>{''.join(S)}</main>
<footer><p>方向 24 · 时间均为上海时间 · 示例数据虚构 · 代码 MIT</p></footer>
<script src="assets-data-img.js"></script><script src="assets-data-samples.js"></script><script src="vendor/pptxgen.bundle.js"></script><script src="lib/deck-core.js"></script><script src="app.js"></script>
</body></html>'''
(H/'index.html').write_text(HTML)
print('index', len(HTML), 'repos', len(rows), 'top3', [x['full'] for x in top3], 'prev', list(prev))
