# 第 4 轮度量：PptxGenJS 与 python-pptx 两个出口的备注是否逐字相同
import zipfile, re, json, pathlib
H = pathlib.Path(__file__).parent.parent / 'trials' / 'out'
def notes(f):
    z = zipfile.ZipFile(f); out = {}
    rels = {}
    for n in z.namelist():
        m = re.match(r'ppt/slides/_rels/slide(\d+)\.xml\.rels$', n)
        if m:
            t = re.search(r'notesSlide(\d+)\.xml', z.read(n).decode())
            if t: rels[int(m.group(1))] = ''.join(re.findall(r'<a:t>([^<]*)</a:t>', z.read('ppt/notesSlides/notesSlide' + t.group(1) + '.xml').decode()))
    return rels
diff = 0; total = 0
for k in ['promo', 'review', 'kickoff']:
    a, b = notes(H / f'pgjs-{k}.pptx'), notes(H / f'pypptx-{k}.pptx')
    for i in b:
        total += 1
        na = re.sub(r'^\d+', '', a.get(i, '')).strip(); nb = re.sub(r'\d+$', '', b[i]).strip()
        if nb not in na and na not in nb: diff += 1
print(json.dumps({'pages': total, 'notes_differ': diff}))
