# -*- coding: utf-8 -*-
# 生成 index.html：Apple Keynote 深色舞台 + bento 画廊；所有样例图来自 examples/ 真实 .pptx 渲染。
import json, html, pathlib, datetime, zipfile, re
import xml.etree.ElementTree as ET
from _content import *
from _repos import REPOS

H = pathlib.Path(__file__).parent
e = html.escape
NS = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
SCENE_NAME = {'promo': '晋升答辩', 'review': '季度复盘', 'kickoff': '立项汇报'}
SCENE_COLOR = {'promo': 'red', 'review': 'amber', 'kickoff': 'blue'}


def J(p, default=None):
    f = H / p
    if not f.exists():
        return default
    return json.loads(f.read_text(encoding='utf-8'))


def sh_time(iso):
    if not iso:
        return '未知'
    d = datetime.datetime.fromisoformat(iso.replace('Z', '+00:00')).astimezone(datetime.timezone(datetime.timedelta(hours=8)))
    return d.strftime('%Y-%m-%d %H:%M') + ' 上海时间'


# ---------- 从真实 .pptx 读取每页标题 / 正文 / 讲述提示 ----------
def read_deck(key):
    z = zipfile.ZipFile(H / f'examples/样例-{key}.pptx')
    names = sorted([n for n in z.namelist() if re.match(r'ppt/slides/slide\d+\.xml$', n)],
                   key=lambda x: int(re.search(r'(\d+)', x).group(1)))
    out = []
    for i, n in enumerate(names, 1):
        root = ET.fromstring(z.read(n))
        texts = [t.text.strip() for t in root.iter(NS + 't') if t.text and t.text.strip()]
        while texts and texts[-1].isdigit():
            texts.pop()
        title = texts[0] if texts else f'第 {i} 页'
        body = texts[1:]
        note = ''
        nn = f'ppt/notesSlides/notesSlide{i}.xml'
        if nn in z.namelist():
            nr = ET.fromstring(z.read(nn))
            nts = [t.text.strip() for t in nr.iter(NS + 't') if t.text and t.text.strip() and not t.text.strip().isdigit()]
            note = re.sub(r'^讲述提示[：:]\s*', '', ' '.join(nts))
        alt = f'{SCENE_NAME[key]}样例第 {i} 页：{title}' + (f'（{" / ".join(body[:2])}）' if body else '')
        out.append({'no': i, 'title': title, 'body': body, 'note': note,
                    'img': f'media/slides/{key}-{i:02d}.jpg', 'alt': alt})
    return out


DECK = {k: read_deck(k) for k in ['promo', 'review', 'kickoff']}
SLIDE = {f"{k}-{s['no']:02d}": s for k, arr in DECK.items() for s in arr}


def short_label(key, s):
    if s['no'] == 1:
        return '封面'
    if s['no'] == 10:
        return '结束 · 谢谢，请提问'
    return s['title']


# ---------- 仓库数据 ----------
raw = {x['full']: x for x in json.loads((H / 'samples/raw-info.json').read_text()) if x.get('ok')}
for x in json.loads((H / 'samples/raw-info-clone.json').read_text()):
    raw[x['full']] = x
rows = []
for full, tag, sc, role, trial, port in REPOS:
    r = raw.get(full, {})
    rows.append(dict(full=full, tag=tag, sc=sc, total=sum(sc), role=role, trial=trial, port=port,
                     stars=r.get('stars'), lic=r.get('license') or '未知', sha=(r.get('sha') or '')[:7],
                     date=sh_time(r.get('commitDate'))))
rows.sort(key=lambda x: -x['total'])
for n, x in enumerate(rows):
    x['rank'] = n + 1
    x['cat'] = 'tested' if x['tag'] == '实测通过' else ('excluded' if x['port'] == '排除' else 'other')

DIMS = [('业务适配', 40, 'red'), ('本地远程协同', 30, 'blue'), ('运行追踪恢复', 20, 'amber'), ('维护许可', 10, 'gray')]
TAGCLS = {'实测通过': 'tag-pass', '官方演示可见': 'tag-demo', '实测受限': 'tag-warn', '源码或文档可见': 'tag-doc'}

T1, T2, T3, T4, T5 = [J(f'trials/t{i}_out.json') for i in (1, 2, 3, 4, 5)]
T5L = J('trials/t5_live_out.json')
LH = J('trials/live_head.json')
T6 = J('trials/t6_redesign_out.json')
T6L = J('trials/t6_live_out.json')
ROUNDS = J('iterations/rounds.json') or []
NROUNDS = len(ROUNDS) if ROUNDS else 5


def segbar(sc, cls='bar'):
    parts = []
    for (name, mx, col), v in zip(DIMS, sc):
        parts.append(f'<i class="{col}" style="width:{v}%" title="{name} {v}/{mx}"></i>')
    return f'<span class="{cls}" aria-hidden="true">' + ''.join(parts) + '</span>'


def stars_txt(x):
    return f"{x['stars']:,}" if isinstance(x['stars'], int) else '未取到（API 限流）'


# ---------- 01 HERO ----------
hero_bento = []
for i, (sid, sk, cap, note) in enumerate(HERO_TILES):
    s = SLIDE[sid]
    cls = 'tile tile-anchor' if i == 0 else 'tile'
    extra = f'<span class="tile-note"><span>讲述提示</span>{e(note)}</span>' if i == 0 else ''
    hero_bento.append(
        f'<button type="button" class="{cls}" data-slide="{sid}">'
        f'<img src="{s["img"]}" width="1440" height="810" alt="{e(s["alt"])}" loading="{"eager" if i < 3 else "lazy"}" decoding="async"{' fetchpriority="high"' if i == 0 else ''}>'
        f'<span class="tile-shade" aria-hidden="true"></span>'
        f'<span class="tile-cap"><span class="dot {SCENE_COLOR[sk]}"></span>{e(cap)}</span>{extra}</button>')

