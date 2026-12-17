# t4：Top 3 汇总读回 —— Marp CLI 三种输出对比（html / 图片型 pptx / 实验性可编辑 pptx）
# 先运行：CHROME_PATH=<chromium> npx marp --no-stdin out/pgjs-promo.md -o out/marp/promo.html（--pptx / --pptx --pptx-editable 同理）
import zipfile, re, json, pathlib
here = pathlib.Path(__file__).parent / 'out' / 'marp'
def inspect(f):
    z = zipfile.ZipFile(f); names = z.namelist()
    slides = [n for n in names if re.match(r'ppt/slides/slide\d+\.xml$', n)]
    text = ''.join(''.join(re.findall(r'<a:t>([^<]*)</a:t>', z.read(n).decode('utf8'))) for n in slides)
    kangxi = sum(1 for ch in text if 0x2F00 <= ord(ch) <= 0x2FDF)
    return {'file': f.name, 'bytes': f.stat().st_size, 'slides': len(slides), 'media': len([n for n in names if n.startswith('ppt/media/')]),
            'notes': len([n for n in names if re.match(r'ppt/notesSlides/notesSlide\d+\.xml$', n)]), 'text_chars': len(text), 'kangxi_radicals': kangxi,
            'sample': text[:40]}
html = (here / 'promo.html').read_text()
out = {'html': {'bytes': len(html.encode()), 'notes_divs': html.count('bespoke-marp-note'), 'has_tip': '讲述提示' in html},
       'pptx': [inspect(here / 'promo.pptx'), inspect(here / 'promo-editable.pptx')]}
(pathlib.Path(__file__).parent / 't4_out.json').write_text(json.dumps(out, ensure_ascii=False, indent=1)); print(json.dumps(out, ensure_ascii=False))
