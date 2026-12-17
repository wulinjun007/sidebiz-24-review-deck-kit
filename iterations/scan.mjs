// 去 AI 味扫描：页面正文的套话词 + 用本方向自己的说过头规则检查页面
import fs from 'fs'; import { createRequire } from 'module';
const require = createRequire(import.meta.url); const C = require('../lib/deck-core.js');
const html = fs.readFileSync(new URL('../index.html', import.meta.url), 'utf8');
const text = html.replace(/<script[\s\S]*?<\/script>/g,'').replace(/<style[\s\S]*?<\/style>/g,'').replace(/<[^>]+>/g,'\n').replace(/&[a-z]+;/g,' ');
const CLICHE = ['赋能','闭环','抓手','打通','助力','全方位','一站式','无缝','深度','极致','而不是','不仅','更是','值得一提','综上','总而言之','真正','核心','直接','关键','底层逻辑','颗粒度','痛点'];
const hits = {}; for (const w of CLICHE) { const n = text.split(w).length - 1; if (n) hits[w] = n; }
const over = []; text.split('\n').map(s=>s.trim()).filter(Boolean).forEach(line => { C.OVERCLAIM.forEach(r => { const m = line.match(r[0]); if (m) over.push(m[0] + ' ← ' + line.slice(0, 70)); }); });
const ctx = w => text.split('\n').filter(l => l.includes(w)).map(l => l.trim().slice(0, 90));
const out = { cliches: hits, overclaim: over, ctx: Object.fromEntries(Object.keys(hits).map(w => [w, ctx(w)])) };
fs.writeFileSync(new URL('./scan_out.json', import.meta.url), JSON.stringify(out, null, 1));
console.log(JSON.stringify(out, null, 1));