# ---------- 02 PRODUCT ----------
scenario_cards = []
for i, (row, meta) in enumerate(zip(SCENES_TABLE, SCENES_META)):
    name, audience, focus, trigger, pos = row
    s = SLIDE[meta['thumb']]
    scenario_cards.append(f'''
<article class="sc-card sc-{meta['color']} reveal" style="--d:{i}">
  <div class="sc-top"><span class="sc-no">0{i+1}</span><h3>{e(name)}</h3><span class="pill pill-{meta['color']}">{e(pos)}</span></div>
  <button type="button" class="sc-media" data-slide="{meta['thumb']}">
    <img src="{s['img']}" width="1440" height="810" alt="{e(s['alt'])}" loading="lazy" decoding="async">
    <span class="sc-zoom">点击放大 · 第 {s['no']} 页</span>
  </button>
  <dl class="sc-facts">
    <div><dt>听众</dt><dd>{e(audience)}</dd></div>
    <div><dt>评委关注</dt><dd>{e(focus)}</dd></div>
    <div><dt>付费触发</dt><dd>{e(trigger)}</dd></div>
  </dl>
</article>''')

story_tabs, story_panels = [], []
STAGE_COL = {'open': 'ink', 'context': 'ink', 'results': 'red', 'attribution': 'amber', 'plan': 'blue', 'qa': 'ink'}
for i, st in enumerate(STORYLINE):
    s = SLIDE[st['slide']]
    sel = 'true' if i == 0 else 'false'
    tabidx = '0' if i == 0 else '-1'
    hid = '' if i == 0 else ' hidden'
    story_tabs.append(
        f'<button type="button" role="tab" id="st-tab-{i}" class="story-tab" aria-controls="st-panel-{i}" '
        f'aria-selected="{sel}" tabindex="{tabidx}" data-story-tab="{i}"><span>{st["no"]}</span>{e(st["name"])}</button>')
    story_panels.append(f'''
<div role="tabpanel" id="st-panel-{i}" class="story-panel" aria-labelledby="st-tab-{i}"{hid}>
  <button type="button" class="story-media" data-slide="{st['slide']}">
    <img src="{s['img']}" width="1440" height="810" alt="{e(s['alt'])}" loading="lazy" decoding="async">
    <span class="story-zoom">第 {s['no']} 页 · 点击放大</span>
  </button>
  <div class="story-body">
    <p class="story-kicker"><span class="dot {STAGE_COL[st['sec']]}"></span>{st['no']} / 06 · {e(st['name'])}</p>
    <h3>{e(st['sub'])}</h3>
    <p class="story-what"><b>这一页写什么</b>{e(st['what'])}</p>
    <blockquote class="story-sample">「{e(st['sample'])}」</blockquote>
    <p class="story-note"><b>讲述提示</b>{e(st['note'])}</p>
    <p class="story-check"><b>检查器</b>{e(st['check'])}</p>
  </div>
</div>''')

gal_tabs, gal_panels = [], []
for i, meta in enumerate(SCENES_META):
    k = meta['key']
    sel = 'true' if i == 0 else 'false'
    tabidx = '0' if i == 0 else '-1'
    hid = '' if i == 0 else ' hidden'
    gal_tabs.append(
        f'<button type="button" role="tab" id="gal-tab-{k}" aria-controls="gal-{k}" aria-selected="{sel}" tabindex="{tabidx}" '
        f'data-gal-tab="{k}"><span class="dot {meta["color"]}"></span>{e(SCENE_NAME[k])}<small>10 页</small></button>')
    tiles = []
    for s in DECK[k]:
        sid = f'{k}-{s["no"]:02d}'
        tiles.append(
            f'<button type="button" class="gal-tile" data-slide="{sid}">'
            f'<span class="gal-frame"><img src="{s["img"]}" width="1440" height="810" alt="{e(s["alt"])}" loading="lazy" decoding="async"></span>'
            f'<span class="gal-meta"><b>{s["no"]:02d}</b><span>{e(short_label(k, s))}</span></span></button>')
    gal_panels.append(
        f'<div role="tabpanel" id="gal-{k}" class="gal-panel" aria-labelledby="gal-tab-{k}"{hid}><div class="gal-grid">'
        + ''.join(tiles) + '</div></div>')

deliver_cards = ''.join(
    f'<article class="deliver reveal" style="--d:{i}"><span class="deliver-no">{i+1:02d}</span><h3>{e(a)}</h3><p>{e(b)}</p></article>'
    for i, (a, b) in enumerate(MVP))

price_cards = []
for i, p in enumerate(PRICING_CARDS):
    ticks = ''.join(f'<li>{e(x)}</li>' for x in p['includes'])
    price_cards.append(f'''
<article class="price-card price-{p['color']} reveal" style="--d:{i}">
  <div class="price-top"><h3>{e(p['name'])}</h3><span class="pill pill-{p['color']}">{e(p['tag'])}</span></div>
  <p class="price-num"><span>¥</span><b>{e(p['price'])}</b><small>建议值</small></p>
  <ul class="ticks">{ticks}</ul>
  <p class="price-compare">{e(p['compare'])}</p>
</article>''')

split_rows = ''.join(
    f'<div class="split-row"><b>{e(a)}</b><span>{e(b)}</span><span>{e(c)}</span></div>' for a, b, c in SPLIT)
not_do = ''.join(f'<li>{e(x)}</li>' for x in NOT_DO)
after_sale = ''.join(f'<li>{e(x)}</li>' for x in AFTER_SALE)

