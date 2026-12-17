// t2：PptxGenJS（Node）用同一份 deck-core 生成 3 套 .pptx，再用 JSZip 读回检查
import { createRequire } from 'module'; import fs from 'fs';
const require = createRequire(import.meta.url);
const C = require('../lib/deck-core.js'); const PptxGenJS = require('pptxgenjs'); const JSZip = require('jszip');
fs.mkdirSync(new URL('./out/', import.meta.url), { recursive: true });
const rows = [];
for (const k of ['promo','review','kickoff']) {
  const ex = C.EXAMPLES[k]; const d = C.buildDeck(k, ex.inputs, { name: ex.name, minutes: ex.minutes });
  const p = C.toPptx(d, PptxGenJS);
  const buf = await p.write({ outputType: 'nodebuffer' });
  const f = new URL('./out/pgjs-'+k+'.pptx', import.meta.url); fs.writeFileSync(f, buf);
  const z = await JSZip.loadAsync(buf);
  const slides = Object.keys(z.files).filter(n=>/^ppt\/slides\/slide\d+\.xml$/.test(n));
  const notes = Object.keys(z.files).filter(n=>/^ppt\/notesSlides\/notesSlide\d+\.xml$/.test(n));
  const s3 = await z.file('ppt/slides/slide4.xml').async('string');
  fs.writeFileSync(new URL('./out/pgjs-'+k+'.md', import.meta.url), C.toMarkdown(d));
  rows.push({ scene:k, bytes: buf.length, slides: slides.length, notes: notes.length, expectSlides: d.pages.length + (d.issues.length?1:0), pass: slides.length === d.pages.length + (d.issues.length?1:0) && notes.length === slides.length, slide4HasRed: s3.includes('D7261E'), slide4HasText: s3.includes(d.pages[3].metric?.num?.slice(0,4) || '##') });
}
fs.writeFileSync(new URL('./t2_out.json', import.meta.url), JSON.stringify(rows, null, 1)); console.log(JSON.stringify(rows));
