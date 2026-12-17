import { chromium } from 'playwright'; import { spawn } from 'child_process';
const srv = spawn('python3', ['-m','http.server','8727','--bind','127.0.0.1'], { cwd: new URL('..', import.meta.url).pathname, stdio:'ignore' });
await new Promise(r=>setTimeout(r,800));
const b = await chromium.launch(); const p = await b.newPage({viewport:{width:375,height:800}});
await p.goto('http://127.0.0.1:8727/#risks', {waitUntil:'load'}); await p.waitForTimeout(400);
const o = await p.evaluate(()=>{const n=document.querySelector('.nav').getBoundingClientRect(); const h=document.querySelector('#risks h2').getBoundingClientRect(); return {navH:Math.round(n.height), headingHidden: h.top < n.bottom}});
console.log(JSON.stringify(o)); await b.close(); srv.kill();