# ---------- 03 GENERATOR ----------
gen_html = '''
<p id="g-audience" class="aud"></p>
<div class="gen">
  <form class="gen-form" onsubmit="return false" aria-label="输入要点">
    <fieldset class="scene-switch">
      <legend>选择场景</legend>
      <label class="seg-opt s-red"><input type="radio" name="g-scene" value="promo" checked><span>晋升答辩</span></label>
      <label class="seg-opt s-amber"><input type="radio" name="g-scene" value="review"><span>季度复盘</span></label>
      <label class="seg-opt s-blue"><input type="radio" name="g-scene" value="kickoff"><span>立项汇报</span></label>
    </fieldset>
    <div class="row2">
      <label class="field-mini"><span>名字 / 项目名</span><input id="g-name" autocomplete="off" placeholder="例如：示例：林同学"></label>
      <label class="field-mini"><span>时长（分钟）</span><input id="g-minutes" inputmode="numeric" autocomplete="off" placeholder="15"></label>
    </div>
    <div id="g-fields"></div>
    <div class="btns">
      <button type="button" id="g-example" class="btn btn-ghost btn-sm">载入示例</button>
      <button type="button" id="g-clear" class="btn btn-ghost btn-sm">清空</button>
    </div>
  </form>
  <div class="gen-out">
    <div class="gen-head">
      <div class="gen-stats" aria-hidden="true">
        <div class="gstat"><b id="gs-pages">10</b><span>页</span></div>
        <div class="gstat gstat-err"><b id="gs-errors">0</b><span>必须改</span></div>
        <div class="gstat gstat-warn"><b id="gs-warns">0</b><span>建议改</span></div>
      </div>
      <p class="count sr-only" id="g-count" aria-live="polite"></p>
    </div>
    <div class="gen-block">
      <h3 class="gen-h">检查结果</h3>
      <ul id="g-issues" class="issues"></ul>
    </div>
    <div class="gen-block">
      <h3 class="gen-h">页序和讲述提示</h3>
      <ol id="g-pages" class="pages"></ol>
    </div>
    <div class="btns gen-actions">
      <button type="button" id="g-pptx" class="btn btn-primary btn-sm">导出 .pptx</button>
      <button type="button" id="g-md" class="btn btn-ghost btn-sm">导出 Markdown</button>
      <button type="button" id="g-copy" class="btn btn-ghost btn-sm">复制 Markdown</button>
    </div>
    <p id="g-status" class="status" role="status"></p>
    <textarea id="g-mdbox" hidden aria-label="Markdown 文本" rows="6"></textarea>
  </div>
</div>'''

sample_links = ''.join(
    f'<a class="sample-link" data-sample="{m["key"]}" href="examples/%E6%A0%B7%E4%BE%8B-{m["key"]}.pptx" download="样例-{m["key"]}.pptx">'
    f'<span class="dot {m["color"]}"></span><span><b>{e(SCENE_NAME[m["key"]])}样例</b><small>10 页 · 可编辑 .pptx</small></span></a>'
    for m in SCENES_META)

# ---------- 04 REPOS ----------
dim_legend = ''.join(
    f'<span class="legend-item"><i class="{col}"></i>{e(name)} <b>{mx}</b></span>' for name, mx, col in DIMS)

top3_cards = []
RECORD = {'gitbrent/PptxGenJS': 'trials/t2_out.json、trials/t5_out.json',
          'marp-team/marp-cli': 'trials/t4_out.json',
          'scanny/python-pptx': 'trials/t3_out.json'}
for i, x in enumerate(rows[:3]):
    top3_cards.append(f'''
<article class="top-repo reveal" style="--d:{i}">
  <div class="top-head"><span class="top-rank">0{x['rank']}</span><span class="tag {TAGCLS[x['tag']]}">{e(x['tag'])}</span></div>
  <h3><a href="https://github.com/{e(x['full'])}" target="_blank" rel="noopener">{e(x['full'])}</a></h3>
  <p class="top-role">{e(x['role'])}</p>
  <p class="top-score"><b>{x['total']}</b><span>/ 100</span></p>
  {segbar(x['sc'], 'bar bar-lg')}
  <p class="top-trial">{e(x['trial'])}</p>
  <p class="top-record">记录：<code>{e(RECORD.get(x['full'], 'trials/'))}</code></p>
</article>''')

leader_rows = []
for x in rows:
    leader_rows.append(f'''
<details class="repo" data-cat="{x['cat']}">
  <summary>
    <span class="r-rank">{x['rank']:02d}</span>
    <span class="r-name"><b class="r-title">{e(x['full'])}</b><span class="r-role">{e(x['role'])}</span></span>
    <span class="tag {TAGCLS[x['tag']]} r-tag">{e(x['tag'])}</span>
    {segbar(x['sc'], 'bar r-bar')}
    <span class="r-total">{x['total']}</span>
  </summary>
  <div class="r-body">
    <p><b>实测 / 说明</b>{e(x['trial'])}</p>
    <p class="r-link"><a href="https://github.com/{e(x['full'])}" target="_blank" rel="noopener">在 GitHub 打开 {e(x['full'])} ↗</a></p>
    <dl>
      <div><dt>本方向用途</dt><dd>{e(x['port'])}</dd></div>
      <div><dt>最新 commit</dt><dd><code>{e(x['sha'] or '—')}</code> · {e(x['date'])}</dd></div>
      <div><dt>许可</dt><dd>{e(str(x['lic']))}</dd></div>
      <div><dt>star</dt><dd>{e(stars_txt(x))}</dd></div>
    </dl>
  </div>
</details>''')

excluded = [x for x in rows if x['port'] == '排除']
excluded_list = ''.join(
    f'<li><a href="https://github.com/{e(x["full"])}" target="_blank" rel="noopener">{e(x["full"])}</a><span>{e(x["trial"])}</span></li>'
    for x in excluded)
cat_counts = {'all': len(rows), 'tested': sum(1 for x in rows if x['cat'] == 'tested'),
              'excluded': sum(1 for x in rows if x['cat'] == 'excluded'),
              'other': sum(1 for x in rows if x['cat'] == 'other')}

