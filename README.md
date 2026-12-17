# 方向 24｜晋升答辩 / 复盘 / 立项汇报：逻辑型 PPT 模板

卖的是「每页讲什么、证据放哪」的结构，加一个会挑毛病的检查器；视觉只做包豪斯一套。值得做 7 天验证，但 29–59 元这个价位没有对应样本，要靠这 7 天验证（推断）。

- 页面：https://wulinjun007.github.io/sidebiz-24-review-deck-kit/
- 生成器核心：lib/deck-core.js（浏览器与 Node 共用）；页面交互：site.js；生成器：app.js
- 样例：examples/样例-*.pptx（python-pptx 生成，文字可编辑，数据虚构）
- 样例预览图：media/slides/（由 examples 下真实 .pptx 经 LibreOffice 渲染；重新渲染见 render_slides.sh）
- 报告：report.md；迭代记录：iterations/ROUND_LOG.md
- 重建页面与报告：./build.sh（默认只运行 python3 _gen_site.py 和 _gen_report.py）
- 测试：cd trials && npm i && node t1_core.mjs && node t6_redesign_tool.mjs（t5_tool.mjs 是改版前基线）

页面为深色 Keynote 舞台 + bento 画廊，不含 AI 生成插图；所有幻灯片图片来自真实样例 .pptx 渲染。示例数据全部虚构；价格为建议值。代码 MIT；vendor/pptxgen.bundle.js 为 PptxGenJS（MIT，见 vendor/PPTXGENJS-LICENSE）。
