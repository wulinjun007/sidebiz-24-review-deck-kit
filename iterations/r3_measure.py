# 第 3 轮度量：成果页大数字在 LibreOffice 渲染后是否被折成两行；python-pptx 形状是否带阴影
import json, subprocess, pathlib, zipfile, re
H = pathlib.Path(__file__).parent.parent / 'trials' / 'out'
decks = json.loads((H / 'decks.json').read_text())
res = {'wrapped': [], 'checked': 0, 'shadow_shapes': 0}
for d in decks:
    for pre in ['pgjs', 'pypptx']:
        pdf = H / 'pdf' / f'{pre}-{d["scene"]}.pdf'
        for p in d['pages']:
            if p['kind'] != 'metric': continue
            num = (p.get('metric') or {}).get('num', '')
            if not num: continue
            txt = subprocess.run(['pdftotext', '-layout', '-f', str(p['no']), '-l', str(p['no']), str(pdf), '-'], capture_output=True, text=True).stdout
            lines = [re.sub(r'\s+', '', l) for l in txt.splitlines()]
            res['checked'] += 1
            if not any(re.sub(r'\s+', '', num) in l for l in lines): res['wrapped'].append(f'{pre}-{d["scene"]} p{p["no"]}: {num}')
    z = zipfile.ZipFile(H / f'pypptx-{d["scene"]}.pptx')
    for n in z.namelist():
        if re.match(r'ppt/slides/slide\d+\.xml$', n):
            x = z.read(n).decode('utf8')
            # python-pptx 默认形状引用主题效果（effectRef idx=2 → 阴影）；显式 <a:effectLst/> 才是关掉
            for sp in re.findall(r'<p:sp>.*?</p:sp>', x, flags=re.S):
                if re.search(r'<a:effectRef idx="[1-9]"', sp) and '<a:effectLst/>' not in sp: res['shadow_shapes'] += 1
print(json.dumps(res, ensure_ascii=False))
