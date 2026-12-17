/* 方向 24 站点交互：标签页、灯箱、筛选、导航高亮、滚动入场；无外部请求 */
(function () {
  'use strict';
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- 滚动入场（只动 transform / opacity，500ms ease-out） ---------- */
  var reveals = $$('.reveal');
  if (reduce || !('IntersectionObserver' in window)) {
    reveals.forEach(function (el) { el.classList.add('in'); });
  } else {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); }
      });
    }, { rootMargin: '0px 0px -6% 0px', threshold: 0.04 });
    reveals.forEach(function (el) { io.observe(el); });
    requestAnimationFrame(function () {
      reveals.forEach(function (el) {
        var r = el.getBoundingClientRect();
        if (r.top < window.innerHeight && r.bottom > 0) el.classList.add('in');
      });
    });
  }

  /* ---------- 标签页（故事线 / 样例画廊），支持方向键 ---------- */
  function initTabs(tablist) {
    var tabs = $$('[role="tab"]', tablist);
    if (!tabs.length) return;
    function activate(tab, focus) {
      tabs.forEach(function (t) {
        var on = t === tab;
        t.setAttribute('aria-selected', on ? 'true' : 'false');
        t.tabIndex = on ? 0 : -1;
        var panel = document.getElementById(t.getAttribute('aria-controls'));
        if (panel) panel.hidden = !on;
      });
      if (focus) tab.focus();
    }
    tabs.forEach(function (tab, i) {
      tab.addEventListener('click', function () { activate(tab, false); });
      tab.addEventListener('keydown', function (ev) {
        var next = null;
        if (ev.key === 'ArrowRight' || ev.key === 'ArrowDown') next = tabs[(i + 1) % tabs.length];
        else if (ev.key === 'ArrowLeft' || ev.key === 'ArrowUp') next = tabs[(i - 1 + tabs.length) % tabs.length];
        else if (ev.key === 'Home') next = tabs[0];
        else if (ev.key === 'End') next = tabs[tabs.length - 1];
        if (next) { ev.preventDefault(); activate(next, true); }
      });
    });
  }
  $$('.story-tabs, .gallery .seg-tabs').forEach(initTabs);

  /* ---------- 仓库筛选 ---------- */
  var filterBtns = $$('.filter');
  var repoEls = $$('.leaderboard .repo');
  var repoEmpty = $('#repo-empty');
  filterBtns.forEach(function (btn) {
    btn.addEventListener('click', function () {
      var f = btn.dataset.rfilter;
      filterBtns.forEach(function (b) { b.classList.toggle('is-active', b === btn); });
      var n = 0;
      repoEls.forEach(function (r) {
        var show = f === 'all' || r.dataset.cat === f;
        r.hidden = !show;
        if (show) n++;
      });
      if (repoEmpty) repoEmpty.hidden = n > 0;
    });
  });

  /* ---------- 样例灯箱（原生 dialog：焦点陷阱、Esc 关闭） ---------- */
  var dlg = $('#lightbox');
  var data = window.DECK_SLIDES || {};
  var lb = { scene: 'promo', i: 0, trigger: null };
  var dotsEl = $('#lb-dots');
  function cur() { var d = data[lb.scene]; return d && d.slides[lb.i]; }
  function renderLb() {
    var d = data[lb.scene], s = cur();
    if (!d || !s) return;
    $('#lb-img').src = s.img;
    $('#lb-img').alt = s.alt;
    $('#lb-count').textContent = (lb.i + 1) + ' / ' + d.slides.length + ' · ' + d.name;
    $('#lb-title').textContent = '第 ' + s.no + ' 页 · ' + s.title;
    $('#lb-note').textContent = s.note || '这一页没有备注。';
    var dl = $('#lb-dl');
    dl.href = 'examples/%E6%A0%B7%E4%BE%8B-' + lb.scene + '.pptx';
    dl.setAttribute('download', '样例-' + lb.scene + '.pptx');
    dotsEl.innerHTML = d.slides.map(function (x, i) {
      return '<button type="button" class="lb-dot"' + (i === lb.i ? ' aria-current="true"' : '') + ' data-i="' + i + '" aria-label="第 ' + x.no + ' 页：' + x.title.replace(/"/g, '&quot;') + '">' + (x.no < 10 ? '0' : '') + x.no + '</button>';
    }).join('');
  }
  function stepLb(delta) {
    var d = data[lb.scene]; if (!d) return;
    lb.i = (lb.i + delta + d.slides.length) % d.slides.length;
    renderLb();
  }
  document.addEventListener('click', function (ev) {
    var el = ev.target.closest ? ev.target.closest('[data-slide]') : null;
    if (!el || !dlg) return;
    var parts = String(el.dataset.slide).split('-');
    var scene = parts[0], idx = parseInt(parts[1], 10) - 1;
    if (!data[scene]) return;
    lb.scene = scene;
    lb.i = Math.max(0, Math.min(idx, data[scene].slides.length - 1));
    lb.trigger = el;
    renderLb();
    if (typeof dlg.showModal === 'function') dlg.showModal(); else dlg.setAttribute('open', '');
    document.documentElement.style.overflow = 'hidden';
  });
  if (dlg) {
    $('#lb-close').addEventListener('click', function () { dlg.close(); });
    $('#lb-prev').addEventListener('click', function () { stepLb(-1); });
    $('#lb-next').addEventListener('click', function () { stepLb(1); });
    dotsEl.addEventListener('click', function (ev) {
      var b = ev.target.closest ? ev.target.closest('.lb-dot') : null;
      if (b) { lb.i = parseInt(b.dataset.i, 10); renderLb(); }
    });
    dlg.addEventListener('click', function (ev) { if (ev.target === dlg) dlg.close(); });
    dlg.addEventListener('keydown', function (ev) {
      if (ev.key === 'ArrowRight') { ev.preventDefault(); stepLb(1); }
      else if (ev.key === 'ArrowLeft') { ev.preventDefault(); stepLb(-1); }
    });
    dlg.addEventListener('close', function () {
      document.documentElement.style.overflow = '';
      if (lb.trigger && lb.trigger.focus) lb.trigger.focus();
    });
  }

  /* ---------- 导航高亮 + 顶部进度线（rAF 节流） ---------- */
  var ids = ['product', 'generator', 'repos', 'global', 'verify', 'strategy'];
  var secs = ids.map(function (id) { return document.getElementById(id); }).filter(Boolean);
  var links = {};
  $$('.nav-links a').forEach(function (a) { links[a.getAttribute('href').slice(1)] = a; });
  var bar = $('#scrollbar'), ticking = false;
  function onScroll() {
    ticking = false;
    var doc = document.documentElement;
    var max = doc.scrollHeight - window.innerHeight;
    var p = max > 0 ? Math.min(1, Math.max(0, window.scrollY / max)) : 0;
    if (bar) bar.style.transform = 'scaleX(' + p.toFixed(4) + ')';
    var current = '';
    secs.forEach(function (s) { if (s.getBoundingClientRect().top <= 140) current = s.id; });
    ids.forEach(function (id) { if (links[id]) links[id].classList.toggle('is-active', id === current); });
  }
  window.addEventListener('scroll', function () {
    if (!ticking) { ticking = true; requestAnimationFrame(onScroll); }
  }, { passive: true });
  window.addEventListener('resize', function () {
    if (!ticking) { ticking = true; requestAnimationFrame(onScroll); }
  });
  onScroll();

  window.__siteReady = true;
})();
