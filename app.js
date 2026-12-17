/* 方向 24 结构生成器：只在本机浏览器运行，填的内容不上传 */
(function () {
  'use strict';
  var C = window.DeckCore, KEY = 'd24-deck-v1';
  var $ = function (s) { return document.querySelector(s); };
  var state = { scene: 'promo', name: '', minutes: '', inputs: {} };
  try { var saved = JSON.parse(localStorage.getItem(KEY) || 'null'); if (saved && C.SCENES[saved.scene]) state = saved; } catch (e) {}
  var fields = $('#g-fields'), pagesEl = $('#g-pages'), issuesEl = $('#g-issues'), statusEl = $('#g-status');

  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function pad(n) { return (n < 10 ? '0' : '') + n; }

  function renderFields() {
    var sc = C.SCENES[state.scene];
    fields.innerHTML = C.SEC_ORDER.map(function (k, i) {
      return '<div class="g-field sec-' + k + '"><label for="g-' + k + '"><b>' + pad(i + 1) + '</b>' + esc(sc.sec[k].title) + '</label>' +
        '<p class="g-hint" id="g-' + k + '-hint">' + esc(sc.sec[k].hint) + '</p>' +
        '<textarea id="g-' + k + '" data-sec="' + k + '" rows="' + (k === 'results' || k === 'qa' ? 4 : 3) + '" aria-describedby="g-' + k + '-hint">' + esc(state.inputs[k] || '') + '</textarea></div>';
    }).join('');
    $('#g-audience').textContent = '听众：' + sc.audience + '。评委关注：' + sc.focus + '。';
    $('#g-minutes').placeholder = String(sc.minutes);
    document.querySelectorAll('input[name=g-scene]').forEach(function (r) { r.checked = r.value === state.scene; });
    $('#g-name').value = state.name || ''; $('#g-minutes').value = state.minutes || '';
  }

  var deck = null;
  function setStat(id, box, n, active) {
    var el = $(id); if (el) el.textContent = String(n);
    if (box) box.classList.toggle('has', active && n > 0);
  }

  function update() {
    deck = C.buildDeck(state.scene, state.inputs, { name: state.name, minutes: state.minutes });
    pagesEl.innerHTML = deck.pages.map(function (p) {
      return '<li class="pg sec-' + p.sec + '"><span class="pg-no">' + pad(p.no) + '</span><div class="pg-main"><b>' + esc(p.title) + '</b>' +
        (p.bullets.length ? '<span class="pg-b">' + esc(p.bullets.filter(Boolean).slice(0, 2).join(' ／ ')) + '</span>' : '') +
        '<span class="pg-n">讲述提示：' + esc(p.notes) + '</span></div></li>';
    }).join('');
    var e = deck.stats.errors, w = deck.stats.warns;
    $('#g-count').textContent = deck.pages.length + ' 页 · 必须改 ' + e + ' · 建议改 ' + w;
    setStat('#gs-pages', null, deck.pages.length, false);
    setStat('#gs-errors', document.querySelector('.gstat-err'), e, true);
    setStat('#gs-warns', document.querySelector('.gstat-warn'), w, true);
    issuesEl.innerHTML = deck.issues.length ? deck.issues.map(function (x) {
      return '<li class="iss ' + x.level + '"><button type="button" data-sec="' + x.sec + '">' + (x.level === 'error' ? '必须改' : '建议改') + '</button><span>' + esc(x.msg) + '</span></li>';
    }).join('') : '<li class="iss ok">没有发现问题。检查只覆盖词表和证据规则，仍需你自己读一遍。</li>';
    try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (err) {}
  }

  var t = 0;
  fields.addEventListener('input', function (ev) { var s = ev.target.dataset.sec; if (!s) return; state.inputs[s] = ev.target.value; clearTimeout(t); t = setTimeout(update, 150); });
  $('#g-name').addEventListener('input', function (ev) { state.name = ev.target.value; update(); });
  $('#g-minutes').addEventListener('input', function (ev) { state.minutes = ev.target.value; update(); });
  document.querySelectorAll('input[name=g-scene]').forEach(function (r) { r.addEventListener('change', function () { state.scene = r.value; renderFields(); update(); }); });
  issuesEl.addEventListener('click', function (ev) {
    var btn = ev.target.closest ? ev.target.closest('button[data-sec]') : null;
    var s = btn && btn.dataset.sec; var el = s && document.getElementById('g-' + s);
    if (el && el.focus) { el.focus(); el.scrollIntoView({ block: 'center', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }); }
  });
  $('#g-example').addEventListener('click', function () { var ex = C.EXAMPLES[state.scene]; state.inputs = Object.assign({}, ex.inputs); state.name = ex.name; state.minutes = String(ex.minutes); renderFields(); update(); say('已载入示例（数据虚构）。'); });
  $('#g-clear').addEventListener('click', function () { state.inputs = {}; state.name = ''; state.minutes = ''; renderFields(); update(); say('已清空。'); });
  function say(s) { statusEl.textContent = s; }
  function fileBase() { return (deck.sceneName + '-' + (state.name || '草稿')).replace(/[\\/:*?"<>|\s]+/g, '_'); }
  function download(blob, name) { var a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = name; document.body.appendChild(a); a.click(); setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 1000); }
  $('#g-pptx').addEventListener('click', function () {
    if (typeof window.PptxGenJS === 'undefined') { say('导出库没加载成功：请改用「导出 Markdown」，或刷新再试。'); return; }
    say('正在生成 .pptx…');
    var job = C.toPptx(deck, window.PptxGenJS).write({ outputType: 'blob' });
    var timer = new Promise(function (_, rej) { setTimeout(function () { rej(new Error('timeout')); }, 8000); });
    Promise.race([job, timer]).then(function (blob) { download(blob, fileBase() + '.pptx'); say('已导出 ' + fileBase() + '.pptx（' + deck.pages.length + ' 页' + (deck.issues.length ? '，末尾附检查页，放映前删掉' : '') + '）。'); })
      .catch(function (err) { say(err.message === 'timeout' ? '超过 8 秒还没生成完：先用「导出 Markdown」，内容已自动保存在本机。' : '生成失败：' + err.message + '。可改用 Markdown。'); });
  });
  $('#g-md').addEventListener('click', function () { download(new Blob([C.toMarkdown(deck)], { type: 'text/markdown;charset=utf-8' }), fileBase() + '.md'); say('已导出 Markdown（Marp 语法，讲述提示在注释里）。'); });
  $('#g-copy').addEventListener('click', function () {
    var md = C.toMarkdown(deck);
    (navigator.clipboard ? navigator.clipboard.writeText(md) : Promise.reject()).then(function () { say('Markdown 已复制。'); }, function () { var ta = $('#g-mdbox'); ta.hidden = false; ta.value = md; ta.select(); say('浏览器不让写剪贴板：已在下方文本框选中，按 Ctrl+C。'); });
  });

  renderFields(); update();
  window.__d24 = { get deck() { return deck; } };
})();