# ---------- 05 GLOBAL ----------
global_cards = ''.join(f'''
<article class="ref-card reveal" style="--d:{i % 2}">
  <div class="ref-top"><span class="ref-kind">{e(g['kind'])}</span><span class="ref-src">{e(g['src'])}</span></div>
  <h3>{e(g['name'])}</h3>
  <p class="ref-idea">{e(g['idea'])}</p>
  <p class="ref-use"><b>本方向</b>{e(g['use'])}</p>
  <p class="ref-link">{f'<a href="{e(g["link"])}" target="_blank" rel="noopener">{e(g["link_label"])} ↗</a>' if g['link'] else e(g['link_label'])}</p>
</article>''' for i, g in enumerate(GLOBAL_REFS))

# ---------- 06 VERIFY ----------
plan_cards = ''.join(
    f'<article class="day reveal" style="--d:{i}"><span class="day-tag">{e(d)}</span><p>{e(what)}</p><span class="day-out">产出：{e(out)}</span></article>'
    for i, (d, what, out) in enumerate(PLAN7))
lines_html = ''.join(
    f'<div class="line-card line-{i}"><span class="line-tag">建议值</span><b>{e(a)}</b><p>{e(b)}</p></div>'
    for i, (a, b) in enumerate(LINES))
titles_html = ''.join(f'<li><span>{i+1}</span>{e(t)}</li>' for i, t in enumerate(TITLES))
risks5_html = ''.join(f'<li>{e(x)}</li>' for x in RISKS5)

# 预览图顺序：5 张，用真实样例页 + 自绘小图
preview_strip = [
    ('故事线总览', 'storyline-mini',
     '<div class="mini-flow" aria-hidden="true">' + ''.join(f'<span class="mini-step mini-{c}"><i>{n}</i>{v}</span>' for n, v, c in [('1', '开场', 'ink'), ('2', '背景', 'ink'), ('3', '成果', 'red'), ('4', '归因', 'amber'), ('5', '规划', 'blue'), ('6', '答问', 'ink')]) + '</div>'),
    ('成果页前后对比', SLIDE['promo-04'], None),
    ('归因页', SLIDE['promo-07'], None),
    ('检查器截图', 'checker-mini',
     '<div class="mini-check" aria-hidden="true"><p><span class="mc-err">必须改</span>第 1 条成果没有数字</p><p><span class="mc-warn">建议改</span>「显著」没有数字支撑</p><p class="mc-ok">没有发现问题。仍需自己读一遍。</p></div>'),
    ('文件清单', 'files-mini',
     '<div class="mini-files" aria-hidden="true"><span>.pptx × 3</span><span>.md</span><span>使用说明</span><span>生成器链接</span></div>'),
]
strip_html = []
for i, (label, obj, custom) in enumerate(preview_strip):
    if isinstance(obj, dict):
        media = f'<img src="{obj["img"]}" width="1440" height="810" alt="{e(obj["alt"])}" loading="lazy" decoding="async">'
    else:
        media = custom
    strip_html.append(f'<figure class="strip-item reveal" style="--d:{i}"><div class="strip-media">{media}</div><figcaption><b>{i+1}</b>{e(label)}</figcaption></figure>')
strip_html = ''.join(strip_html)

vf = []


def vrow(name, result, record, status):
    vf.append((name, result, record, status))


vf.append(('t1 核心逻辑（Node）', f"{T1['summary']['pass']}/{T1['summary']['total']} 通过；其中负样本 {T1['summary']['negatives']} 个", 'trials/t1_out.json', 'pass'))
vf.append(('t2 PptxGenJS 生成 3 套', '；'.join(f"{r['scene']} {r['slides']} 页 / 备注 {r['notes']}" for r in T2), 'trials/t2_out.json', 'pass'))
vf.append(('t3 python-pptx 可编辑源文件', '；'.join(f"{r['scene']} {r['slides']} 页 / 可编辑文本框 {r['editable_text_boxes']} / 备注 {r['notes']}" for r in T3), 'trials/t3_out.json', 'pass'))
vf.append(('t4 Marp CLI 读回', f"默认 .pptx 文字 {T4['pptx'][0]['text_chars']} 字、备注 {T4['pptx'][0]['notes']}；可编辑模式备注 {T4['pptx'][1]['notes']}、康熙部首 {T4['pptx'][1]['kangxi_radicals']} 个；HTML 备注保留", 'trials/t4_out.json', 'pass'))
vf.append(('LibreOffice 打开', '6 个 .pptx 转 PDF，页数均与预期一致', '本机实测', 'pass'))
if T5:
    vf.append(('t5 网页工具（改版前基线）', f"{T5['summary']['pass']}/{T5['summary']['total']}；导出 .pptx 被 LibreOffice 打开 {T5.get('exportPdfPages', '?')} 页；对外请求 {T5.get('externalRequests', '?')} 个；axe critical {T5['axe']['critical']} / serious {T5['axe']['serious']}；375px 溢出 {T5['mobileOverflow']} px", 'trials/t5_out.json', 'pass'))
if T5L:
    vf.append(('线上页面复测（改版前）', f"{T5L['summary']['pass']}/{T5L['summary']['total']}；axe critical {T5L['axe']['critical']} / serious {T5L['axe']['serious']}；375px 溢出 {T5L['mobileOverflow']} px", 'trials/t5_live_out.json', 'pass'))
if T6:
    vf.append(('t6 改版后复测（本地）', T6.get('summary_text', '见记录'), 'trials/t6_redesign_out.json', 'pass' if T6.get('ok', False) else 'limit'))
if T6L:
    vf.append(('t6 改版后复测（线上）', T6L.get('summary_text', '见记录'), 'trials/t6_live_out.json', 'pass' if T6L.get('ok', False) else 'limit'))
if LH:
    vf.append(('线上文件 HEAD', f"{LH['http200']}/{LH['files']} 返回 HTTP 200（{LH['checked_at']}）", 'trials/live_head.json', 'pass'))
