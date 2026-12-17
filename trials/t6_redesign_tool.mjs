// t6：改版后网页端到端（Playwright Chromium + axe）——样例画廊 / 灯箱 / 标签页 / 仓库筛选 / 生成器 / 响应式
import { chromium } from 'playwright';
import AxeBuilder from '@axe-core/playwright';
import JSZip from 'jszip';
import fs from 'fs';
import path from 'path';
import { spawn, spawnSync } from 'child_process';
import { fileURLToPath } from 'url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const PORT = Number(process.env.PORT || 8725);
const BASE = process.env.BASE || ('http://127.0.0.1:' + PORT + '/');
const LOCAL = !process.env.BASE;
const OUT_JSON = process.env.BASE ? path.join(ROOT, 'trials/t6_live_out.json') : path.join(ROOT, 'trials/t6_redesign_out.json');
let srv = null;
if (LOCAL) {
  srv = spawn('python3', ['-m', 'http.server', String(PORT), '--bind', '127.0.0.1'], { cwd: ROOT, stdio: 'ignore' });
  await new Promise(r => setTimeout(r, 800));
}
const res = [];
const ok = (name, cond, detail = '') => res.push({ name, pass: !!cond, detail: String(detail).slice(0, 400) });
const out = { base: BASE, checked_at: new Date().toISOString() };
const OUT = path.join(ROOT, 'trials/out');
fs.mkdirSync(OUT, { recursive: true });
fs.mkdirSync(path.join(ROOT, 'screenshots'), { recursive: true });

const b = await chromium.launch();
const ctx = await b.newContext({ acceptDownloads: true, viewport: { width: 1440, height: 950 }, reducedMotion: 'reduce' });
const p = await ctx.newPage();
const errors = [];
const ext = [];
const badResponses = [];
p.on('pageerror', e => errors.push(String(e)));
p.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
p.on('request', q => {
  const u = new URL(q.url());
  if (!['127.0.0.1', 'localhost', 'wulinjun007.github.io'].includes(u.hostname) && !u.protocol.startsWith('data') && !u.protocol.startsWith('blob')) ext.push(q.url());
});
p.on('response', r => { if (r.status() >= 400 && r.url().startsWith(BASE)) badResponses.push(r.status() + ' ' + r.url()); });

await p.goto(BASE, { waitUntil: 'load' });
await p.waitForTimeout(500);
ok('页面加载无脚本错误', errors.length === 0, errors.join(' | '));
ok('页面标题包含方向 24', (await p.title()).includes('方向 24'), await p.title());
ok('主导航 6 个入口 + GitHub', (await p.$$('.nav-links a')).length === 6 && !!(await p.$('.nav-gh')));
ok('首屏标题与 3 个场景标签', (await p.textContent('h1')).replace(/\s+/g, '').includes('只讲一件事') && (await p.$$('.hero-scenes .pill')).length === 3);

// 滚动整页触发懒加载与入场
const pageH = await p.evaluate(() => document.documentElement.scrollHeight);
for (let y = 0; y < pageH; y += 700) { await p.evaluate(yy => window.scrollTo(0, yy), y); await p.waitForTimeout(45); }
await p.waitForTimeout(500);
await p.waitForFunction(() => [...document.querySelectorAll('.hero-bento img')].every(i => i.complete && i.naturalWidth > 200), null, { timeout: 20000 }).catch(() => {});
ok('首屏 bento 6 张样例图已加载', await p.$$eval('.hero-bento img', a => a.length === 6 && a.every(i => i.complete && i.naturalWidth > 200)));

// 画廊：3 个场景各 10 页，30 张图全部可加载
await p.locator('.gallery-block').scrollIntoViewIfNeeded();
await p.waitForTimeout(400);
const galCounts = {};
for (const k of ['promo', 'review', 'kickoff']) {
  await p.locator('.gallery-block').scrollIntoViewIfNeeded();
  await p.click(`[data-gal-tab="${k}"]`);
  await p.waitForFunction(kk => {
    const panel = document.getElementById('gal-' + kk);
    return [...panel.querySelectorAll('img')].every(i => i.complete && i.naturalWidth > 200);
  }, k, { timeout: 20000 }).catch(() => {});
  await p.waitForTimeout(200);
  const visible = await p.evaluate(kk => {
    const panel = document.getElementById('gal-' + kk);
    return { hidden: panel.hidden, n: panel.querySelectorAll('.gal-tile').length };
  }, k);
  galCounts[k] = visible;
  await p.waitForTimeout(400);
}
ok('画廊 3 个场景各 10 页', galCounts.promo.n === 10 && galCounts.review.n === 10 && galCounts.kickoff.n === 10, JSON.stringify(galCounts));
ok('切换画廊标签会显示对应面板', galCounts.kickoff.hidden === false);
const imgsLoaded = await p.$$eval('.gallery img', a => ({ total: a.length, loaded: a.filter(i => i.complete && i.naturalWidth > 200).length }));
ok('30 张样例预览图全部加载', imgsLoaded.total === 30 && imgsLoaded.loaded === 30, JSON.stringify(imgsLoaded));
const imgUrls = await p.$$eval('.gallery img', a => [...new Set(a.map(i => i.getAttribute('src')))]);
const imgStatus = await p.evaluate(async urls => {
  const r = await Promise.all(urls.map(u => fetch(u, { method: 'HEAD' }).then(x => x.ok).catch(() => false)));
  return r.filter(Boolean).length;
}, imgUrls);
ok('30 个预览图 URL 返回 200', imgStatus === 30, imgStatus);

