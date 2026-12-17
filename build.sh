#!/bin/bash
# 方向 24 重建：重新生成 index.html 与 report.md / README.md
# 默认不重渲染样例图；需要时运行 RENDER_SLIDES=1 ./build.sh 或 ./render_slides.sh
set -e
cd "$(dirname "$0")"
if [ "${RENDER_SLIDES:-0}" = "1" ]; then ./render_slides.sh; fi
python3 _gen_site.py
python3 _gen_report.py