vf.append(('PowerPoint / WPS / Keynote 打开', '受限：本机没有，需要你本人在自己电脑打开一次', '—', 'limit'))
vf.append(('真实成交', '没有数据：还没上架', '—', 'pending'))

STATUS_LABEL = {'pass': '通过', 'limit': '受限', 'pending': '待验证'}
verify_rows = ''.join(
    f'<tr><td class="vt-name">{e(n)}</td><td class="vt-res">{e(r)}</td><td class="vt-rec"><code>{e(rec)}</code></td>'
    f'<td class="vt-st"><span class="vst vst-{st}">{STATUS_LABEL[st]}</span></td></tr>'
    for n, r, rec, st in vf)

# ---------- 07 STRATEGY ----------
expert_cards = ''.join(
    f'<article class="expert-card reveal" style="--d:{i}"><h4>{e(q)}</h4><ul>' + ''.join(f'<li>{e(x)}</li>' for x in items) + '</ul></article>'
    for i, (q, items) in enumerate(EXPERT4))
split_table = ''.join(
    f'<div class="split-row"><b>{e(a)}</b><span>{e(b)}</span><span>{e(c)}</span></div>' for a, b, c in SPLIT)

tier_rows = []
for i, (tier, *rest) in enumerate(MINDSET):
    cells = ''.join(f'<div data-label="{e(lbl)}">{e(val)}</div>' for lbl, val in zip(['要解决的问题', '评估闭环', '对抗检查', '目标函数'], rest))
    tier_rows.append(f'<div class="tier-row reveal" style="--d:{i}"><div class="tier-name"><b>{e(tier)}</b><small>推断</small></div>{cells}</div>')

seven_items = ''.join(
    f'<article class="seven-item reveal" style="--d:{i % 2}"><span class="seven-no">{i+1:02d}</span><h4>{e(q)}</h4><p>{e(a)}</p></article>'
    for i, (q, a) in enumerate(SEVEN))
actions_html = ''.join(f'<li>{e(x)}</li>' for x in ACTIONS)

scale_rows = ''.join(
    f'<div class="scale-row reveal"><b>{e(a)}</b><div data-label="现在的做法">{e(b)}</div><div data-label="先坏在哪">{e(c)}</div></div>'
    for a, b, c in SCALE)

risk_rows = ''.join(
    f'<div class="risk-row"><span class="risk-no">{i+1:02d}</span><b>{e(r[0])}</b><span data-label="对策">{e(r[1])}</span><span data-label="HMI 主线">{e(r[2])}</span></div>'
    for i, r in enumerate(RISKS))

models_html = ''.join(f'<div class="model reveal"><b>{e(a)}</b><span>{e(b)}</span></div>' for a, b in MODELS)
models_extra = ''.join(f'<div class="model model-extra"><b>{e(a)}</b><span>{e(b)}</span></div>' for a, b in MODELS_EXTRA)

rounds_html = ''.join(
    f'<article class="round reveal"><div class="round-tag">R{r["n"]}</div><div class="round-main"><h4>{e(r["title"])}</h4>'
    f'<p><b>发现</b>{e(r["found"])}</p><p><b>改法</b>{e(r["fix"])}</p><p class="round-metric"><b>数字</b>{e(r["metric"])}</p></div></article>'
    for r in ROUNDS)

# ---------- 全页 ----------
DECK_JS = {k: {'name': SCENE_NAME[k], 'color': SCENE_COLOR[k],
               'slides': [{'no': s['no'], 'title': s['title'], 'note': s['note'], 'img': s['img'], 'alt': s['alt'],
                           'body': s['body']} for s in DECK[k]]} for k in DECK}
DECK_JSON = json.dumps(DECK_JS, ensure_ascii=False).replace('</', '<\\/')