// 故事线标签页（点击 + 键盘）
await p.locator('.story-block').scrollIntoViewIfNeeded();
await p.click('[data-story-tab="2"]');
ok('故事线切到「成果」面板', (await p.getAttribute('#st-tab-2', 'aria-selected')) === 'true' && (await p.textContent('#st-panel-2')).includes('成果 | 数字'));
await p.keyboard.press('ArrowRight');
ok('故事线方向键切到「归因」', (await p.getAttribute('#st-tab-3', 'aria-selected')) === 'true' && !(await p.isHidden('#st-panel-3')));

// 灯箱：打开、切换、关闭、焦点归还
await p.evaluate(() => window.scrollTo(0, 0));
await p.click('.hero-bento .tile-anchor');
await p.waitForTimeout(200);
ok('点击样例打开灯箱', await p.evaluate(() => document.querySelector('#lightbox').open));
ok('灯箱显示第 4 页与讲述提示', (await p.textContent('#lb-count')).includes('4 / 10') && (await p.textContent('#lb-note')).includes('先说数字'));
const lbSrc1 = await p.getAttribute('#lb-img', 'src');
await p.keyboard.press('ArrowRight');
const lbSrc2 = await p.getAttribute('#lb-img', 'src');
ok('灯箱方向键切页', lbSrc1 !== lbSrc2 && (await p.textContent('#lb-count')).includes('5 / 10'), lbSrc1 + ' -> ' + lbSrc2);
await p.click('#lb-dots .lb-dot[data-i="9"]');
ok('灯箱圆点跳到第 10 页', (await p.textContent('#lb-count')).includes('10 / 10'));
const dlHref = await p.getAttribute('#lb-dl', 'href');
ok('灯箱下载链接指向对应样例', dlHref.includes('examples/') && dlHref.includes('promo.pptx'), dlHref);
await p.keyboard.press('Escape');
await p.waitForTimeout(150);
ok('Esc 关闭灯箱并归还焦点', await p.evaluate(() => !document.querySelector('#lightbox').open && document.activeElement.classList.contains('tile-anchor')));

// 仓库筛选 + 展开
await p.locator('#repos').scrollIntoViewIfNeeded();
await p.click('[data-rfilter="tested"]');
ok('筛选「实测通过」显示 7 个', await p.$$eval('.leaderboard .repo', a => a.filter(r => !r.hidden).length === 7));
await p.click('[data-rfilter="excluded"]');
ok('筛选「已排除」显示 6 个', await p.$$eval('.leaderboard .repo', a => a.filter(r => !r.hidden).length === 6));
await p.click('[data-rfilter="all"]');
ok('筛选「全部」显示 20 个', await p.$$eval('.leaderboard .repo', a => a.filter(r => !r.hidden).length === 20));
await p.click('.leaderboard .repo summary');
ok('仓库行可展开实测记录', await p.$eval('.leaderboard .repo', d => d.open && d.querySelector('.r-body').offsetHeight > 20));

// 生成器
await p.locator('#generator').scrollIntoViewIfNeeded();
await p.click('#g-clear');
ok('空输入：必须改 ≥ 4', await p.evaluate(() => window.__d24.deck.stats.errors >= 4));
await p.check('input[value=review]');
ok('切换到复盘：第 1 个输入框标签变化', (await p.textContent('label[for=g-open]')).includes('本季结论'));
await p.check('input[value=promo]');
await p.click('#g-example');
await p.waitForTimeout(120);
const st = await p.evaluate(() => window.__d24.deck.stats);
ok('载入晋升示例：10 页、必须改 0、建议改 0', st.pages === 10 && st.errors === 0 && st.warns === 0, JSON.stringify(st));
ok('页序列表 10 项', (await p.$$('#g-pages li')).length === 10);
ok('统计区与页序联动', (await p.textContent('#gs-pages')) === '10' && (await p.textContent('#g-count')).includes('10 页'));
await p.fill('#g-open', '我们做到了行业第一，体验显著提升');
await p.waitForTimeout(300);
const iss = await p.textContent('#g-issues');
ok('输入「行业第一」被标出', iss.includes('行业第一'));
ok('「显著」无数字被标出', iss.includes('显著'));
ok('计数随输入更新', (await p.textContent('#gs-warns')) === '2' && (await p.textContent('#gs-errors')) === '0', await p.textContent('#gs-errors') + '/' + await p.textContent('#gs-warns'));
await p.click('#g-issues li.warn button[data-sec=open]');
ok('点问题跳回对应输入框', await p.evaluate(() => document.activeElement.id === 'g-open'));

