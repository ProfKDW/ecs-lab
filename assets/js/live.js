/* ECSL: every page's content from the site's own data files (assets/data/<tab>.csv), which the hourly refresh job
   copies from the shared Google Sheet. Visitors' browsers never contact the sheet.
   Tabs are named after the site menus:
     Home_기본정보, Home_메인사진, Home_연구실비전,
     Team_교수, Team_교수약력, Team_구성원,
     Research_연구분야, Research_응용분야, Research_연구그림, Research_연구과제, Research_기술이전,
     Achievements_요약, Achievements_논문, Achievements_특허, Achievements_수상,
     News_소식, News_앨범, Contact_연락처
   English pages (/en/, <html lang="en">) read the "(영문)" column next to each Korean column, and fall back to
   the Korean cell when the English one is empty.
   If a tab cannot be read, or is empty, the content already in the page stays. */
(function () {
  'use strict';
  var C = window.ECSL || {};
  if (!window.fetch) return;
  var BASE = (function () { var sc = document.currentScript; return sc && sc.src ? sc.src.replace(/js\/live\.js.*$/, 'data/') : 'assets/data/'; })();

  /* ---------- helpers ---------- */
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function yes(v) { v = String(v || '').trim(); return v === '' ? null : /^(y|yes|true|o|1|예|게시|v|✓|✔)$/i.test(v); }
  function shown(r) { return yes(r['게시']) !== false; }          /* 게시 empty or Y = shown, N = hidden */
  function safeUrl(u) { u = String(u || '').trim(); return /^https?:\/\//i.test(u) ? u : ''; }
  function driveId(u) { var m = String(u || '').match(/(?:drive|docs)\.google\.com\/(?:file\/d\/|open\?id=|uc\?(?:export=\w+&)?id=|thumbnail\?id=)([\w-]{20,})/); return m ? m[1] : ''; }
  var IMGDIR = (function () { var sc = document.currentScript; return sc && sc.src ? sc.src.replace(/js\/live\.js.*$/, 'img/') : 'assets/img/'; })();
  function img(u, w) {
    var raw = String(u || '').trim(), id = driveId(raw);
    if (id) return 'https://lh3.googleusercontent.com/d/' + id + '=w' + (w || 1600);
    if (/^[\w.-]+\.(jpe?g|png|webp|gif)$/i.test(raw)) return IMGDIR + raw + (C.imgV ? '?v=' + C.imgV : '');   /* a file already in the site (assets/img) */
    return safeUrl(raw);
  }
  function each(sel, fn) { Array.prototype.forEach.call(document.querySelectorAll(sel), fn); }
  function year(s) { var m = String(s || '').match(/(19|20)\d\d/); return m ? +m[0] : 0; }
  function dkey(s) { var m = String(s || '').match(/(\d{4})\D*(\d{1,2})?\D*(\d{1,2})?/); return m ? (+m[1]) * 10000 + (+(m[2] || 0)) * 100 + (+(m[3] || 0)) : 0; }
  function order(list) { return list.map(function (r, i) { r._i = i; return r; }).sort(function (a, b) { return ((+a['순서'] || 999) - (+b['순서'] || 999)) || (a._i - b._i); }); }
  function lines(s) { return esc(s).replace(/\n/g, '<br>'); }

  /* ---------- language ---------- */
  var EN = (document.documentElement.lang || '').toLowerCase().indexOf('en') === 0;
  function tx(r, col) { return EN ? (r[col + '(영문)'] || r['영문 ' + col] || r[col] || '') : (r[col] || ''); }
  function yrs(v) { v = String(v || ''); return EN ? v.replace(/(\d{4})\s*입학/, 'Since $1').replace(/(\d{4})\s*졸업/, '$1').replace(/현재/g, 'Present') : v; }
  var W = EN ? { none_pubs: 'No publications yet.', none_pat: 'No patents yet.', none_news: 'No news yet.', none_album: 'No photos yet.',
    groups: { '박사과정': 'Ph.D. Students', '석사과정': 'M.S. Students', '학부연구생': 'Undergraduate Researchers' },
    deg: { '박사 졸업': 'Ph.D.', '석사 졸업': 'M.S.', '학사 졸업': 'B.S.' },
    kind: { '국제저널': 'International Journal', '국제학회': 'International Conference', '국내저널': 'Domestic Journal', '국내학회': 'Domestic Conference' },
    pat: { '등록': 'Granted', '출원': 'Filed' } }
    : { none_pubs: '등록된 논문이 없습니다.', none_pat: '등록된 특허가 없습니다.', none_news: '새 소식이 없습니다.', none_album: '아직 등록된 사진이 없습니다.',
    groups: { '박사과정': '박사과정', '석사과정': '석사과정', '학부연구생': '학부연구생' }, deg: {}, kind: {}, pat: {} };
  function map(m, v) { return m[v] || v; }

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
    return fetch(BASE + encodeURIComponent(tab) + '.csv?v=' + encodeURIComponent(C.dataV || ''), { cache: 'no-cache' }).then(function (r) { if (!r.ok) throw new Error(r.status); return r.text(); });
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
    rows.forEach(function (r) { var v = tx(r, '내용'); if (r['항목'] && v) kv[r['항목']] = v; });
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
    if (tab === 'Home_기본정보' && kv['로고 링크'] && String(kv['로고 링크']).indexOf(C.logoId || '\n') < 0) {   /* a different logo than the one built into the page */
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
      var sec = Math.max(3, +box.getAttribute('data-interval') || 5), idx = 0, timer = null;
      var still = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
      /* 화면 크기에 맞는 크기만 받음 (페이지에 들어 있는 첫 사진의 srcset 과 같은 단계) */
      var need = (window.innerWidth || 1280) * (window.devicePixelRatio || 1);
      var W = [960, 1600, 2400].filter(function (w) { return w >= need; })[0] || 2400;
      function key(r) { return driveId(r['사진 링크']) || String(r['사진 링크'] || '').trim(); }
      var keys = list.map(key), slides = [];
      var first = box.querySelector('img[data-id]');
      function next() {
        var j = idx;
        do { j = (j + 1) % slides.length; } while (!slides[j] && j !== idx);
        if (j === idx || !slides[j]) return;
        slides[idx].classList.remove('on'); slides[j].classList.add('on'); idx = j;
      }
      function start() { if (!timer && !still && slides.filter(Boolean).length > 1) timer = setInterval(next, sec * 1000); }
      function stop() { clearInterval(timer); timer = null; }
      function ready(im, cb) {
        if (im.complete && im.naturalWidth) cb(); else { im.addEventListener('load', cb, { once: true }); im.addEventListener('error', cb, { once: true }); }
      }
      function load(i, cb) {
        var id = driveId(list[i]['사진 링크']);
        var im = new Image(); im.alt = ''; im.decoding = 'async'; im.setAttribute('data-id', keys[i]);
        im.onload = function () { box.appendChild(im); slides[i] = im; start(); cb(im); };
        im.onerror = function () { cb(null); };
        im.src = id ? 'https://lh3.googleusercontent.com/d/' + id + '=w' + W : img(list[i]['사진 링크'], W);
      }
      /* 나머지 사진은 하나씩 차례로 (첫 사진과 대역폭을 다투지 않게) */
      function rest(i) {
        if (i >= list.length) return;
        for (var j = 0; j < i; j++) {
          if (keys[j] === keys[i] && slides[j]) {
            var c = slides[j].cloneNode(); c.classList.remove('on'); box.appendChild(c); slides[i] = c; start(); rest(i + 1); return;
          }
        }
        load(i, function () { rest(i + 1); });
      }
      if (first && first.getAttribute('data-id') === keys[0]) {
        slides[0] = first; idx = 0;
        ready(first, function () { rest(1); });
      } else {
        load(0, function (im) {
          if (im) {
            requestAnimationFrame(function () { im.classList.add('on'); });
            if (first) { first.classList.remove('on'); setTimeout(function () { if (first.parentNode) first.parentNode.removeChild(first); }, 1800); }
          }
          rest(1);
        });
      }
      document.addEventListener('visibilitychange', function () { if (document.hidden) stop(); else start(); });
    });
  }
  function renderVision(rows) {
    fill('[data-live="vision"]', order(rows.filter(shown)).map(function (r) {
      return '<li><span class="chk" aria-hidden="true"></span><div><p class="v">' + (r['구분'] ? '<b>' + esc(r['구분']) + ':</b> ' : '') + esc(tx(r, '시작')) +
        (tx(r, '목표') ? ' <span class="to">' + esc(tx(r, '목표')) + '</span>' : '') + '</p>' + (tx(r, '설명') ? '<p>' + esc(tx(r, '설명')) + '</p>' : '') + '</div></li>';
    }).join(''));
  }

  /* ---------- Research ---------- */
  function renderAreas(rows) {
    var list = order(rows.filter(function (r) { return shown(r) && r['제목']; })); if (!list.length) return;
    fill('[data-live="areas"]', list.map(function (r) {
      var u = img(r['그림 링크'], 1400), tags = String(r['키워드'] || '').split(/[,·\n]/).map(function (t) { return t.trim(); }).filter(Boolean);
      return '<article class="card area">' + (u ? '<figure class="fig"><img src="' + esc(u) + '" alt="' + esc(tx(r, '제목')) + '" loading="lazy"></figure>' : '') +
        '<h3>' + esc(tx(r, '제목')) + '</h3>' + (!EN && r['영문 제목'] ? '<p class="en">' + esc(r['영문 제목']) + '</p>' : '') + (tx(r, '설명') ? '<p>' + lines(tx(r, '설명')) + '</p>' : '') +
        (tags.length ? '<p class="kw-h">Research keywords</p><ul class="tags">' + tags.map(function (t) { return '<li>' + esc(t) + '</li>'; }).join('') + '</ul>' : '') + '</article>';
    }).join(''));
  }
  function renderApps(rows) {
    fill('[data-live="apps"]', order(rows.filter(function (r) { return shown(r) && r['내용']; })).map(function (r) {
      return '<li><span class="chk" aria-hidden="true"></span><div><p class="v">' + esc(tx(r, '내용')) + '</p></div></li>';
    }).join(''));
  }
  function renderFigs(rows) {
    fill('[data-live="research-figs"]', order(rows.filter(function (r) { return shown(r) && img(r['사진 링크']); })).map(function (r) {
      var u = img(r['사진 링크'], 1600);
      return '<button type="button" class="zoom" data-zoom="' + esc(u) + '" data-cap="' + esc(r['제목']) + '"><img src="' + esc(u) + '" alt="' + esc(r['제목']) + '" loading="lazy"></button>';
    }).join(''));
  }
  function renderProjects(rows) {
    fill('[data-live="projects"]', rows.filter(function (r) { return shown(r) && r['과제명']; }).map(function (r) {
      return '<tr><td class="nowrap">' + esc(yrs(r['기간'])) + '</td><td>' + esc(tx(r, '과제명')) + '</td><td>' + esc(tx(r, '지원기관')) + '</td></tr>';
    }).join(''));
  }
  function timeline(rows, dateCol, textCol) {
    return rows.filter(function (r) { return shown(r) && r[textCol]; }).map(function (r) {
      return '<li><span class="date">' + esc(yrs(r[dateCol])) + '</span><span>' + esc(tx(r, textCol)) + '</span></li>';
    }).join('');
  }

  /* ---------- Achievements ---------- */
  var COUNTS = {}, OVERRIDE = {}, PUBS = [];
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
  function drawPubs() {
    var list = PUBS.slice().sort(function (a, b) { return ((ORDER[a['구분']] || 0) - (ORDER[b['구분']] || 0)) || (year(b['연도']) - year(a['연도'])); });
    Object.keys(ORDER).forEach(function (k) { COUNTS[k] = list.filter(function (r) { return r['구분'] === k; }).length; });
    setStats();
    each('[data-live="pubs"]', function (el) {
      var cur = document.querySelector('.tab[data-filter][aria-pressed="true"]'), f = cur ? cur.getAttribute('data-filter') : 'all';
      el.innerHTML = list.map(function (r) {
        var meta = [r['학술지·학회'], r['권'] ? 'Vol. ' + r['권'] : '', r['페이지'] ? 'pp. ' + r['페이지'] : '', r['색인']].filter(Boolean).join(', ');
        var t = esc(r['제목']), link = safeUrl(r['링크']);
        if (link) t = '<a href="' + esc(link) + '" target="_blank" rel="noopener">' + t + '</a>';
        return '<li data-kind="' + esc(r['구분']) + '"' + (f !== 'all' && r['구분'] !== f ? ' hidden' : '') + '><span class="kind">' + esc(map(W.kind, r['구분'])) + '</span>' +
          '<span class="t">' + t + '</span><span class="meta"><span class="yr">' + esc(r['연도']) + '</span> · ' + esc(r['저자']) + (meta ? ' · ' + esc(meta) : '') + '</span></li>';
      }).join('') || '<li class="none">' + W.none_pubs + '</li>';
    });
  }
  function renderPatents(rows) {
    var list = rows.filter(function (r) { return shown(r) && r['명칭']; });
    COUNTS['특허'] = list.length; setStats();
    fill('[data-live="patents"]', list.map(function (r) {
      return '<li><span class="kind">' + esc(map(W.pat, r['구분'] || (EN ? 'Patent' : '특허'))) + '</span><span class="t">' + esc(tx(r, '명칭')) + '</span>' +
        '<span class="meta"><span class="yr">' + esc(r['등록·출원일']) + '</span> · ' + esc(r['발명자']) + (r['번호'] ? ' · ' + esc(r['번호']) : '') + '</span></li>';
    }).join('') || '<li class="none">' + W.none_pat + '</li>');
  }

  /* ---------- Team ---------- */
  function renderMembers(rows) {
    var html = Object.keys(W.groups).map(function (g) {
      var ms = rows.filter(function (r) { return r['구분'] === g && r['이름'] && shown(r); }); if (!ms.length) return '';
      return '<h3 class="mini">' + W.groups[g] + '</h3><ul class="people">' + ms.map(function (r) {
        var u = img(r['사진 링크'], 500);
        var proj = tx(r, '주요 프로젝트');
        return '<li class="card person"><span class="avatar">' + (u ? '<img src="' + esc(u) + '" alt="" loading="lazy">' : esc(r['이름'].charAt(0))) + '</span><div><b>' + esc(r['이름']) + '</b>' +
          '<span>' + esc(tx(r, '연구 분야')) + '</span><span class="muted">' + esc(yrs(r['입학·졸업 연도'])) + '</span>' +
          (proj ? '<p class="proj">' + esc(proj) + '</p>' : '') + '</div></li>';
      }).join('') + '</ul>';
    }).join('');
    if (html) fill('[data-live="members"]', html);
    var al = rows.filter(function (r) { return /졸업/.test(r['구분']) && r['이름'] && shown(r); });
    if (al.length) fill('[data-live="alumni"]', al.map(function (r) {
      var u = img(r['사진 링크'], 200);
      return '<tr><td>' + esc(map(W.deg, r['구분'])) + '</td><td><span class="who"><span class="avatar sm">' + (u ? '<img src="' + esc(u) + '" alt="" loading="lazy">' : esc(r['이름'].charAt(0))) + '</span>' + esc(r['이름']) + '</span></td><td>' + esc(yrs(r['입학·졸업 연도'])) + '</td><td>' + esc(tx(r, '연구 분야')) + '</td><td>' + esc(tx(r, '진로')) + '</td></tr>';
    }).join(''));
  }

  /* ---------- News ---------- */
  function renderNews(rows) {
    var list = rows.filter(function (r) { return yes(r['게시']) && r['제목']; }).sort(function (a, b) { return dkey(b['날짜']) - dkey(a['날짜']); });
    each('[data-live="news"]', function (el) {
      var lim = +el.getAttribute('data-limit') || 0, l = lim ? list.slice(0, lim) : list;
      el.innerHTML = l.length ? l.map(function (r) {
        var u = img(r['사진 링크'], 400), link = safeUrl(r['관련 링크']), t = esc(tx(r, '제목'));
        if (link) t = '<a href="' + esc(link) + '" target="_blank" rel="noopener">' + t + '</a>';
        return '<li class="card news-card">' + (u ? '<img class="thumb" src="' + esc(u) + '" alt="" loading="lazy">' : '<span class="thumb ph" aria-hidden="true"></span>') +
          '<div><span class="date">' + esc(r['날짜']) + '</span><h3>' + t + '</h3>' + (tx(r, '요약') ? '<p>' + esc(tx(r, '요약')) + '</p>' : '') + '</div></li>';
      }).join('') : '<li class="none">' + W.none_news + '</li>';
    });
  }
  function renderAlbum(rows) {
    var list = rows.filter(function (r) { return yes(r['게시']) && img(r['사진 링크']); }).sort(function (a, b) { return dkey(b['날짜']) - dkey(a['날짜']); });
    fill('[data-live="album"]', list.length ? list.map(function (r) {
      var big = img(r['사진 링크'], 2000), small = img(r['사진 링크'], 600);
      return '<li><button type="button" class="zoom" data-zoom="' + esc(big) + '" data-cap="' + esc(tx(r, '제목')) + '"><img src="' + esc(small) + '" alt="' + esc(tx(r, '제목')) + '" loading="lazy">' +
        '<span>' + esc(tx(r, '제목')) + '</span><small>' + esc(r['날짜']) + '</small></button></li>';
    }).join('') : '<li class="none">' + W.none_album + '</li>');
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
  run('News_소식', ['게시', '날짜', '제목'], renderNews, '[data-live="news"]');
  run('News_앨범', ['게시', '사진 링크'], renderAlbum, '[data-live="album"]');
})();
