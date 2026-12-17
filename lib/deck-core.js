/* deck-core.js — 晋升答辩 / 复盘 / 立项 故事线生成与检查（浏览器与 Node 共用）
 * 示例数据全部虚构。MIT License。 */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.DeckCore = factory();
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  var SEC_ORDER = ['open', 'context', 'results', 'attribution', 'plan', 'qa'];
  var SCENES = {
    promo: {
      name: '晋升答辩', audience: '评审委员会：直属上级、跨部门评委、HR',
      focus: '你是否已经在下一级的水平上稳定工作；成果有没有证据；影响范围多大',
      minutes: 15,
      sec: {
        open: { title: '开场：一句话结论', hint: '一句话说清申请哪一级、凭什么。例：申请资深交互设计师，近一年主导 2 个跨端项目的交互方案。' },
        context: { title: '背景：职级要求对照', hint: '每行一条：职级要求 → 我对应的事例。' },
        results: { title: '成果：关键成果', hint: '每行一条，用竖线分 3 段：成果 | 数字（含前后对比） | 证据来源。最多 3 条。' },
        attribution: { title: '归因：我的贡献与团队/环境', hint: '每行一条：哪部分是我做的，哪部分靠团队或外部条件。' },
        plan: { title: '规划：下一级的能力计划', hint: '每行一条：时间 + 要做的事 + 怎么衡量。' },
        qa: { title: '答问：预判评委会问什么', hint: '每行一个问题，可用竖线写简短回答。' }
      }
    },
    review: {
      name: '季度复盘', audience: '直属上级与团队成员',
      focus: '目标和结果差多少；偏差原因是不是找到了；下季度怎么改',
      minutes: 10,
      sec: {
        open: { title: '开场：本季结论', hint: '一句话：目标完成多少，最大的一个偏差是什么。' },
        context: { title: '背景：季初目标', hint: '每行一个季初目标，最好带数字。' },
        results: { title: '成果：目标 vs 结果', hint: '每行：事项 | 数字（目标 → 实际） | 证据来源。' },
        attribution: { title: '归因：偏差从哪来', hint: '每行一条原因，写清是可控还是不可控。' },
        plan: { title: '规划：下季度改什么', hint: '每行：时间 + 动作 + 衡量方式。' },
        qa: { title: '答问：需要的支持与问题', hint: '每行一个可能被问到的问题或你需要的支持。' }
      }
    },
    kickoff: {
      name: '立项汇报', audience: '决策人与资源方（研发、测试、业务）',
      focus: '问题是不是真的存在；投入多少、换来什么；风险和退出条件',
      minutes: 20,
      sec: {
        open: { title: '开场：要什么资源，解决什么问题', hint: '一句话：申请多少人、多长时间，解决什么问题。' },
        context: { title: '背景：问题与证据', hint: '每行一条问题现象，带来源（访谈、工单、数据看板）。' },
        results: { title: '预期成果：目标与衡量', hint: '每行：目标 | 数字（现状 → 目标） | 数据来源。' },
        attribution: { title: '依据：为什么是这个方案', hint: '每行一条依据或备选方案对比；写清前提条件。' },
        plan: { title: '规划：里程碑与退出条件', hint: '每行：时间 + 里程碑 + 验收标准；最后写一条止损条件。' },
        qa: { title: '答问：风险与预案', hint: '每行一个风险问题，可用竖线写预案。' }
      }
    }
  };

  // 说过头的词：[正则, 原因, 改法]
  var OVERCLAIM = [
    [/全面|彻底|根本性/, '范围说得太满', '写清覆盖了哪些模块或多少比例'],
    [/颠覆|革命性|史无前例|划时代/, '定性太重，评委会追问依据', '换成可对比的前后数字'],
    [/行业第一|业界领先|行业领先|遥遥领先|首创|行业首个|全网首/, '对外比较需要外部证据', '删掉，或附上第三方来源'],
    [/100%|百分之百|零缺陷|零失误/, '绝对化数字很难成立', '写实际统计口径和样本量'],
    [/完美|极致|无可挑剔/, '形容词替代了结果', '写出具体改了什么'],
    [/独立完成|一个人(完成|做|搞)|独自|一手打造|全靠我/, '抹掉了协作方', '写清你负责哪段，谁配合了'],
    [/所有用户|全部用户|一切问题|任何问题/, '全称判断', '写清样本或范围'],
    [/保证|一定能|必然|肯定能/, '把计划说成了承诺', '改成目标 + 前提条件']
  ];
  var VAGUE = /极大|大幅|显著|明显|大大|很多|不少|较好|有效提升|稳步提升/;
  var SOURCE_HINT = /看板|报表|截图|链接|问卷|日志|纪要|埋点|A\/?B|工单|访谈|评审|记录|数据平台|周报|文档|测试报告/;
  var BASELINE = /→|->|从.+(到|至)|对比|基线|同比|环比|提升|下降|降低|减少|增加|目标/;
  var TIME = /Q[1-4]|下季度|本季度|下半年|每月|每周|每季度|[0-9一二三四五六七八九十]+\s*(月|周|天|日|个月)|上半年|下半年|年底|年中|\d{4}[-/.年]/;

  function splitLines(text) {
    return String(text || '').split(/\r?\n/).map(function (s) { return s.trim(); }).filter(Boolean);
  }
  function splitBar(line) {
    return line.split(/\s*[|｜]\s*/).map(function (s) { return s.trim(); });
  }
  function hasDigit(s) { return /[0-9０-９]/.test(s); }

  function checkLine(sec, line, issues, idx) {
    OVERCLAIM.forEach(function (rule) {
      var m = line.match(rule[0]);
      // 「目标 100%」是写目标，不是宣称结果（第 2 轮修正）
      if (m && /100%|百分之百/.test(m[0]) && /目标\s*(值|是|为)?\s*$/.test(line.slice(0, m.index))) m = null;
      if (m) issues.push({ level: 'warn', type: '说过头', sec: sec, line: idx, word: m[0], msg: '「' + m[0] + '」' + rule[1] + '：' + rule[2] });
    });
    var v = line.match(VAGUE);
    if (v && !hasDigit(line)) issues.push({ level: 'warn', type: '说过头', sec: sec, line: idx, word: v[0], msg: '「' + v[0] + '」没有数字支撑：换成具体数字' });
  }

  function buildDeck(sceneKey, inputs, opts) {
    var scene = SCENES[sceneKey];
    if (!scene) throw new Error('未知场景：' + sceneKey);
    opts = opts || {};
    var minutes = Number(opts.minutes) || scene.minutes;
    var name = (opts.name || '').trim() || '（你的名字）';
    var issues = [];
    var data = {};
    SEC_ORDER.forEach(function (k) { data[k] = splitLines(inputs && inputs[k]); });
    SEC_ORDER.forEach(function (k) { data[k].forEach(function (l, i) { checkLine(k, l, issues, i + 1); }); });

    // 证据检查
    if (!data.open.length) issues.push({ level: 'error', type: '缺内容', sec: 'open', line: 0, msg: '开场为空：先写一句话结论' });
    if (!data.results.length) issues.push({ level: 'error', type: '缺证据', sec: 'results', line: 0, msg: '成果为空：至少写 1 条带数字的成果' });
    var results = data.results.slice(0, 3).map(function (l, i) {
      var p = splitBar(l);
      var r = { what: p[0] || '', num: p[1] || '', src: p[2] || '' };
      var all = l;
      if (!hasDigit(all)) issues.push({ level: 'error', type: '缺证据', sec: 'results', line: i + 1, msg: '第 ' + (i + 1) + ' 条成果没有数字' });
      else if (!BASELINE.test(all)) issues.push({ level: 'warn', type: '缺证据', sec: 'results', line: i + 1, msg: '第 ' + (i + 1) + ' 条只有结果，没有对比基线（之前是多少？）' });
      if (!r.src && !SOURCE_HINT.test(all)) issues.push({ level: 'warn', type: '缺证据', sec: 'results', line: i + 1, msg: '第 ' + (i + 1) + ' 条没写证据来源（看板、报表、评审纪要……）' });
      return r;
    });
    if (data.results.length > 3) issues.push({ level: 'warn', type: '结构', sec: 'results', line: 4, msg: '成果超过 3 条，只取前 3 条；其余放附录' });
    if (!data.attribution.length) issues.push({ level: 'error', type: '缺归因', sec: 'attribution', line: 0, msg: '没有归因：评委分不清哪些是你做的' });
    else if (!data.attribution.some(function (l) { return /团队|协作|配合|同事|外部|市场|季节|研发|测试|运营|前提|不可控|依赖/.test(l); }))
      issues.push({ level: 'warn', type: '缺归因', sec: 'attribution', line: 0, msg: '归因里只有自己：补一条团队或外部因素，可信度更高' });
    data.plan.forEach(function (l, i) {
      if (!TIME.test(l)) issues.push({ level: 'warn', type: '规划', sec: 'plan', line: i + 1, msg: '规划第 ' + (i + 1) + ' 条没有时间点' });
    });
    if (!data.plan.length) issues.push({ level: 'error', type: '规划', sec: 'plan', line: 0, msg: '没有规划' });
    if (data.qa.length < 3) issues.push({ level: 'warn', type: '答问', sec: 'qa', line: 0, msg: '预判问题少于 3 个（现在 ' + data.qa.length + ' 个）' });

    // 页序
    var pages = [];
    function add(sec, title, bullets, notes, kind, extra) {
      var p = { no: pages.length + 1, sec: sec, title: title, bullets: bullets, notes: notes, kind: kind || 'list' };
      if (extra) for (var k in extra) p[k] = extra[k];
      pages.push(p);
    }
    var S = scene.sec;
    add('cover', scene.name + '｜' + name, [scene.audience], '先报姓名和申请事项，10 秒内进入结论。', 'cover');
    add('open', S.open.title, data.open.slice(0, 2), '只讲结论，不讲过程；评委的第一个判断在这一页形成。', 'statement');
    add('context', S.context.title, data.context.slice(0, 5), '对照式讲法：左边是要求或目标，右边是事实。', 'list');
    results.forEach(function (r, i) {
      add('results', S.results.title + ' ' + (i + 1) + '/' + results.length, [r.what, r.num, r.src ? '证据：' + r.src : '证据：待补'],
        '先说数字，再说怎么做到的，最后指向证据页。一页只讲一件事。', 'metric', { metric: r });
    });
    if (!results.length) add('results', S.results.title, ['（待补：带数字的成果）'], '这一页不能空着进答辩。', 'metric', { metric: { what: '待补', num: '', src: '' } });
    add('attribution', S.attribution.title, data.attribution.slice(0, 5), '主动区分自己和团队的贡献，比被问出来更好。', 'list');
    add('plan', S.plan.title, data.plan.slice(0, 5), '每条规划带时间和衡量方式，结尾回到开场那句结论。', 'list');
    add('qa', S.qa.title, data.qa.slice(0, 6).map(function (l) { var p = splitBar(l); return p[1] ? p[0] + ' → ' + p[1] : p[0]; }),
      '这一页默认不放映，答问环节翻到这里。', 'list');
    add('end', '谢谢，请提问', [name], '留在这一页等提问。', 'cover');

    // 第 5 轮：约 1/3 时间留给答问；封面、结束、答问 3 页不占讲述时间
    var spoken = minutes * 2 / 3, lo = Math.round(spoken * 0.5), hi = Math.round(spoken) + 3;
    if (pages.length < lo) issues.push({ level: 'warn', type: '时长', sec: 'all', line: 0, msg: minutes + ' 分钟建议 ' + lo + '–' + hi + ' 页，现在 ' + pages.length + ' 页（建议值）' });
    if (pages.length > hi) issues.push({ level: 'warn', type: '时长', sec: 'all', line: 0, msg: minutes + ' 分钟建议不超过 ' + hi + ' 页，现在 ' + pages.length + ' 页（建议值）' });

    var errors = issues.filter(function (x) { return x.level === 'error'; }).length;
    return { scene: sceneKey, sceneName: scene.name, title: scene.name + '｜' + name, minutes: minutes, pages: pages, issues: issues,
      stats: { pages: pages.length, errors: errors, warns: issues.length - errors } };
  }

  function toMarkdown(deck) {
    var out = ['---', 'marp: true', 'paginate: true', 'title: ' + deck.title, '---', ''];
    deck.pages.forEach(function (p, i) {
      if (i) out.push('---', '');
      out.push('# ' + p.title, '');
      p.bullets.forEach(function (b) { if (b) out.push('- ' + b); });
      out.push('', '<!-- 讲述提示：' + p.notes + ' -->', '');
    });
    if (deck.issues.length) {
      out.push('---', '', '# 附：检查结果（放映前删掉这页）', '');
      deck.issues.forEach(function (x) { out.push('- [' + (x.level === 'error' ? '必须改' : '建议改') + '] ' + x.msg); });
      out.push('');
    }
    return out.join('\n');
  }

  var C = { cream: 'F4EFE3', ink: '111111', red: 'D7261E', yellow: 'F2B705', blue: '1D4E9E' };
  var FONT = 'Microsoft YaHei';
  function toPptx(deck, PptxGenJS) {
    var pptx = new PptxGenJS();
    pptx.layout = 'LAYOUT_16x9';
    pptx.title = deck.title;
    pptx.company = '示例（虚构）';
    deck.pages.forEach(function (p) {
      var s = pptx.addSlide();
      s.background = { color: C.cream };
      var accent = p.sec === 'results' ? C.red : p.sec === 'plan' ? C.blue : p.sec === 'attribution' ? C.yellow : C.ink;
      if (p.kind === 'cover') {
        s.addShape(pptx.ShapeType.rect, { x: 0, y: 0, w: 3.2, h: 5.625, fill: { color: C.red } });
        s.addShape(pptx.ShapeType.ellipse, { x: 2.2, y: 3.4, w: 2.0, h: 2.0, fill: { color: C.yellow } });
        s.addShape(pptx.ShapeType.rect, { x: 8.6, y: 0, w: 1.4, h: 1.4, fill: { color: C.blue } });
        s.addText(p.title, { x: 3.6, y: 1.5, w: 6, h: 1.4, fontFace: FONT, fontSize: 30, bold: true, color: C.ink });
        s.addText(p.bullets.join('  '), { x: 3.6, y: 3.0, w: 6, h: 0.6, fontFace: FONT, fontSize: 14, color: C.ink });
      } else {
        s.addShape(pptx.ShapeType.rect, { x: 0.4, y: 0.35, w: 0.35, h: 0.35, fill: { color: accent } });
        s.addText(p.title, { x: 0.9, y: 0.2, w: 8.4, h: 0.65, fontFace: FONT, fontSize: 22, bold: true, color: C.ink });
        s.addShape(pptx.ShapeType.line, { x: 0.4, y: 0.95, w: 9.2, h: 0, line: { color: C.ink, width: 3 } });
        if (p.kind === 'metric') {
          var m = p.metric || {};
          var nlen = (m.num || '').length; // 第 3 轮：长数字缩字号，避免折行压到下一行
          s.addText(m.num || '（数字待补）', { x: 0.4, y: 1.3, w: 9.2, h: 1.5, fontFace: FONT, fontSize: nlen <= 12 ? 40 : nlen <= 18 ? 30 : 24, bold: true, color: C.red });
          s.addText(m.what || '', { x: 0.4, y: 2.9, w: 9.2, h: 0.8, fontFace: FONT, fontSize: 20, color: C.ink });
          s.addText(m.src ? '证据：' + m.src : '证据：待补', { x: 0.4, y: 4.2, w: 9.2, h: 0.5, fontFace: FONT, fontSize: 12, color: m.src ? C.blue : C.red });
        } else if (p.kind === 'statement') {
          s.addText(p.bullets.join('\n') || '（待补）', { x: 0.4, y: 1.4, w: 9.2, h: 2.6, fontFace: FONT, fontSize: 26, bold: true, color: C.ink, valign: 'middle' });
        } else {
          var items = (p.bullets.length ? p.bullets : ['（待补）']).map(function (b) { return { text: b, options: { bullet: { code: '25A0' }, breakLine: true } }; });
          s.addText(items, { x: 0.5, y: 1.2, w: 9.0, h: 3.9, fontFace: FONT, fontSize: 16, color: C.ink, valign: 'top', paraSpaceAfter: 8 });
        }
        s.addText(String(p.no), { x: 9.1, y: 5.15, w: 0.6, h: 0.35, fontFace: FONT, fontSize: 10, color: C.ink, align: 'right' });
      }
      s.addNotes('讲述提示：' + p.notes);
    });
    if (deck.issues.length) {
      var s2 = pptx.addSlide();
      s2.background = { color: C.cream };
      s2.addShape(pptx.ShapeType.rect, { x: 0, y: 0, w: 10, h: 0.9, fill: { color: C.yellow } });
      s2.addText('检查结果（放映前删掉这页）', { x: 0.4, y: 0.15, w: 9.2, h: 0.6, fontFace: FONT, fontSize: 20, bold: true, color: C.ink });
      var rows = deck.issues.slice(0, 12).map(function (x) { return { text: (x.level === 'error' ? '必须改｜' : '建议改｜') + x.msg, options: { bullet: true, breakLine: true, color: x.level === 'error' ? C.red : C.ink } }; });
      s2.addText(rows, { x: 0.5, y: 1.1, w: 9.0, h: 4.2, fontFace: FONT, fontSize: 12, valign: 'top' });
      s2.addNotes('这一页只给你自己看。');
    }
    return pptx;
  }

  var EXAMPLES = {
    promo: { name: '示例：林同学', minutes: 15, inputs: {
      open: '申请资深交互设计师：近一年负责 2 个跨端项目的交互方案，并把评审流程写成了团队规范',
      context: '职级要求：独立负责复杂模块 → 负责虚构项目「星图」设置中心改版\n职级要求：推动跨团队协作 → 与研发、测试共建交互验收清单\n职级要求：沉淀方法 → 输出组件状态规范 1 份',
      results: '设置中心改版，任务完成时长下降 | 从 94 秒到 61 秒（可用性测试 12 人） | 测试纪要链接\n交互验收清单上线，返工单减少 | 每版本 23 → 14 张 | 工单看板截图\n组件状态规范被更多小组采用 | 从 1 个（本组）到 3 个小组 | 设计规范文档',
      attribution: '我负责：信息架构、关键流程原型和验收清单初稿\n团队：研发同学做了性能优化，任务时长下降里有这部分贡献\n外部：同期产品砍掉了 2 个低频入口',
      plan: 'Q1：把验收清单接入研发提测流程，衡量返工单数\nQ2：带 1 名新人完成一个完整模块\n6 个月内：组件状态规范覆盖到 5 个小组',
      qa: '时长下降有多少是性能优化带来的？| 拆开看：去掉加载时间后仍下降 21 秒\n12 人样本够吗？| 只用来判断方向，上线后看埋点\n为什么现在申请？| 已连续两个季度承担下一级的工作'
    } },
    review: { name: '示例：设计组', minutes: 10, inputs: {
      open: '本季 4 个目标完成 3 个；最大偏差是新手引导完成率没达标',
      context: '目标 1：新手引导完成率 60%\n目标 2：设计走查覆盖全部提测需求\n目标 3：组件库新增 20 个组件\n目标 4：可用性测试每月 1 次',
      results: '新手引导完成率 | 目标 60% → 实际 48% | 埋点看板\n设计走查覆盖率 | 目标 100% → 实际 92% | 走查记录表\n组件库新增组件 | 目标 20 → 实际 22 个 | 组件库更新日志',
      attribution: '可控：引导第 3 步文案太长，测试中 5/8 人跳过\n不可控：本季渠道换了一批新用户，基线变了\n依赖：走查漏掉的 8% 是紧急修复单，没走提测流程',
      plan: '下季度第 2 周：引导第 3 步拆成两步，A/B 测试 2 周\n下季度起：紧急修复单补走查，周会抽查\n每月 1 次可用性测试保持',
      qa: '48% 的口径是什么？| 新注册 7 日内完成全部 5 步\n渠道变化影响多大？| 老渠道用户仍是 57%\n需要什么支持？| 需要研发 3 天排期做 A/B'
    } },
    kickoff: { name: '示例：座舱语音设置项目', minutes: 20, inputs: {
      open: '申请 1 名设计 + 2 名研发、6 周，解决车机语音设置找不到入口的问题',
      context: '用户访谈 8 人中 6 人找不到语音唤醒开关（访谈纪要）\n客服工单中「语音设置」相关占 14%（工单看板，虚构数据）\n竞品对照：入口层级 2 层，我们是 4 层',
      results: '入口层级 | 从 4 层到 2 层 | 原型走查记录\n找到语音开关的时间 | 从 38 秒到 15 秒以内 | 可用性测试\n相关工单占比 | 从 14% 降到 8% 以下 | 工单看板',
      attribution: '方案 A：设置首页加快捷入口，改动小，前提是首页还有位置\n方案 B：重做设置信息架构，收益大但需要 12 周\n选 A 的依据：6 周内可验证，不影响其他模块',
      plan: '第 2 周：完成原型和 6 人可用性测试\n第 4 周：研发完成，测试介入\n第 6 周：灰度 10% 车辆，看工单占比\n止损条件：第 2 周测试中找到时间未降到 25 秒以下，就停下改方案',
      qa: '为什么不直接做方案 B？| 先用 6 周验证问题是否在入口\n灰度出问题怎么办？| 保留旧入口，可一键回退\n6 周后谁负责维护？| 归入设置模块日常迭代'
    } }
  };

  return { SCENES: SCENES, SEC_ORDER: SEC_ORDER, OVERCLAIM: OVERCLAIM, buildDeck: buildDeck, toMarkdown: toMarkdown, toPptx: toPptx, EXAMPLES: EXAMPLES, COLORS: C };
});