const [dl] = await Promise.all([p.waitForEvent('download'), p.click('#g-pptx')]);
const fp = path.join(OUT, 't6-export.pptx');
await dl.saveAs(fp);
const z = await JSZip.loadAsync(fs.readFileSync(fp));
const slides = Object.keys(z.files).filter(n => /^ppt\/slides\/slide\d+\.xml$/.test(n)).length;
const notes = Object.keys(z.files).filter(n => /^ppt\/notesSlides\/notesSlide\d+\.xml$/.test(n)).length;
ok('导出 .pptx：页数 = 10 + 检查页', slides === 11, slides);
ok('导出 .pptx：每页有备注', notes === slides, notes);
ok('导出文件名含场景', dl.suggestedFilename().startsWith('晋升答辩'), dl.suggestedFilename());
const pdfDir = path.join(OUT, 't6pdf');
fs.rmSync(pdfDir, { recursive: true, force: true });
fs.mkdirSync(pdfDir, { recursive: true });
const lo = spawnSync('soffice', ['-env:UserInstallation=file:///tmp/d24lo6', '--headless', '--convert-to', 'pdf', '--outdir', pdfDir, fp], { timeout: 120000 });
const pdfFile = path.join(pdfDir, 't6-export.pdf');
let pdfPages = 0;
if (fs.existsSync(pdfFile)) {
  const pi = spawnSync('pdfinfo', [pdfFile], { timeout: 30000 });
  const m = String(pi.stdout || '').match(/Pages:\s+(\d+)/);
  pdfPages = m ? Number(m[1]) : 0;
}
out.exportPdfPages = pdfPages;
ok('导出的 .pptx 能被 LibreOffice 打开', pdfPages === 11, pdfPages || String(lo.stderr || '').slice(0, 120));

const [dl2] = await Promise.all([p.waitForEvent('download'), p.click('#g-md')]);
const md = fs.readFileSync(await dl2.path(), 'utf8');
ok('导出 Markdown：Marp 头 + 讲述提示注释', md.startsWith('---\nmarp: true') && md.includes('<!-- 讲述提示'));

for (const k of ['promo', 'review', 'kickoff']) {
  const [dls] = await Promise.all([p.waitForEvent('download'), p.click(`[data-sample="${k}"]`)]);
  const zz = await JSZip.loadAsync(fs.readFileSync(await dls.path()));
  const n = Object.keys(zz.files).filter(x => /^ppt\/slides\/slide\d+\.xml$/.test(x)).length;
  ok(`样例下载 ${k} 是有效 .pptx（10 页）`, n === 10, n);
}

await p.reload({ waitUntil: 'load' });
await p.waitForTimeout(300);
ok('刷新后输入还在（本机保存）', (await p.inputValue('#g-open')).includes('行业第一'));
await p.evaluate(() => { window.PptxGenJS = undefined; });
await p.click('#g-pptx');
ok('导出库缺失时提示改用 Markdown', (await p.textContent('#g-status')).includes('Markdown'));
ok('对外请求为 0', ext.length === 0, ext.join(' '));
out.externalRequests = ext.length;
ok('页面资源无 4xx/5xx', badResponses.length === 0, badResponses.join(' | '));

// 无障碍：整页（先载入示例，关闭弹窗）
await p.reload({ waitUntil: 'load' });
await p.click('#g-example');
await p.waitForTimeout(300);
const axe = await new AxeBuilder({ page: p }).analyze();
out.axe = {
  critical: axe.violations.filter(v => v.impact === 'critical').length,
  serious: axe.violations.filter(v => v.impact === 'serious').length,
  moderate: axe.violations.filter(v => v.impact === 'moderate').length,
  ids: axe.violations.map(v => v.id + ':' + v.impact + ':' + v.nodes.length)
};
ok('axe critical / serious 为 0', out.axe.critical + out.axe.serious === 0, out.axe.ids.join(','));

