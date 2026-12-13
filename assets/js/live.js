/* ECSL: every page's content from the shared Google Sheet.
   Tabs are named after the site menus:
     Home_기본정보, Home_메인사진, Home_연구실비전,
     Team_교수, Team_교수약력, Team_구성원,
     Research_연구분야, Research_응용분야, Research_연구그림, Research_연구과제, Research_기술이전,
     Achievements_요약, Achievements_논문, Achievements_특허, Achievements_수상, Achievements_Scholar,
     News_소식, News_앨범, Contact_연락처
   If a tab cannot be read, or is empty, the content already in the page stays. */
(function () {
  'use strict';
  var C = window.ECSL || {};
  if (!C.sheetId || !window.fetch) return;
  var BASE = 'https://docs.google.com/spreadsheets/d/' + encodeURIComponent(C.sheetId) + '/gviz/tq?tqx=out:csv&headers=1&sheet=';

  /* ---------- helpers ---------- */
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function yes(v) { v = String(v || '').trim(); return v === '' ? null : /^(y|yes|true|o|1|예|게시|v|✓|✔)$/i.test(v); }
  function shown(r) { return yes(r['게시']) !== false; }          /* 게시 empty or Y = shown, N = hidden */
  function safeUrl(u) { u = String(u || '').trim(); return /^https?:\/\//i.test(u) ? u : ''; }
  function driveId(u) { var m = String(u || '').match(/(?:drive|docs)\.google\.com\/(?:file\/d\/|open\?id=|uc\?(?:export=\w+&)?id=|thumbnail\?id=)([\w-]{20,})/); return m ? m[1] : ''; }
  function img(u, w) { var id = driveId(u); return id ? 'https://lh3.googleusercontent.com/d/' + id + '=w' + (w || 1600) : safeUrl(u); }
  function each(sel, fn) { Array.prototype.forEach.call(document.querySelectorAll(sel), fn); }
  function year(s) { var m = String(s || '').match(/(19|20)\d\d/); return m ? +m[0] : 0; }
  function dkey(s) { var m = String(s || '').match(/(\d{4})\D*(\d{1,2})?\D*(\d{1,2})?/); return m ? (+m[1]) * 10000 + (+(m[2] || 0)) * 100 + (+(m[3] || 0)) : 0; }
  function order(list) { return list.map(function (r, i) { r._i = i; return r; }).sort(function (a, b) { return ((+a['순서'] || 999) - (+b['순서'] || 999)) || (a._i - b._i); }); }
  function lines(s) { return esc(s).replace(/\n/g, '<br>'); }

  function parseCSV(t) {
    var rows = [], row = [], cur = '', q = false;
    for (var i = 0; i < t.length; i++) {
      var c = t[i];
      if (q) { if (c === '"') { if (t[i + 1] === '"') { cur += '"'; i++; } else q = false; } else cur += c; }
      else if (c === '"') q = true;
      else if (c === ',') { row.push(cur); cur = ''; }
      else if (c === '\n') { row.push(cur); rows.push(row); row = []; cur = ''; }
      else if (c !== '\r') cur += c;
    }
    if (cur !== '' || row.length) { row.push(cur); rows.push(row); }
    return rows;
  }
  function fetchTab(tab) {
    return fetch(BASE + encodeURIComponent(tab), { cache: 'no-store' }).then(function (r) { if (!r.ok) throw new Error(r.status); return r.text(); });
  }
  function load(tab, need) {
    return fetchTab(tab).then(function (t) {
      var rows = parseCSV(t); if (!rows.length) throw new Error('empty');
      var head = rows[0].map(function (h) { return h.trim(); });
      need.forEach(function (n) { if (head.indexOf(n) < 0) throw new Error('missing column ' + n); });
      return rows.slice(1).map(function (c) { var o = {}; head.forEach(function (h, i) { o[h] = (c[i] || '').trim(); }); return o; })
        .filter(function (o) { return Object.keys(o).some(function (k) { return k !== '안내' && k !== '순서' && o[k]; }); });
    });
  }
  function run(tab, need, fn, sel) {
    if (sel && !document.querySelector(sel)) return;
    load(tab, need).then(function (rows) { if (rows.length) fn(rows); })
      .catch(function (e) { if (window.console) console.info('[ECSL] ' + tab + ': page content kept (' + e.message + ')'); });
  }
  function fill(sel, html) { each(sel, function (el) { el.innerHTML = html; }); }

  /* ---------- key-value tabs (항목 / 내용): Home_기본정보, Team_교수, Contact_연락처 ---------- */
  function sloganHtml(t) {
    var w = esc(t).split(' ');
    if (w.length >= 2) {
      w[0] = '<span class="d">' + w[0].charAt(0) + '</span>' + w[0].slice(1);
      w[w.length - 1] = '<span class="c">' + w[w.length - 1].charAt(0) + '</span>' + w[w.length - 1].slice(1);
    }
    return w.map(function (x) { return x === '&amp;' ? '<span class="amp">&amp;</span>' : x; }).join(' ');
  }
  function applyKV(tab, rows) {
    var kv = {};
    rows.forEach(function (r) { if (r['항목'] && r['내용']) kv[r['항목']] = r['내용']; });
    each('[data-kv^="' + tab + ':"]', function (el) {
      var key = el.getAttribute('data-kv').split(':')[1], v = kv[key]; if (!v) return;
      if (el.getAttribute('data-fmt') === 'slogan') el.innerHTML = sloganHtml(v);
      else el.innerHTML = lines(v);
      if (el.tagName === 'A' && /@/.test(v)) el.href = 'mailto:' + v;
    });
    each('[data-kv-img^="' + tab + ':"]', function (el) {
      var u = img(kv[el.getAttribute('data-kv-img').split(':')[1]], 900); if (!u) return;
      var p = new Image(); p.onload = function () { el.style.setProperty('--img', 'url("' + u + '")'); el.classList.add('has-img'); }; p.src = u;
    });
    each('[data-kv-map^="' + tab + ':"]', function (el) {
      var q = kv[el.getAttribute('data-kv-map').split(':')[1]];
      if (q) el.src = 'https://www.google.com/maps?q=' + encodeURIComponent(q) + '&output=embed';
    });
    if (tab === 'Home_기본정보' && kv['로고 링크'] && driveId(kv['로고 링크']) !== C.logoId) {
      var u = img(kv['로고 링크'], 800), chip = document.querySelector('.logo-chip');
      if (u && chip) { var li = new Image(); li.className = 'logo-img'; li.alt = kv['연구실 이름'] || 'ECSL'; li.onload = function () { chip.innerHTML = ''; chip.appendChild(li); }; li.src = u; }
    }
  }
  ['Home_기본정보', 'Team_교수', 'Contact_연락처'].forEach(function (tab) {
    if (tab !== 'Home_기본정보' && !document.querySelector('[data-kv^="' + tab + ':"],[data-kv-img^="' + tab + ':"],[data-kv-map^="' + tab + ':"]')) return;
    load(tab, ['항목', '내용']).then(function (rows) { applyKV(tab, rows); })
      .catch(function (e) { if (window.console) console.info('[ECSL] ' + tab + ': page content kept (' + e.message + ')'); });
  });

  /* ---------- Home ---------- */
  function renderHeroPhotos(rows) {
    var list = order(rows.filter(function (x) { return yes(x['게시']) && img(x['사진 링크']); }));
    each('[data-live="hero-photos"]', function (box) {
      if (!list.length) return;
      var sec = Math.max(3, +box.getAttribute('data-interval') || 5), seen = [], idx = 0, timer = null;
      var still = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
      function next() { if (seen.length < 2) return; seen[idx].classList.remove('on'); idx = (idx + 1) % seen.length; seen[idx].classList.add('on'); }
      function start() { if (!timer && !still && seen.length > 1) timer = setInterval(next, sec * 1000); }
      function stop() { clearInterval(timer); timer = null; }
      list.forEach(function (r) {
        var im = new Image(); im.alt = ''; im.decoding = 'async';
        im.onload = function () { box.appendChild(im); seen.push(im); if (seen.length === 1) requestAnimationFrame(function () { im.classList.add('on'); }); start(); };
        im.src = img(r['사진 링크'], 2400);
      });
      document.addEventListener('visibilitychange', function () { if (document.hidden) stop(); else start(); });
    });
  }
  function renderVision(rows) {
    fill('[data-live="vision"]', order(rows.filter(shown)).map(function (r) {
      return '<li><span class="chk" aria-hidden="true"></span><div><p class="v">' + (r['구분'] ? '<b>' + esc(r['구분']) + ':</b> ' : '') + esc(r['시작']) +
        (r['목표'] ? ' <span class="to">' + esc(r['목표']) + '</span>' : '') + '</p>' + (r['설명'] ? '<p>' + esc(r['설명']) + '</p>' : '') + '</div></li>';
    }).join(''));
  }

  /* ---------- Research ---------- */
  function renderAreas(rows) {
    var list = order(rows.filter(function (r) { return shown(r) && r['제목']; })); if (!list.length) return;
    fill('[data-live="areas"]', list.map(function (r) {
      var u = img(r['그림 링크'], 1400), tags = String(r['키워드'] || '').split(/[,·\n]/).map(function (t) { return t.trim(); }).filter(Boolean);
      return '<article class="card area">' + (u ? '<figure class="fig"><img src="' + esc(u) + '" alt="' + esc(r['제목']) + '" loading="lazy"></figure>' : '') +
        '<h3>' + esc(r['제목']) + '</h3>' + (r['영문 제목'] ? '<p class="en">' + esc(r['영문 제목']) + '</p>' : '') + (r['설명'] ? '<p>' + lines(r['설명']) + '</p>' : '') +
        (tags.length ? '<p class="kw-h">Research keywords</p><ul class="tags">' + tags.map(function (t) { return '<li>' + esc(t) + '</li>'; }).join('') + '</ul>' : '') + '</article>';
    }).join(''));
  }
  function renderApps(rows) {
    fill('[data-live="apps"]', order(rows.filter(function (r) { return shown(r) && r['내용']; })).map(function (r) {
      return '<li><span class="chk" aria-hidden="true"></span><div><p class="v">' + esc(r['내용']) + '</p></div></li>';
    }).join(''));
  }
  function renderFigs(rows) {
    fill('[data-live="research-figs"]', order(rows.filter(function (r) { return shown(r) && img(r['사진 링크']); })).map(function (r) {
      var u = img(r['사진 링크'], 1600);
      return '<a href="' + esc(u) + '" target="_blank" rel="noopener"><img src="' + esc(u) + '" alt="' + esc(r['제목']) + '" loading="lazy"></a>';
    }).join(''));
  }
  function renderProjects(rows) {
    fill('[data-live="projects"]', rows.filter(function (r) { return shown(r) && r['과제명']; }).map(function (r) {
      return '<tr><td class="nowrap">' + esc(r['기간']) + '</td><td>' + esc(r['과제명']) + '</td><td>' + esc(r['지원기관']) + '</td></tr>';
    }).join(''));
  }
  function timeline(rows, dateCol, textCol) {
    return rows.filter(function (r) { return shown(r) && r[textCol]; }).map(function (r) {
      return '<li><span class="date">' + esc(r[dateCol]) + '</span><span>' + esc(r[textCol]) + '</span></li>';
    }).join('');
  }

  /* ---------- Achievements ---------- */
  var COUNTS = {}, OVERRIDE = {}, PUBS = [], SCHOLAR = [];
  var ORDER = { '국제저널': 0, '국제학회': 1, '국내저널': 2, '국내학회': 3 };
  function setStats() {
    var auto = { '국제저널': COUNTS['국제저널'], '국제학회': COUNTS['국제학회'], '국내논문': (COUNTS['국내저널'] || 0) + (COUNTS['국내학회'] || 0), '특허': COUNTS['특허'] };
    each('[data-live="stats"] li[data-key]', function (li) {
      var k = li.getAttribute('data-key'), o = OVERRIDE[k], b = li.querySelector('b'), sp = li.querySelector('span');
      var v = o && o['숫자'] ? o['숫자'] : auto[k];
      if (v != null && v !== '' && !(typeof v === 'number' && isNaN(v))) b.textContent = v;
      if (o && o['표시 이름']) sp.textContent = o['표시 이름'];
    });
  }
  function norm(t) { return String(t || '').toLowerCase().replace(/[^0-9a-z가-힣]+/g, ''); }
  function drawPubs() {
    var seen = {};
    PUBS.forEach(function (r) { seen[norm(r['제목'])] = 1; });
    var extra = SCHOLAR.filter(function (r) { var k = norm(r['제목']); if (!k || seen[k]) return false; seen[k] = 1; return true; });
    var list = PUBS.concat(extra).sort(function (a, b) { return ((ORDER[a['구분']] || 0) - (ORDER[b['구분']] || 0)) || (year(b['연도']) - year(a['연도'])); });
    Object.keys(ORDER).forEach(function (k) { COUNTS[k] = list.filter(function (r) { return r['구분'] === k; }).length; });
    setStats();
    each('[data-live="pubs"]', function (el) {
      var cur = document.querySelector('.tab[data-filter][aria-pressed="true"]'), f = cur ? cur.getAttribute('data-filter') : 'all';
      el.innerHTML = list.map(function (r) {
        var meta = [r['학술지·학회'], r['권'] ? 'Vol. ' + r['권'] : '', r['페이지'] ? 'pp. ' + r['페이지'] : '', r['색인']].filter(Boolean).join(', ');
        var t = esc(r['제목']), link = safeUrl(r['링크']);
        if (link) t = '<a href="' + esc(link) + '" target="_blank" rel="noopener">' + t + '</a>';
        return '<li data-kind="' + esc(r['구분']) + '"' + (f !== 'all' && r['구분'] !== f ? ' hidden' : '') + '><span class="kind">' + esc(r['구분']) + '</span>' +
          (r._scholar ? '<span class="kind gs" title="Google Scholar에서 자동으로 가져온 논문">Scholar</span>' : '') +
          '<span class="t">' + t + '</span><span class="meta"><span class="yr">' + esc(r['연도']) + '</span> · ' + esc(r['저자']) + (meta ? ' · ' + esc(meta) : '') + '</span></li>';
      }).join('') || '<li class="none">등록된 논문이 없습니다.</li>';
    });
  }
  function guessKind(venue, title) {
    var ko = /[가-힣]/.test(venue + title);
    var conf = /conference|proceeding|symposium|congress|workshop|meeting|intermag|ecce|icems|icem|compumag|cefc|mmm|학술대회|추계|춘계|하계/i.test(venue);
    if (/journal|transactions|letters|access|energies|논문지|magazine/i.test(venue) && !/proceeding/i.test(venue)) conf = false;
    return (ko ? '국내' : '국제') + (conf ? '학회' : '저널');
  }
  function renderScholar(text) {
    var rows = parseCSV(text); if (rows.length < 2) return;
    var col = function (i) { return rows.slice(1).map(function (r) { return (r[i] || '').trim(); }); };
    var T = col(0), AV = col(1), Y = col(2), L = col(4), out = [];
    // gviz returns the first tab when Achievements_Scholar does not exist; real Scholar rows link to /citations
    if (!L.some(function (x) { return /citations|scholar/i.test(x); })) return;
    for (var i = 0; i < T.length; i++) {
      if (!T[i] || /^#|^loading/i.test(T[i])) continue;
      var venue = (AV[2 * i + 1] || '').replace(/,?\s*(19|20)\d\d\s*$/, '').trim();
      var link = L[i] ? (/^https?:/.test(L[i]) ? L[i] : 'https://scholar.google.com' + L[i]) : '';
      out.push({ '구분': guessKind(venue, T[i]), '연도': Y[i] || '', '저자': AV[2 * i] || '', '제목': T[i], '학술지·학회': venue, '링크': link, _scholar: true });
    }
    if (out.length) { SCHOLAR = out; drawPubs(); }
  }
  function renderPatents(rows) {
    var list = rows.filter(function (r) { return shown(r) && r['명칭']; });
    COUNTS['특허'] = list.length; setStats();
    fill('[data-live="patents"]', list.map(function (r) {
      return '<li><span class="kind">' + esc(r['구분'] || '특허') + '</span><span class="t">' + esc(r['명칭']) + '</span>' +
        '<span class="meta"><span class="yr">' + esc(r['등록·출원일']) + '</span> · ' + esc(r['발명자']) + (r['번호'] ? ' · ' + esc(r['번호']) : '') + '</span></li>';
    }).join('') || '<li class="none">등록된 특허가 없습니다.</li>');
  }

  /* ---------- Team ---------- */
  function renderMembers(rows) {
    var groups = ['박사과정', '석사과정', '학부연구생'];
    var html = groups.map(function (g) {
      var ms = rows.filter(function (r) { return r['구분'] === g && r['이름'] && shown(r); }); if (!ms.length) return '';
      return '<h3 class="mini">' + g + '</h3><ul class="people">' + ms.map(function (r) {
        var u = img(r['사진 링크'], 300);
        return '<li class="card person"><span class="avatar">' + (u ? '<img src="' + esc(u) + '" alt="" loading="lazy">' : esc(r['이름'].charAt(0))) + '</span><div><b>' + esc(r['이름']) + '</b>' +
          '<span>' + esc(r['연구 분야']) + '</span><span class="muted">' + esc(r['입학·졸업 연도']) + '</span></div></li>';
      }).join('') + '</ul>';
    }).join('');
    if (html) fill('[data-live="members"]', html);
    var al = rows.filter(function (r) { return /졸업/.test(r['구분']) && r['이름'] && shown(r); });
    if (al.length) fill('[data-live="alumni"]', al.map(function (r) {
      return '<tr><td>' + esc(r['구분']) + '</td><td>' + esc(r['이름']) + '</td><td>' + esc(r['입학·졸업 연도']) + '</td><td>' + esc(r['연구 분야']) + '</td><td>' + esc(r['진로']) + '</td></tr>';
    }).join(''));
  }

  /* ---------- News ---------- */
  function renderNews(rows) {
    var list = rows.filter(function (r) { return yes(r['게시']) && r['제목']; }).sort(function (a, b) { return dkey(b['날짜']) - dkey(a['날짜']); });
    each('[data-live="news"]', function (el) {
      var lim = +el.getAttribute('data-limit') || 0, l = lim ? list.slice(0, lim) : list;
      el.innerHTML = l.length ? l.map(function (r) {
        var u = img(r['사진 링크'], 400), link = safeUrl(r['관련 링크']), t = esc(r['제목']);
        if (link) t = '<a href="' + esc(link) + '" target="_blank" rel="noopener">' + t + '</a>';
        return '<li class="card news-card">' + (u ? '<img class="thumb" src="' + esc(u) + '" alt="" loading="lazy">' : '<span class="thumb ph" aria-hidden="true"></span>') +
          '<div><span class="date">' + esc(r['날짜']) + '</span><h3>' + t + '</h3>' + (r['요약'] ? '<p>' + esc(r['요약']) + '</p>' : '') + '</div></li>';
      }).join('') : '<li class="none">새 소식이 없습니다.</li>';
    });
  }
  function renderAlbum(rows) {
    var list = rows.filter(function (r) { return yes(r['게시']) && img(r['사진 링크']); }).sort(function (a, b) { return dkey(b['날짜']) - dkey(a['날짜']); });
    fill('[data-live="album"]', list.length ? list.map(function (r) {
      var big = img(r['사진 링크'], 2000), small = img(r['사진 링크'], 600);
      return '<li><a href="' + esc(big) + '" target="_blank" rel="noopener"><img src="' + esc(small) + '" alt="' + esc(r['제목']) + '" loading="lazy">' +
        '<span>' + esc(r['제목']) + '</span><small>' + esc(r['날짜']) + '</small></a></li>';
    }).join('') : '<li class="none">아직 등록된 사진이 없습니다.</li>');
  }

  /* ---------- load ---------- */
  run('Home_메인사진', ['게시', '사진 링크'], renderHeroPhotos, '[data-live="hero-photos"]');
  run('Home_연구실비전', ['시작'], renderVision, '[data-live="vision"]');
  run('Team_교수약력', ['기간', '내용'], function (r) { fill('[data-live="cv"]', timeline(r, '기간', '내용')); }, '[data-live="cv"]');
  run('Team_구성원', ['구분', '이름'], renderMembers, '[data-live="members"],[data-live="alumni"]');
  run('Research_연구분야', ['제목'], renderAreas, '[data-live="areas"]');
  run('Research_응용분야', ['내용'], renderApps, '[data-live="apps"]');
  run('Research_연구그림', ['사진 링크'], renderFigs, '[data-live="research-figs"]');
  run('Research_연구과제', ['기간', '과제명'], renderProjects, '[data-live="projects"]');
  run('Research_기술이전', ['날짜', '내용'], function (r) { fill('[data-live="transfer"]', timeline(r, '날짜', '내용')); }, '[data-live="transfer"]');
  run('Achievements_수상', ['날짜', '내용'], function (r) { fill('[data-live="awards"]', timeline(r, '날짜', '내용')); }, '[data-live="awards"]');
  run('Achievements_요약', ['구분', '숫자'], function (r) { r.forEach(function (x) { OVERRIDE[x['구분']] = x; }); setStats(); }, '[data-live="stats"]');
  run('Achievements_논문', ['구분', '연도', '제목'], function (r) { PUBS = r.filter(function (x) { return shown(x) && x['제목']; }); drawPubs(); }, '[data-live="pubs"],[data-live="stats"]');
  run('Achievements_특허', ['명칭'], renderPatents, '[data-live="patents"],[data-live="stats"]');
  if (document.querySelector('[data-live="pubs"]')) {
    fetchTab('Achievements_Scholar').then(renderScholar).catch(function (e) { if (window.console) console.info('[ECSL] Scholar: not added (' + e.message + ')'); });
  }
  run('News_소식', ['게시', '날짜', '제목'], renderNews, '[data-live="news"]');
  run('News_앨범', ['게시', '사진 링크'], renderAlbum, '[data-live="album"]');
})();
