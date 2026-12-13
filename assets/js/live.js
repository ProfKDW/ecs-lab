/* ECSL: lists and images from the shared Google Sheet.
   Tabs: 소식, 논문, 특허, 연구과제, 수상·기술이전, 구성원, 앨범, 이미지.
   If a tab cannot be read, the content already in the page stays. */
(function () {
  'use strict';
  var C = window.ECSL || {};
  if (!C.sheetId || !window.fetch) return;
  var BASE = 'https://docs.google.com/spreadsheets/d/' + encodeURIComponent(C.sheetId) + '/gviz/tq?tqx=out:csv&headers=1&sheet=';

  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function yes(v) { return /^(y|yes|true|o|1|예|게시|v|✓|✔)$/i.test(String(v || '').trim()); }
  function safeUrl(u) { u = String(u || '').trim(); return /^https?:\/\//i.test(u) ? u : ''; }
  function driveId(u) { var m = String(u || '').match(/(?:drive|docs)\.google\.com\/(?:file\/d\/|open\?id=|uc\?(?:export=\w+&)?id=|thumbnail\?id=)([\w-]{20,})/); return m ? m[1] : ''; }
  function img(u, w) {
    var id = driveId(u);
    if (id) return 'https://lh3.googleusercontent.com/d/' + id + '=w' + (w || 1600);
    return safeUrl(u);
  }
  function each(sel, fn) { Array.prototype.forEach.call(document.querySelectorAll(sel), fn); }
  function year(s) { var m = String(s || '').match(/(19|20)\d\d/); return m ? +m[0] : 0; }
  function dkey(s) { var m = String(s || '').match(/(\d{4})\D*(\d{1,2})?\D*(\d{1,2})?/); return m ? (+m[1]) * 10000 + (+(m[2] || 0)) * 100 + (+(m[3] || 0)) : 0; }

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
  function load(tab, need) {
    return fetch(BASE + encodeURIComponent(tab), { cache: 'no-store' })
      .then(function (r) { if (!r.ok) throw new Error(r.status); return r.text(); })
      .then(function (t) {
        var rows = parseCSV(t); if (!rows.length) throw new Error('empty');
        var head = rows[0].map(function (h) { return h.trim(); });
        need.forEach(function (n) { if (head.indexOf(n) < 0) throw new Error('wrong tab'); });
        return rows.slice(1).map(function (c) { var o = {}; head.forEach(function (h, i) { o[h] = (c[i] || '').trim(); }); return o; })
          .filter(function (o) { return Object.keys(o).some(function (k) { return k !== '안내' && o[k]; }); });
      });
  }
  function run(tab, need, fn, sel) {
    if (sel && !document.querySelector(sel)) return;
    load(tab, need).then(fn).catch(function (e) { if (window.console) console.info('[ECSL] ' + tab + ': page content kept (' + e.message + ')'); });
  }

  /* ---------- 이미지 (site images) ---------- */
  var IMG = {};
  function renderImages(rows) {
    rows.forEach(function (r) { var u = img(r['사진 링크'], 2000); if (u && r['이름'] && !IMG[r['이름']]) IMG[r['이름']] = u; });
    each('[data-live-img]', function (el) {
      var u = IMG[el.getAttribute('data-live-img')]; if (!u) return;
      var probe = new Image();
      probe.onload = function () { el.style.setProperty('--img', 'url("' + u + '")'); el.classList.add('has-img'); };
      probe.src = u;
    });
    each('[data-live="research-figs"]', function (el) {
      var figs = rows.filter(function (r) { return r['구분'] === '연구분야' && img(r['사진 링크']); });
      el.innerHTML = figs.map(function (r) {
        var u = img(r['사진 링크'], 1600);
        return '<a href="' + esc(u) + '" target="_blank" rel="noopener"><img src="' + esc(u) + '" alt="' + esc(r['이름']) + '" loading="lazy"></a>';
      }).join('');
    });
  }

  /* ---------- 메인사진 (home background photos: approved rows in 순서 order, cross-fading) ---------- */
  function renderHeroPhotos(rows) {
    var list = rows.filter(function (x) { return yes(x['게시']) && img(x['사진 링크']); })
      .sort(function (a, b) { return (+a['순서'] || 999) - (+b['순서'] || 999); });
    each('[data-live="hero-photos"]', function (box) {
      if (!list.length) return;
      var sec = Math.max(3, +box.getAttribute('data-interval') || 5), shown = [], idx = 0, timer = null;
      var still = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
      function next() {
        if (shown.length < 2) return;
        shown[idx].classList.remove('on'); idx = (idx + 1) % shown.length; shown[idx].classList.add('on');
      }
      function start() { if (!timer && !still && shown.length > 1) timer = setInterval(next, sec * 1000); }
      function stop() { clearInterval(timer); timer = null; }
      list.forEach(function (r) {
        var im = new Image(); im.alt = ''; im.decoding = 'async';
        im.onload = function () {
          box.appendChild(im); shown.push(im);
          if (shown.length === 1) { requestAnimationFrame(function () { im.classList.add('on'); }); if (box.parentNode) box.parentNode.classList.add('has-photos'); }
          start();
        };
        im.src = img(r['사진 링크'], 2400);
      });
      document.addEventListener('visibilitychange', function () { if (document.hidden) stop(); else start(); });
    });
  }

  /* ---------- 소식 (news) ---------- */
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

  /* ---------- 논문 (publications) ---------- */
  var COUNTS = {};
  function setStats() {
    each('[data-live="stats"]', function (el) {
      var v = [COUNTS['국제저널'], COUNTS['국제학회'], (COUNTS['국내저널'] || 0) + (COUNTS['국내학회'] || 0), COUNTS['특허']];
      Array.prototype.forEach.call(el.querySelectorAll('b'), function (b, i) { if (v[i] != null && !isNaN(v[i])) b.textContent = v[i]; });
    });
  }
  var PUBS = [], SCHOLAR = [];
  var ORDER = { '국제저널': 0, '국제학회': 1, '국내저널': 2, '국내학회': 3 };
  function norm(t) { return String(t || '').toLowerCase().replace(/[^0-9a-z\uac00-\ud7a3]+/g, ''); }
  function drawPubs() {
    var seen = {};
    PUBS.forEach(function (r) { seen[norm(r['제목'])] = 1; });
    var extra = SCHOLAR.filter(function (r) { var k = norm(r['제목']); if (!k || seen[k]) return false; seen[k] = 1; return true; });
    var list = PUBS.concat(extra).sort(function (a, b) { return (ORDER[a['구분']] - ORDER[b['구분']]) || (year(b['연도']) - year(a['연도'])); });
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
  function renderPubs(rows) {
    PUBS = rows.filter(function (r) { return r['제목']; });
    drawPubs();
  }
  /* Scholar tab: columns filled by IMPORTXML from the Google Scholar profile.
     제목/연도/인용/링크 have one row per paper; 저자·학술지 has two rows per paper (authors, then venue). */
  function guessKind(venue, title) {
    var ko = /[\uac00-\ud7a3]/.test(venue + title);
    var conf = /conference|proceeding|symposium|congress|workshop|meeting|intermag|ecce|icems|icem|compumag|cefc|mmm|학술대회|추계|춘계|하계|학회/i.test(venue);
    if (/journal|transactions|letters|access|energies|논문지|magazine/i.test(venue) && !/proceeding/i.test(venue)) conf = false;
    return (ko ? '국내' : '국제') + (conf ? '학회' : '저널');
  }
  function renderScholar(text) {
    var rows = parseCSV(text); if (rows.length < 2) return;
    var col = function (i) { return rows.slice(1).map(function (r) { return (r[i] || '').trim(); }); };
    var T = col(0), AV = col(1), Y = col(2), CI = col(3), L = col(4), out = [];
    for (var i = 0; i < T.length; i++) {
      if (!T[i] || /^#|^loading/i.test(T[i])) continue;
      var venue = (AV[2 * i + 1] || '').replace(/,?\s*(19|20)\d\d\s*$/, '').trim();
      var link = L[i] ? (/^https?:/.test(L[i]) ? L[i] : 'https://scholar.google.com' + L[i]) : '';
      out.push({ '구분': guessKind(venue, T[i]), '연도': Y[i] || '', '저자': AV[2 * i] || '', '제목': T[i], '학술지·학회': venue, '링크': link, _scholar: true });
    }
    if (!out.length) return;
    SCHOLAR = out; drawPubs();
  }

  function renderPatents(rows) {
    var list = rows.filter(function (r) { return r['명칭']; });
    COUNTS['특허'] = list.length; setStats();
    each('[data-live="patents"]', function (el) {
      el.innerHTML = list.map(function (r) {
        return '<li><span class="kind">' + esc(r['구분'] || '특허') + '</span><span class="t">' + esc(r['명칭']) + '</span>' +
          '<span class="meta"><span class="yr">' + esc(r['등록·출원일']) + '</span> · ' + esc(r['발명자']) + (r['번호'] ? ' · ' + esc(r['번호']) : '') + '</span></li>';
      }).join('') || '<li class="none">등록된 특허가 없습니다.</li>';
    });
  }

  /* ---------- 연구과제, 수상·기술이전 ---------- */
  function renderProjects(rows) {
    var list = rows.filter(function (r) { return r['과제명']; }); if (!list.length) return;
    each('[data-live="projects"]', function (el) {
      el.innerHTML = list.map(function (r) { return '<tr><td class="nowrap">' + esc(r['기간']) + '</td><td>' + esc(r['과제명']) + '</td><td>' + esc(r['지원기관']) + '</td></tr>'; }).join('');
    });
  }
  function renderAwards(rows) {
    each('[data-live="awards"]', function (el) {
      var k = el.getAttribute('data-kind'), list = rows.filter(function (r) { return r['구분'] === k && r['내용']; });
      if (list.length) el.innerHTML = list.map(function (r) { return '<li><span class="date">' + esc(r['날짜']) + '</span><span>' + esc(r['내용']) + '</span></li>'; }).join('');
    });
  }

  /* ---------- 구성원 (members and alumni) ---------- */
  function renderMembers(rows) {
    var groups = ['박사과정', '석사과정', '학부연구생'];
    each('[data-live="members"]', function (el) {
      var html = groups.map(function (g) {
        var ms = rows.filter(function (r) { return r['구분'] === g && r['이름']; }); if (!ms.length) return '';
        return '<h3 class="mini">' + g + '</h3><ul class="people">' + ms.map(function (r) {
          var u = img(r['사진 링크'], 300);
          return '<li class="card person"><span class="avatar">' + (u ? '<img src="' + esc(u) + '" alt="" loading="lazy">' : esc(r['이름'].charAt(0))) + '</span><div><b>' + esc(r['이름']) + '</b>' +
            '<span>' + esc(r['연구 분야']) + '</span><span class="muted">' + esc(r['입학·졸업 연도']) + '</span></div></li>';
        }).join('') + '</ul>';
      }).join('');
      if (html) el.innerHTML = html;
    });
    each('[data-live="alumni"]', function (el) {
      var al = rows.filter(function (r) { return /졸업/.test(r['구분']) && r['이름']; });
      if (al.length) el.innerHTML = al.map(function (r) {
        return '<tr><td>' + esc(r['구분']) + '</td><td>' + esc(r['이름']) + '</td><td>' + esc(r['입학·졸업 연도']) + '</td><td>' + esc(r['연구 분야']) + '</td><td>' + esc(r['진로']) + '</td></tr>';
      }).join('');
    });
  }

  /* ---------- 앨범 (album) ---------- */
  function renderAlbum(rows) {
    var list = rows.filter(function (r) { return yes(r['게시']) && img(r['사진 링크']); }).sort(function (a, b) { return dkey(b['날짜']) - dkey(a['날짜']); });
    each('[data-live="album"]', function (el) {
      el.innerHTML = list.length ? list.map(function (r) {
        var big = img(r['사진 링크'], 2000), small = img(r['사진 링크'], 600);
        return '<li><a href="' + esc(big) + '" target="_blank" rel="noopener"><img src="' + esc(small) + '" alt="' + esc(r['제목']) + '" loading="lazy">' +
          '<span>' + esc(r['제목']) + '</span><small>' + esc(r['날짜']) + '</small></a></li>';
      }).join('') : '<li class="none">아직 등록된 사진이 없습니다.</li>';
    });
  }

  run('이미지', ['구분', '이름', '사진 링크'], renderImages, '[data-live-img],[data-live="research-figs"]');
  run('메인사진', ['게시', '사진 링크'], renderHeroPhotos, '[data-live="hero-photos"]');
  run('소식', ['게시', '날짜', '제목'], renderNews, '[data-live="news"]');
  run('논문', ['구분', '연도', '제목'], renderPubs, '[data-live="pubs"],[data-live="stats"]');
  run('특허', ['명칭'], renderPatents, '[data-live="patents"],[data-live="stats"]');
  if (document.querySelector('[data-live="pubs"]')) {
    fetch(BASE + encodeURIComponent('Scholar'), { cache: 'no-store' }).then(function (r) { if (!r.ok) throw new Error(r.status); return r.text(); })
      .then(renderScholar).catch(function (e) { if (window.console) console.info('[ECSL] Scholar: not added (' + e.message + ')'); });
  }
  run('연구과제', ['기간', '과제명'], renderProjects, '[data-live="projects"]');
  run('수상·기술이전', ['구분', '날짜', '내용'], renderAwards, '[data-live="awards"]');
  run('구성원', ['구분', '이름'], renderMembers, '[data-live="members"],[data-live="alumni"]');
  run('앨범', ['게시', '사진 링크'], renderAlbum, '[data-live="album"]');
})();
