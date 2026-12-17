#!/bin/bash
# 方向 24 一键重建：故事线 → t1/t2/t3 → 样例与预览 → 生成页面
set -e
cd "$(dirname "$0")"
mkdir -p vendor examples assets
cp trials/node_modules/pptxgenjs/dist/pptxgen.bundle.js vendor/
cp trials/node_modules/pptxgenjs/LICENSE vendor/PPTXGENJS-LICENSE 2>/dev/null || true
cd trials && node dump_decks.mjs && node t1_core.mjs && node t2_pptxgenjs.mjs && python3 t3_python_pptx.py && cd ..
for k in promo review kickoff; do cp trials/out/pypptx-$k.pptx "examples/样例-$k.pptx"; done
cd trials/out && rm -rf pdf && mkdir -p pdf && timeout 300 soffice -env:UserInstallation=file:///tmp/d24lo --headless --convert-to pdf --outdir pdf pgjs-*.pptx pypptx-*.pptx > /tmp/d24so.log 2>&1 && cd ../..
rm -f assets/prev-*.png
for p in 1 4 7; do pdftoppm -r 48 -png -f $p -l $p -singlefile trials/out/pdf/pypptx-promo.pdf assets/prev-promo-$p; done
pdftoppm -r 48 -png -f 8 -l 8 -singlefile trials/out/pdf/pypptx-kickoff.pdf assets/prev-kickoff-8
for f in trials/out/pdf/*.pdf; do echo "$f $(pdfinfo $f | grep Pages | tr -s ' ')"; done
python3 _gen_site.py
python3 _gen_report.py
