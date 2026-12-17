# t3：python-pptx 读入同一份故事线 JSON，生成「可编辑源文件」母版样例，再读回检查
import json, sys, pathlib
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
here = pathlib.Path(__file__).parent
decks = json.loads((here / 'out' / 'decks.json').read_text())
C = {k: RGBColor.from_string(v) for k, v in {'cream':'F4EFE3','ink':'111111','red':'D7261E','yellow':'F2B705','blue':'1D4E9E'}.items()}
FONT = 'Microsoft YaHei'
def box(s, x, y, w, h, color, shape=MSO_SHAPE.RECTANGLE):
    sh = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h)); sh.fill.solid(); sh.fill.fore_color.rgb = C[color]; sh.line.fill.background(); sh.shadow.inherit = False; return sh  # 第 3 轮：关掉默认阴影
def text(s, x, y, w, h, t, size, bold=False, color='ink'):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)); tf = tb.text_frame; tf.word_wrap = True
    for i, line in enumerate(t if isinstance(t, list) else [t]):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph(); r = p.add_run(); r.text = line
        r.font.size = Pt(size); r.font.bold = bold; r.font.name = FONT; r.font.color.rgb = C[color]
    return tb
rows = []
for d in decks:
    prs = Presentation(); prs.slide_width = Inches(10); prs.slide_height = Inches(5.625)
    blank = prs.slide_layouts[6]
    for p in d['pages']:
        s = prs.slides.add_slide(blank)
        s.background.fill.solid(); s.background.fill.fore_color.rgb = C['cream']
        accent = {'results':'red','plan':'blue','attribution':'yellow'}.get(p['sec'], 'ink')
        if p['kind'] == 'cover':
            box(s, 0, 0, 3.2, 5.625, 'red'); box(s, 2.2, 3.4, 2, 2, 'yellow', MSO_SHAPE.OVAL); box(s, 8.6, 0, 1.4, 1.4, 'blue')
            text(s, 3.6, 1.5, 6, 1.4, p['title'], 30, True); text(s, 3.6, 3.0, 6, 0.6, '  '.join(p['bullets']), 14)
        else:
            box(s, 0.4, 0.35, 0.35, 0.35, accent); text(s, 0.9, 0.2, 8.4, 0.65, p['title'], 22, True)
            box(s, 0.4, 0.95, 9.2, 0.05, 'ink')
            if p['kind'] == 'metric':
                m = p.get('metric') or {}
                n = len(m.get('num') or ''); text(s, 0.4, 1.3, 9.2, 1.5, m.get('num') or '（数字待补）', 40 if n <= 12 else 30 if n <= 18 else 24, True, 'red')
                text(s, 0.4, 2.9, 9.2, 0.8, m.get('what',''), 20)
                text(s, 0.4, 4.2, 9.2, 0.5, '证据：' + (m.get('src') or '待补'), 12, False, 'blue' if m.get('src') else 'red')
            elif p['kind'] == 'statement':
                text(s, 0.4, 1.4, 9.2, 2.6, p['bullets'] or ['（待补）'], 26, True)
            else:
                text(s, 0.5, 1.2, 9.0, 3.9, ['■ ' + b for b in (p['bullets'] or ['（待补）'])], 16)
            text(s, 9.1, 5.15, 0.6, 0.35, str(p['no']), 10)
        s.notes_slide.notes_text_frame.text = '讲述提示：' + p['notes']
    out = here / 'out' / ('pypptx-' + d['scene'] + '.pptx'); prs.save(out)
    back = Presentation(out)
    rows.append({'scene': d['scene'], 'slides': len(back.slides), 'expect': len(d['pages']),
                 'notes': sum(1 for s in back.slides if s.has_notes_slide and s.notes_slide.notes_text_frame.text.startswith('讲述提示')),
                 'editable_text_boxes': sum(1 for s in back.slides for sh in s.shapes if sh.has_text_frame), 'bytes': out.stat().st_size})
(here / 't3_out.json').write_text(json.dumps(rows, ensure_ascii=False, indent=1)); print(json.dumps(rows, ensure_ascii=False))