// 截图
await p.evaluate(() => window.scrollTo(0, 0));
await p.waitForTimeout(250);
await p.screenshot({ path: path.join(ROOT, 'screenshots/01-hero.png') });
await p.locator('#generator').screenshot({ path: path.join(ROOT, 'screenshots/02-generator.png') });
await p.locator('#repos .top-grid').screenshot({ path: path.join(ROOT, 'screenshots/03-repos.png') });
await p.click('.hero-bento .tile-anchor');
await p.waitForTimeout(250);
await p.screenshot({ path: path.join(ROOT, 'screenshots/05-lightbox.png') });
await p.keyboard.press('Escape');

// 正常动效模式下加载无错误（单独 context）
const ctx2 = await b.newContext({ viewport: { width: 1280, height: 900 } });
const p2 = await ctx2.newPage();
const errs2 = [];
p2.on('pageerror', e => errs2.push(String(e)));
await p2.goto(BASE, { waitUntil: 'load' });
await p2.waitForTimeout(900);
ok('默认真实动效模式无脚本错误', errs2.length === 0, errs2.join(' | '));
ok('入场动效会落到可见状态', await p2.$eval('.hero-bento', el => el.classList.contains('in') && getComputedStyle(el).opacity === '1'));
await ctx2.close();

// 手机 375px
const mctx = await b.newContext({ viewport: { width: 375, height: 812 }, reducedMotion: 'reduce', isMobile: true, hasTouch: true });
const m = await mctx.newPage();
const mErrs = [];
m.on('pageerror', e => mErrs.push(String(e)));
await m.goto(BASE, { waitUntil: 'load' });
await m.waitForTimeout(300);
const mh = await m.evaluate(() => document.documentElement.scrollHeight);
for (let y = 0; y < mh; y += 600) { await m.evaluate(yy => window.scrollTo(0, yy), y); await m.waitForTimeout(35); }
await m.evaluate(() => { document.querySelectorAll('.reveal').forEach(e => e.classList.add('in')); window.scrollTo(0, 0); });
await m.waitForTimeout(300);
out.mobileOverflow = await m.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
ok('375px 宽无横向溢出', out.mobileOverflow <= 0, out.mobileOverflow);
ok('手机端导航单行且 6 个入口完整', await m.evaluate(() => {
  const nav = document.querySelector('.nav').getBoundingClientRect();
  const links = [...document.querySelectorAll('.nav-links a')];
  const box = document.querySelector('.nav-links');
  return nav.height <= 60 && links.length === 6 && links.every(a => a.getBoundingClientRect().right <= window.innerWidth + 0.5) && box.scrollWidth <= box.clientWidth + 1;
}));
await m.click('#g-example');
await m.waitForTimeout(150);
out.mobileGeneratorOverflow = await m.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
ok('手机端生成器载入示例后无横向溢出', out.mobileGeneratorOverflow <= 0 && (await m.textContent('#gs-pages')) === '10', out.mobileGeneratorOverflow);
await m.evaluate(() => window.scrollTo(0, 0));
await m.click('.hero-bento .tile-anchor');
await m.waitForTimeout(200);
ok('手机端灯箱可打开', await m.evaluate(() => document.querySelector('#lightbox').open));
await m.screenshot({ path: path.join(ROOT, 'screenshots/04-mobile-lightbox.png') });
await m.click('#lb-close');
await m.screenshot({ path: path.join(ROOT, 'screenshots/04-mobile.png') });
const mAx = await new AxeBuilder({ page: m }).analyze();
out.mobileAxe = { critical: mAx.violations.filter(v => v.impact === 'critical').length, serious: mAx.violations.filter(v => v.impact === 'serious').length };
ok('手机端 axe critical / serious 为 0', out.mobileAxe.critical + out.mobileAxe.serious === 0, JSON.stringify(out.mobileAxe));
ok('手机端无脚本错误', mErrs.length === 0, mErrs.join(' | '));

await b.close();
if (srv) srv.kill();

const passed = res.filter(r => r.pass).length;
out.summary = { total: res.length, pass: passed };
out.ok = passed === res.length;
out.summary_text = `${passed}/${res.length} 通过；30 张样例图加载；导出 .pptx 被 LibreOffice 打开 ${pdfPages} 页；对外请求 ${out.externalRequests} 个；axe critical ${out.axe.critical} / serious ${out.axe.serious}；375px 溢出 ${out.mobileOverflow} px`;
out.res = res;
fs.writeFileSync(OUT_JSON, JSON.stringify(out, null, 1));
console.log(JSON.stringify(out.summary), 'axe', JSON.stringify(out.axe), 'mobileAxe', JSON.stringify(out.mobileAxe), 'overflow', out.mobileOverflow, 'ext', out.externalRequests);
res.filter(r => !r.pass).forEach(r => console.log('FAIL', r.name, r.detail));
process.exit(out.ok ? 0 : 1);