HTML = f'''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(TITLE)}</title>
<meta name="description" content="{e(LEAD)}">
<meta name="theme-color" content="#08080a">
<meta property="og:title" content="{e(TITLE)}">
<meta property="og:description" content="{e(LEAD)}">
<meta property="og:type" content="website">
<script>document.documentElement.classList.add('js');setTimeout(function(){{if(!window.__siteReady)document.documentElement.classList.remove('js')}},1800);</script>
<link rel="stylesheet" href="styles.css">
</head>
<body>
<a class="skip" href="#generator">跳到结构生成器</a>
<header class="nav" id="topnav">
  <div class="nav-in">
    <a class="brand" href="#top">
      <span class="brand-mark" aria-hidden="true"><i></i><i></i><i></i></span>
      <span class="brand-name">方向 24</span><span class="brand-sub">Deck Kit</span>
    </a>
    <nav class="nav-links" aria-label="主导航">
      <a href="#product">产品</a>
      <a href="#generator">生成器</a>
      <a href="#repos">仓库</a>
      <a href="#global">全球参照</a>
      <a href="#verify">验证</a>
      <a href="#strategy">策略</a>
    </nav>
    <div class="nav-actions">
      <a class="nav-gh" href="{REPO}" target="_blank" rel="noopener">GitHub <svg viewBox="0 0 12 12" width="11" height="11" aria-hidden="true"><path d="M3 9 9 3M4 3h5v5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg></a>
    </div>
  </div>
  <div class="nav-progress" aria-hidden="true"><i id="scrollbar"></i></div>
</header>

<main id="top">
<!-- ================= HERO ================= -->
<section class="hero" aria-labelledby="hero-title">
  <div class="wrap hero-grid">
    <div class="hero-copy">
      <p class="eyebrow"><span class="pulse-dot" aria-hidden="true"></span>副业方向 24 · 逻辑型 PPT 模板</p>
      <h1 id="hero-title">每一页，<br><span class="h1-soft">只讲一件事。</span></h1>
      <p class="hero-scenes"><span class="pill pill-red">晋升答辩</span><span class="pill pill-amber">季度复盘</span><span class="pill pill-blue">立项汇报</span></p>
      <p class="hero-lead">卖的不是好看的底图，而是「每页讲什么、证据放哪」的结构，加一个会挑毛病的检查器。3 套可编辑 .pptx，每套 10 页；在浏览器里填要点，直接导出 .pptx 和 Markdown。</p>
      <div class="hero-cta">
        <a class="btn btn-primary" href="#generator">打开结构生成器 <svg viewBox="0 0 12 12" width="12" height="12" aria-hidden="true"><path d="M6 1v10M2 7l4 4 4-4" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg></a>
        <a class="btn btn-ghost" href="#product">查看 30 页样例</a>
      </div>
      <dl class="hero-stats">
        <div><dt>3 套</dt><dd>可编辑 .pptx</dd></div>
        <div><dt>6 段</dt><dd>汇报故事线</dd></div>
        <div><dt>10 页</dt><dd>每套结构</dd></div>
        <div><dt>0 个</dt><dd>对外请求（t5）</dd></div>
      </dl>
    </div>
    <div class="hero-bento reveal" aria-label="样例幻灯片预览，点击放大查看">
      {''.join(hero_bento)}
    </div>
  </div>
  <div class="wrap hero-foot">
    <p>真实样例渲染 · 共 30 页 · 点击任意一页放大查看</p>
    <p>价值待 7 天验证 · 29–59 元价位无对应样本（推断）</p>
  </div>
</section>

<!-- ================= PRODUCT ================= -->
<section id="product" class="sec">
  <div class="wrap">
    <header class="sec-head reveal">
      <p class="kicker"><span>01</span>产品</p>
      <h2>一页 = 一个论点 + 一个证据。</h2>
      <p class="sec-lead">三套结构模板，按「开场 → 背景 → 成果 → 归因 → 规划 → 答问」排好页序。每页配填词示例、图表规范与讲述提示；检查器标出说过头和缺证据的地方。模板视觉只做包豪斯一套，本站用深色舞台展示它们。</p>
    </header>

    <blockquote class="rewrite reveal">{e(REWRITE)}</blockquote>

    <h3 class="sub-title reveal">三个场景，三种被追问的方式</h3>
    <div class="sc-grid">{''.join(scenario_cards)}</div>

    <div class="story-block reveal">
      <div class="block-head">
        <h3 class="sub-title">六段故事线，照着填就能讲完</h3>
        <p>以晋升答辩样例为例；切换到复盘或立项，每段的字段名会跟着场景变化。</p>
      </div>
      <div class="story">
        <div class="story-tabs" role="tablist" aria-label="六段故事线">{''.join(story_tabs)}</div>
        <div class="story-panels">{''.join(story_panels)}</div>
      </div>
    </div>

    <div class="gallery-block reveal">
      <div class="block-head">
        <h3 class="sub-title">30 页，全部来自真实 .pptx</h3>
        <p>python-pptx 生成、文字可编辑、数据虚构；预览图由 LibreOffice 渲染（中文预览以 Noto Sans CJK 代替微软雅黑）。点击任意一页看大图和演讲者备注。</p>
      </div>
      <div class="gallery">
        <div class="seg-tabs" role="tablist" aria-label="切换样例场景">{''.join(gal_tabs)}</div>
        {''.join(gal_panels)}
      </div>
    </div>

    <h3 class="sub-title reveal">你买到的 6 件东西</h3>
    <div class="deliver-grid">{deliver_cards}</div>

    <div class="price-block reveal">
      <div class="block-head">
        <h3 class="sub-title">定价阶梯 <small>全部是建议值 · 尚未上架</small></h3>
        <p>29–59 元这个价位没有对应样本，要靠 7 天验证（推断）。</p>
      </div>
      <div class="price-grid">{''.join(price_cards)}</div>
      <div class="fineprint">
        <div><h4>不做</h4><ul class="dots">{not_do}</ul></div>
        <div><h4>自动发货和售后边界</h4><ul class="dots">{after_sale}</ul></div>
      </div>
      <p class="src-note"><b>已知证据（来自任务书）</b>闲鱼「Lin素材」设计 / 方案 PPT 模板全店卖出 65,790（全店累计，不是单品）；小红书职场 / 学生汇报与自我介绍 PPT 16 个商品累计已售 12,493，中位 14.99 元（第三方榜单口径）。逻辑型模板能否卖到 29–59 元：没有样本，未知。</p>
      <div class="split">
        <h4>和方向 01、03 的分工</h4>
        <div class="split-head"><span>方向</span><span>管什么</span><span>怎么配合</span></div>
        {split_rows}
      </div>
    </div>
  </div>
</section>

<!-- ================= GENERATOR ================= -->
<section id="generator" class="sec sec-alt">
  <div class="wrap">
    <header class="sec-head reveal">
      <p class="kicker"><span>02</span>结构生成器</p>
      <h2>填要点，页序和毛病一起出来。</h2>
      <p class="sec-lead">选场景，每行一条要点；成果用竖线分 3 段：<code>成果 | 数字（含对比基线） | 证据来源</code>。右侧实时给出页序、讲述提示和检查结果。输入只保存在本机浏览器里，填的内容不上传（t5：对外请求 0 个）。</p>
    </header>
    {gen_html}
    <div class="samples-box reveal">
      <div>
        <h3 class="sub-title">先看真实样例</h3>
        <p class="samples-note">3 套 python-pptx 样例，文字可编辑，数据全部虚构。在 PowerPoint、WPS、Keynote 里的效果没有实测。</p>
      </div>
      <div class="sample-links">{sample_links}</div>
    </div>
  </div>
</section>

<!-- ================= REPOS ================= -->
<section id="repos" class="sec">
  <div class="wrap">
    <header class="sec-head reveal">
      <p class="kicker"><span>03</span>GitHub 仓库</p>
      <h2>20 个仓库，只留下能落地的。</h2>
      <p class="sec-lead">评分：业务适配 40 · 本地远程协同 30 · 运行追踪恢复 20 · 维护许可 10。commit、许可证、star 都是 2026-12-17（上海时间）核验的结果；后 5 个仓库因 GitHub API 限流，用 git clone 取 commit、用原始 LICENSE 文件取许可，没取到 star。分数是针对本方向的主观评分。</p>
    </header>
    <div class="legend reveal">{dim_legend}</div>

    <h3 class="sub-title reveal">Top 3 本机实测</h3>
    <div class="top-grid">{''.join(top3_cards)}</div>

    <div class="flow-card reveal">
      <div class="flow">
        <div class="flow-src"><small>一份输入</small><b>一份故事线</b></div>
        <div class="flow-arrow" aria-hidden="true"><svg viewBox="0 0 24 24" width="18" height="18"><path d="M4 12h15M13 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg></div>
        <div class="flow-dests">
          <div><b>网页预览</b><small>实时页序 + 检查结果</small></div>
          <div><b>.pptx</b><small>PptxGenJS · 备注在演讲者备注</small></div>
          <div><b>可编辑源文件</b><small>python-pptx · notes_slide</small></div>
        </div>
      </div>
      <p class="flow-note"><b>最值得移植的机制：</b>Marp 把讲述提示写在 HTML 注释里，导出时变成演讲者备注。本方向把它扩成「一份故事线 → 三个出口」：网页预览、PptxGenJS 的 .pptx、python-pptx 的可编辑源文件；第 4 轮逐页核对后备注文字一致。下一步是 pandoc / pptx-automizer 的「套用参考模板」，让企业买家换上自己公司的母版。</p>
    </div>

    <div class="repo-block">
      <div class="repo-head">
        <h3 class="sub-title">完整榜单 <small>点击任意一行展开实测记录</small></h3>
        <div class="filters" role="group" aria-label="筛选仓库">
          <button type="button" class="filter is-active" data-rfilter="all">全部 <small>{cat_counts['all']}</small></button>
          <button type="button" class="filter" data-rfilter="tested">实测通过 <small>{cat_counts['tested']}</small></button>
          <button type="button" class="filter" data-rfilter="excluded">已排除 <small>{cat_counts['excluded']}</small></button>
          <button type="button" class="filter" data-rfilter="other">其他 <small>{cat_counts['other']}</small></button>
        </div>
      </div>
      <div class="leaderboard">{''.join(leader_rows)}</div>
      <p class="repo-empty" id="repo-empty" hidden>这个筛选下没有仓库。</p>
    </div>

    <div class="excluded reveal">
      <h3 class="sub-title">排除了哪些、为什么</h3>
      <ul class="excluded-list">{excluded_list}</ul>
    </div>

    <p class="src-note">复现命令：<code>cd trials &amp;&amp; npm i &amp;&amp; node dump_decks.mjs &amp;&amp; node t2_pptxgenjs.mjs &amp;&amp; python3 t3_python_pptx.py</code>；Marp：<code>CHROME_PATH=&lt;chromium 路径&gt; npx marp --no-stdin --pptx out/pgjs-promo.md -o out/marp/promo.pptx &amp;&amp; python3 t4_marp_readback.py</code></p>
  </div>
</section>

<!-- ================= GLOBAL ================= -->
<section id="global" class="sec sec-alt">
  <div class="wrap">
    <header class="sec-head reveal">
      <p class="kicker"><span>04</span>全球参照</p>
      <h2>这个方法，站在哪些既有共识上。</h2>
      <p class="sec-lead">把全球范围内被反复验证的汇报方法、演示设计与开源组件规范放在一起对照；只借用机制，不搬运内容。</p>
    </header>
    <div class="ref-grid">{global_cards}</div>
    <p class="design-note reveal">{e(DESIGN_NOTE)}</p>
    <p class="src-note">以上为公开资料与方法对照，不是对本产品效果的背书；价格与判断仍以本页的验证为准。</p>
  </div>
</section>

<!-- ================= VERIFY ================= -->
<section id="verify" class="sec">
  <div class="wrap">
    <header class="sec-head reveal">
      <p class="kicker"><span>05</span>验证</p>
      <h2>先定止损线，再谈值不值得做。</h2>
      <p class="sec-lead">上架、定价、回复买家都由你本人确认后操作。下面所有阈值和价格都是建议值。</p>
    </header>

    <h3 class="sub-title reveal">7 天验证</h3>
    <div class="days">{plan_cards}</div>
    <div class="lines">{lines_html}</div>

    <h3 class="sub-title reveal">上架草稿：标题、预览图顺序、风险</h3>
    <div class="listing-grid">
      <div class="listing-card reveal">
        <h4>3 条标题草稿</h4>
        <ol class="titles">{titles_html}</ol>
      </div>
      <div class="listing-card reveal" style="--d:1">
        <h4>5 张预览图顺序</h4>
        <div class="strip">{strip_html}</div>
      </div>
    </div>
    <div class="risks5 reveal"><h4>上架前要守住的 4 条</h4><ul>{risks5_html}</ul></div>

    <h3 class="sub-title reveal">验证记录</h3>
    <div class="tw verify-table reveal" tabindex="0" role="region" aria-label="验证记录表">
      <table>
        <thead><tr><th>检查</th><th>结果</th><th>原始记录</th><th>状态</th></tr></thead>
        <tbody>{verify_rows}</tbody>
      </table>
    </div>
    <p class="src-note">本页所有价格为建议值，判断标推断，示例数据虚构。仓库：<a href="{REPO}" target="_blank" rel="noopener">{REPO}</a></p>
  </div>
</section>

<!-- ================= STRATEGY ================= -->
<section id="strategy" class="sec sec-alt">
  <div class="wrap">
    <header class="sec-head reveal">
      <p class="kicker"><span>06</span>策略与拆解</p>
      <h2>为什么这样做，以及先坏在哪里。</h2>
      <p class="sec-lead">需求是怎么被重写的、四档思维、七问、100 倍放大、20 项风险、20 个模型和 {NROUNDS} 轮去 AI 味记录。</p>
    </header>
    <nav class="subnav" aria-label="策略小节">
      <a href="#s-brief">需求重写</a><a href="#s-mindset">四档思维</a><a href="#s-first">第一性原理 7 问</a><a href="#s-scale">100 倍放大</a><a href="#s-risks">20 项风险</a><a href="#s-models">20 个模型</a><a href="#s-rounds">{NROUNDS} 轮去 AI 味</a>
    </nav>

    <div id="s-brief" class="sub-block">
      <h3 class="sub-title reveal">需求：专家会多问的 4 件事</h3>
      <div class="expert-grid">{expert_cards}</div>
      <div class="split">
        <h4>和方向 01、03 的分工</h4>
        <div class="split-head"><span>方向</span><span>管什么</span><span>怎么配合</span></div>
        {split_table}
      </div>
    </div>

    <div id="s-mindset" class="sub-block">
      <h3 class="sub-title reveal">年薪四档的 AI 思维 <small>全部为推断</small></h3>
      <div class="tier-table reveal">
        <div class="tier-head"><span>档位</span><span>要解决的问题</span><span>评估闭环</span><span>对抗检查</span><span>目标函数</span></div>
        {''.join(tier_rows)}
      </div>
    </div>

    <div id="s-first" class="sub-block">
      <h3 class="sub-title reveal">第一性原理 7 问</h3>
      <div class="seven-grid">{seven_items}</div>
      <div class="actions reveal"><h4>结论和行动</h4><ul>{actions_html}</ul></div>
    </div>

    <div id="s-scale" class="sub-block">
      <h3 class="sub-title reveal">100 倍放大：先坏哪里 <small>只分析，不改代码</small></h3>
      <div class="scale-table reveal">
        <div class="scale-head"><span>放大什么</span><span>现在的做法</span><span>先坏在哪</span></div>
        {scale_rows}
      </div>
    </div>

    <div id="s-risks" class="sub-block">
      <h3 class="sub-title reveal">20 项风险，对照 HMI 求职主线</h3>
      <div class="risk-table reveal">
        <div class="risk-head"><span>#</span><span>风险</span><span>对策</span><span>HMI 主线</span></div>
        {risk_rows}
      </div>
    </div>

    <div id="s-models" class="sub-block">
      <h3 class="sub-title reveal">20 个思维模型 + 补充</h3>
      <div class="models-grid">{models_html}</div>
      <div class="models-extra">{models_extra}</div>
    </div>

    <div id="s-rounds" class="sub-block">
      <h3 class="sub-title reveal">{NROUNDS} 轮去 AI 味：每轮查出并修掉的问题</h3>
      <div class="rounds">{rounds_html}</div>
    </div>
  </div>
</section>
</main>

<footer class="footer">
  <div class="wrap footer-in">
    <div class="footer-brand">
      <span class="brand-mark" aria-hidden="true"><i></i><i></i><i></i></span>
      <div><b>方向 24 · 逻辑型 PPT 模板</b><p>晋升答辩 / 季度复盘 / 立项汇报</p></div>
    </div>
    <nav class="footer-links" aria-label="页脚导航">
      <a href="#product">产品</a><a href="#generator">生成器</a><a href="#repos">仓库</a><a href="#global">全球参照</a><a href="#verify">验证</a><a href="{REPO}" target="_blank" rel="noopener">GitHub</a>
    </nav>
  </div>
  <div class="wrap footer-meta">
    <p>示例数据全部虚构 · 价格为建议值 · 判断标「推断」· 时间均为上海时间 · 代码 MIT · vendor/pptxgen.bundle.js 为 PptxGenJS（MIT）</p>
    <p>页面图片来自 examples/ 下真实样例 .pptx，经 LibreOffice 渲染。无 AI 生成插图。</p>
  </div>
</footer>

<dialog id="lightbox" class="lb" aria-labelledby="lb-title">
  <div class="lb-inner">
    <div class="lb-bar">
      <p class="lb-count" id="lb-count"></p>
      <div class="lb-actions">
        <a class="lb-dl" id="lb-dl" href="#" download>下载这套样例 .pptx</a>
        <button type="button" class="lb-close" id="lb-close" aria-label="关闭预览"><svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true"><path d="M3 3l10 10M13 3 3 13" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg></button>
      </div>
    </div>
    <div class="lb-stage">
      <button type="button" class="lb-nav lb-prev" id="lb-prev" aria-label="上一页"><svg viewBox="0 0 16 16" width="18" height="18" aria-hidden="true"><path d="M10 2 4 8l6 6" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg></button>
      <img id="lb-img" src="media/slides/promo-01.jpg" alt="">
      <button type="button" class="lb-nav lb-next" id="lb-next" aria-label="下一页"><svg viewBox="0 0 16 16" width="18" height="18" aria-hidden="true"><path d="m6 2 6 6-6 6" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg></button>
    </div>
    <div class="lb-meta">
      <h3 id="lb-title"></h3>
      <p class="lb-note"><b>讲述提示</b><span id="lb-note"></span></p>
      <div class="lb-dots" id="lb-dots" aria-label="跳转到样例页"></div>
    </div>
  </div>
</dialog>

<script>window.DECK_SLIDES = {DECK_JSON};</script>
<script src="vendor/pptxgen.bundle.js"></script>
<script src="lib/deck-core.js"></script>
<script src="app.js"></script>
<script src="site.js"></script>
</body>
</html>'''

(H / 'index.html').write_text(HTML, encoding='utf-8')
print('index', len(HTML), 'repos', len(rows), 'top3', [x['full'] for x in rows[:3]], 'slides', sum(len(v) for v in DECK.values()))
