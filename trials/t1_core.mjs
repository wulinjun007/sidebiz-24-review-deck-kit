// t1：核心逻辑测试（Node），含负样本
import { createRequire } from 'module'; import fs from 'fs';
const require = createRequire(import.meta.url);
const C = require('../lib/deck-core.js');
const res = []; const ok = (name, cond, detail='') => res.push({ name, pass: !!cond, detail: String(detail) });
for (const k of ['promo','review','kickoff']) {
  const ex = C.EXAMPLES[k]; const d = C.buildDeck(k, ex.inputs, { name: ex.name, minutes: ex.minutes });
  ok(k+' 示例无必须改项', d.stats.errors === 0, JSON.stringify(d.issues.filter(i=>i.level==='error')));
  ok(k+' 页序以封面开头、以结束页结尾', d.pages[0].sec==='cover' && d.pages.at(-1).sec==='end');
  const order = d.pages.map(p=>p.sec).filter(s=>!['cover','end'].includes(s));
  const want = ['open','context','results','attribution','plan','qa'];
  ok(k+' 段落顺序 开场→背景→成果→归因→规划→答问', JSON.stringify([...new Set(order)])===JSON.stringify(want), order.join(','));
  ok(k+' 每页都有讲述提示', d.pages.every(p=>p.notes && p.notes.length>5));
  const md = C.toMarkdown(d);
  ok(k+' Markdown 分页数 = 页数', (md.match(/^---$/gm).length - 2) === d.pages.length - 1 + (d.issues.length?1:0), d.pages.length);
  ok(k+' Markdown 含 marp 头', md.startsWith('---\nmarp: true'));
  res.push({ name: k+' 统计', pass: true, detail: JSON.stringify(d.stats) + ' warns=' + d.issues.filter(i=>i.level==='warn').map(i=>i.msg).join(' / ') });
}
// 负样本
const neg = [
  ['行业第一', { open:'我们做到了行业第一', results:'改版 | 从 10 到 5 | 看板', attribution:'团队配合', plan:'Q1 做完', qa:'a\nb\nc' }, i=>i.some(x=>x.word==='行业第一')],
  ['100%', { open:'x', results:'问题解决率 100% | 看板', attribution:'团队', plan:'Q1', qa:'a\nb\nc' }, i=>i.some(x=>x.word==='100%')],
  ['显著无数字', { open:'体验显著提升', results:'a | 从 1 到 2 | 看板', attribution:'团队', plan:'Q1', qa:'a\nb\nc' }, i=>i.some(x=>x.word==='显著')],
  ['显著有数字不报', { open:'完成时长显著下降 30%', results:'a | 从 1 到 2 | 看板', attribution:'团队', plan:'Q1', qa:'a\nb\nc' }, i=>!i.some(x=>x.word==='显著')],
  ['成果无数字', { open:'x', results:'做了很好的设计 | | 看板', attribution:'团队', plan:'Q1', qa:'a\nb\nc' }, i=>i.some(x=>x.level==='error' && /没有数字/.test(x.msg))],
  ['成果无来源', { open:'x', results:'任务时长 | 从 90 到 60 秒', attribution:'团队', plan:'Q1', qa:'a\nb\nc' }, i=>i.some(x=>/证据来源/.test(x.msg))],
  ['成果无基线', { open:'x', results:'上线 3 个功能 | 3 个 | 看板', attribution:'团队', plan:'Q1', qa:'a\nb\nc' }, i=>i.some(x=>/对比基线/.test(x.msg))],
  ['独立完成', { open:'我独立完成了整个改版', results:'a | 从 1 到 2 | 看板', attribution:'团队', plan:'Q1', qa:'a\nb\nc' }, i=>i.some(x=>x.word==='独立完成')],
  ['归因只有自己', { open:'x', results:'a | 从 1 到 2 | 看板', attribution:'我做了方案\n我做了原型', plan:'Q1', qa:'a\nb\nc' }, i=>i.some(x=>/只有自己/.test(x.msg))],
  ['规划无时间', { open:'x', results:'a | 从 1 到 2 | 看板', attribution:'团队', plan:'继续优化体验', qa:'a\nb\nc' }, i=>i.some(x=>/没有时间点/.test(x.msg))],
  ['答问不足 3', { open:'x', results:'a | 从 1 到 2 | 看板', attribution:'团队', plan:'Q1', qa:'a' }, i=>i.some(x=>/少于 3/.test(x.msg))],
  ['保证', { open:'x', results:'a | 从 1 到 2 | 看板', attribution:'团队', plan:'Q1 保证上线', qa:'a\nb\nc' }, i=>i.some(x=>x.word==='保证')],
  ['实际 100% 仍报', { open:'x', results:'覆盖率 | 实际做到 100% | 看板', attribution:'团队', plan:'Q1', qa:'a\nb\nc' }, i=>i.some(x=>x.word==='100%')],
  ['目标 100% 不报', { open:'x', results:'覆盖率 | 目标 100% → 实际 92% | 记录表', attribution:'团队', plan:'Q1', qa:'a\nb\nc' }, i=>!i.some(x=>x.word==='100%')],
  ['「下季度起」算时间', { open:'x', results:'a | 从 1 到 2 | 看板', attribution:'团队', plan:'下季度起：每周抽查', qa:'a\nb\nc' }, i=>!i.some(x=>/没有时间点/.test(x.msg))],
  ['全空', {}, i=>i.filter(x=>x.level==='error').length>=4],
];
for (const [name, inp, f] of neg) { const d = C.buildDeck('promo', inp, {}); ok('负样本：'+name, f(d.issues), d.issues.map(x=>x.msg).join(' / ')); }
// 正样本不误报
const clean = C.buildDeck('review', { open:'完成 3/4 个目标', context:'目标 60%', results:'完成率 | 从 48% 到 55% | 埋点看板', attribution:'团队协作；渠道变化不可控', plan:'Q2 第 2 周 A/B', qa:'口径？\n影响？\n支持？' }, {});
ok('正样本无说过头误报', !clean.issues.some(x=>x.type==='说过头'), clean.issues.map(x=>x.msg).join('/'));
let threw=false; try { C.buildDeck('nope', {}, {}); } catch(e) { threw=true; } ok('未知场景报错', threw);
const summary = { total: res.length, pass: res.filter(r=>r.pass).length, negatives: neg.length };
fs.writeFileSync(new URL('./t1_out.json', import.meta.url), JSON.stringify({ summary, res }, null, 1));
console.log(JSON.stringify(summary)); res.filter(r=>!r.pass).forEach(r=>console.log('FAIL', r.name, r.detail));
