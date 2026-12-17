# -*- coding: utf-8 -*-
# 仓库清单：commit / 许可证 / star 来自本次核验（samples/raw-info.json、samples/raw-info-clone.json）。分数为本方向的主观评分。
# fit 业务适配 40，collab 本地远程协同 30，run 运行追踪恢复 20，maint 维护许可 10
REPOS = [
 ('gitbrent/PptxGenJS','实测通过',(38,28,15,8),'浏览器和 Node 都能生成 .pptx，支持演讲者备注','t2 Node 生成 3 套（10 页 + 1 页检查页），每页有备注；t5 网页导出按钮生成的文件能被 LibreOffice 打开','导出主力'),
 ('marp-team/marp-cli','实测通过',(33,27,16,10),'Markdown → HTML / PDF / PPTX；HTML 注释成为演讲者备注','t4：HTML 备注保留；默认 .pptx 每页是图片，文字 0 字；--pptx-editable 实验模式备注丢失、36 个字变成康熙部首','Markdown 出口对齐 Marp 语法'),
 ('scanny/python-pptx','实测通过',(36,26,15,6),'Python 读写 .pptx，文字框可编辑，可写备注','t3 生成 3 套可编辑源文件，读回 10 页、备注 10/10；LibreOffice 转 PDF 10 页','可编辑源文件'),
 ('singerla/pptx-automizer','源码或文档可见',(32,24,14,9),'在已有 .pptx 模板上替换内容','README 说明可套用现有模板；未实测','企业母版（下一步）'),
 ('jgm/pandoc','源码或文档可见',(30,24,14,8),'Markdown → .pptx，可用 reference-doc 套模板','文档可见 reference-doc 机制；本机未安装，未实测','套模板机制'),
 ('slidevjs/slidev','官方演示可见',(28,24,15,10),'面向开发者的 Markdown 幻灯片，Vue 组件','官网演示可见；需要 Node 开发环境，目标买家门槛高（推断）','演讲者模式参考'),
 ('LibreOffice/core','实测通过',(20,26,18,8),'本机把 .pptx 转 PDF，用来验证文件能打开','t2 / t3 共 6 个文件转 PDF 均 10 页；Marp 可编辑模式也依赖它','打开验证'),
 ('hakimel/reveal.js','官方演示可见',(24,22,14,10),'HTML 演示框架，有演讲者视图','官网演示可见；导出 .pptx 不是它的方向','—'),
 ('marp-team/marp-core','源码或文档可见',(26,22,12,10),'marp-cli 的核心渲染','作为 marp-cli 依赖间接运行','—'),
 ('marp-team/marpit','源码或文档可见',(25,22,12,10),'Marp 的底层框架，指令语法','文档可见','指令语法参考'),
 ('Stuk/jszip','实测通过',(15,25,15,9),'读写 zip；.pptx 本质是 zip','t2 用它读回 slide / notes 数量；PptxGenJS 内置','读回检查'),
 ('presenton/presenton','源码或文档可见',(22,18,14,9),'AI 生成演示文稿，可自托管','README 可见；排除：需要把内容交给模型，和「不上传内部数据」冲突','排除'),
 ('astefanutti/decktape','源码或文档可见',(18,20,15,10),'把 HTML 演示导出成 PDF','README 可见','—'),
 ('FormidableLabs/spectacle','源码或文档可见',(20,20,12,10),'React 写幻灯片','README 可见；排除：买家不写 React','排除'),
 ('microsoft/playwright','实测通过',(8,24,20,10),'浏览器自动化测试','t5 用它点击生成器、拦截下载、统计对外请求','测试'),
 ('dequelabs/axe-core','实测通过',(8,22,18,8),'无障碍检查','t5 axe 检查','测试'),
 ('gnab/remark','源码或文档可见',(18,20,10,5),'Markdown 幻灯片（浏览器）','最新 commit 2023-06；排除：维护慢','排除'),
 ('impress/impress.js','官方演示可见',(14,18,10,8),'3D 缩放式演示','排除：非线性跳转不适合答辩','排除'),
 ('jxnblk/mdx-deck','源码或文档可见',(14,16,8,3),'MDX 幻灯片','最新 commit 2021-08；排除：长期没更新','排除'),
 ('webslides/WebSlides','源码或文档可见',(12,16,8,3),'HTML 幻灯片模板','最新 commit 2020-09；排除：长期没更新','排除'),
]
