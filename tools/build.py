#!/usr/bin/env python3
"""Builds every page of the ECSL website from tools/content.py.   Usage:  python3 tools/build.py"""
import hashlib, html, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from content import *

ROOT = pathlib.Path(__file__).resolve().parent.parent
FB = json.loads((ROOT / 'tools' / 'fallback.json').read_text(encoding='utf-8'))
e = html.escape


def ver(rel):
    p = ROOT / rel
    return hashlib.md5(p.read_bytes()).hexdigest()[:8] if p.exists() else '0'


def tsv(name):
    """Rows of a fallback tab as dicts (same column names as the Google Sheet)."""
    lines = FB.get(name, '').split('\n')
    head = lines[0].split('\t')
    return [dict(zip(head, l.split('\t'))) for l in lines[1:] if l.strip()]


# --------------------------------------------------------------------------- page frame
def logo_html(h=40):
    W, H, x0, y0, x1, y1 = LOGO['crop']
    k = h / (y1 - y0)
    url = f"https://lh3.googleusercontent.com/d/{LOGO['drive_id']}=w1600"
    style = (f"width:{(x1 - x0) * k:.1f}px;height:{h}px;background-image:url('{url}');"
             f"background-size:{W * k:.1f}px {H * k:.1f}px;background-position:-{x0 * k:.1f}px -{y0 * k:.1f}px")
    return f'<span class="logo-crop" role="img" aria-label="ECSL Energy Conversion System Lab" style="{style}"></span>'


def header(active):
    links = ''.join(f'<li><a href="{h}"{" aria-current=\"page\"" if h == active else ""}>{n}</a></li>' for h, n in NAV)
    return f'''<a class="skip" href="#main">본문으로 건너뛰기</a>
<header class="head"><div class="head-in">
  <a class="brand" href="index.html" aria-label="ECSL 홈"><span class="logo-chip">{logo_html()}</span></a>
  <nav class="nav" id="nav" aria-label="주 메뉴"><ul>{links}</ul></nav>
  <a class="join" href="contact.html#join">Join Us</a>
  <button class="menu-btn" type="button" aria-expanded="false" aria-controls="nav" aria-label="메뉴"><span></span><span></span><span></span></button>
</div></header>'''


FOOTER = f'''<footer class="foot"><div class="wrap foot-in">
  <div class="fb"><b>ECSL</b><span>{SITE["full"]}<br>{SITE["univ_en"]}</span></div>
  <div class="fc">
    <p data-kv="Contact_연락처:주소">{SITE["address"]}</p>
    <p>Tel <span data-kv="Contact_연락처:전화">{SITE["phone"]}</span> <span class="sep">·</span> <a href="mailto:{SITE["email"]}" data-kv="Contact_연락처:이메일">{SITE["email"]}</a></p>
    <p class="copy">&copy; 2026 ECSL, Incheon National University. All rights reserved.</p>
  </div>
</div></footer>'''


def page(fn, title, body, toc=None, banner=None):
    t = f'{title} | ECSL 에너지변환시스템연구실' if fn != 'index.html' else 'ECSL 에너지변환시스템연구실 | 인천대학교 전기공학과'
    side = ''
    if toc:
        side = '<aside class="toc" aria-label="이 페이지의 내용"><ul>' + ''.join(f'<li><a href="#{i}">{n}</a></li>' for i, n in toc) + '</ul></aside>'
    top = ''
    if banner:
        top = f'<section class="banner"><div class="wrap"><h1>{banner[0]}</h1><p>{banner[1]}</p></div></section>'
    main = f'<div class="wrap layout{" has-toc" if toc else ""}">{side}<div class="content">{body}</div></div>' if toc is not None else body
    doc = f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<script>document.documentElement.classList.add("js")</script>
<title>{t}</title>
<meta name="description" content="{SITE["ko"]}(ECSL), {SITE["univ"]}. 전기기기 최적 설계와 제어, 다물리 연동 해석, 전기차·로봇 구동 시스템 연구.">
<meta property="og:title" content="{t}">
<meta name="theme-color" content="#FFFFFF">
<link rel="icon" href="assets/img/favicon.svg?v={ver("assets/img/favicon.svg")}" type="image/svg+xml">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<link rel="stylesheet" href="assets/css/style.css?v={ver("assets/css/style.css")}">
</head>
<body class="{"is-home" if fn == "index.html" else "is-inner"}">
{header(fn)}
<main id="main">
{top}{main}
</main>
{FOOTER}
<script src="assets/js/config.js?v={hashlib.md5(SHEET_ID.encode()).hexdigest()[:8]}"></script>
<script src="assets/js/main.js?v={ver("assets/js/main.js")}"></script>
<script src="assets/js/live.js?v={ver("assets/js/live.js")}"></script>
</body>
</html>
'''
    (ROOT / fn).write_text(doc, encoding='utf-8')
    BUILT.append(fn)


BUILT = []


def kv(tab, key, value, tag='span', cls=''):
    """Text that the sheet tab `tab` (rows 항목 / 내용) can replace by the row `key`."""
    c = f' class="{cls}"' if cls else ''
    return f'<{tag}{c} data-kv="{tab}:{key}">{value}</{tag}>'


def slogan_html(text):
    w = text.split(' ')
    if len(w) >= 2:
        w[0] = f'<span class="d">{w[0][0]}</span>{w[0][1:]}'
        w[-1] = f'<span class="c">{w[-1][0]}</span>{w[-1][1:]}'
    return ' '.join(x if x != '&' else '<span class="amp">&amp;</span>' for x in w)


def sec(id_, title, inner, sub=None):
    return f'<section class="sec" id="{id_}"><h2 class="h">{title}</h2>' + (f'<p class="sub">{sub}</p>' if sub else '') + inner + '</section>'


# --------------------------------------------------------------------------- shared list renderers (fallback markup;
# live.js renders the same markup from the sheet)
def news_items(limit=0):
    rows = [dict(날짜=d, 제목=t, 요약=s) for d, t, s in NEWS]
    rows = rows[:limit] if limit else rows
    return ''.join(f'<li class="card news-card"><span class="thumb ph" aria-hidden="true"></span><div><span class="date">{e(r["날짜"])}</span>'
                   f'<h3>{e(r["제목"])}</h3>' + (f'<p>{e(r["요약"])}</p>' if r.get('요약') else '') + '</div></li>' for r in rows)


def projects_rows():
    return ''.join(f'<tr><td class="nowrap">{e(r["기간"])}</td><td>{e(r["과제명"])}</td><td>{e(r["지원기관"])}</td></tr>' for r in tsv('연구과제'))


def awards_items(kind):
    return ''.join(f'<li><span class="date">{e(d)}</span><span>{e(t)}</span></li>' for k, d, t in AWARDS if k == kind)


def members_html():
    rows = tsv('구성원')
    groups = ['박사과정', '석사과정', '학부연구생']
    out = ''
    for g in groups:
        ms = [r for r in rows if r['구분'] == g]
        if not ms:
            continue
        out += f'<h3 class="mini">{g}</h3><ul class="people">' + ''.join(
            f'<li class="card person"><span class="avatar" aria-hidden="true">{e(r["이름"][:1])}</span><div><b>{e(r["이름"])}</b>'
            f'<span>{e(r["연구 분야"])}</span><span class="muted">{e(r["입학·졸업 연도"])}</span></div></li>' for r in ms) + '</ul>'
    return out


def alumni_rows():
    rows = [r for r in tsv('구성원') if '졸업' in r['구분']]
    return ''.join(f'<tr><td>{e(r["구분"])}</td><td>{e(r["이름"])}</td><td>{e(r["입학·졸업 연도"])}</td><td>{e(r["연구 분야"])}</td><td>{e(r["진로"])}</td></tr>' for r in rows)


AREA_FIG = {'design': 1, 'multi': 6, 'fea': 3}   # which research figure (이미지 tab, 연구 그림 N) goes with each area


def area_cards(full=False):
    out = ''
    for a in AREAS:
        out += (f'<article class="card area" id="area-{a["key"]}"><figure class="fig ph"></figure>'
                f'<h3>{a["title"]}</h3><p class="en">{a["en"]}</p><p>{a["text"]}</p>'
                f'<p class="kw-h">Research keywords</p><ul class="tags">' + ''.join(f'<li>{t}</li>' for t in a['tags']) + '</ul></article>')
    return out


# =========================================================================== HOME
vision = ''.join(f'<li><span class="chk" aria-hidden="true"></span><div><p class="v"><b>{k}:</b> {a} <span class="to">{b}</span></p><p>{n}</p></div></li>'
                 for k, a, b, n in VISION)
LEAD = 'ECSL은 전기기기의 설계와 제어로 친환경 모빌리티를 실현합니다.'
page('index.html', 'Home', f'''
<section class="hero" aria-label="ECSL">
  <div class="hero-bg"><div class="hero-slides" data-live="hero-photos" data-interval="5"></div></div>
  <div class="hero-in">
    <p class="logo-txt"><b data-kv="Home_기본정보:연구실 이름">ECSL</b><span data-kv="Home_기본정보:영문 이름">Energy Conversion System Lab</span></p>
    <p class="slogan" data-kv="Home_기본정보:슬로건" data-fmt="slogan">{slogan_html(SITE["slogan"])}</p>
    <p class="tag" data-kv="Home_기본정보:소개 문구">{SITE["tagline"]}</p>
  </div>
  <a class="down" href="#vision"><span class="dia" aria-hidden="true"></span><small>Scroll down</small></a>
</section>
<div class="wrap layout has-toc">
  <aside class="toc" aria-label="이 페이지의 내용"><ul><li><a href="#vision">Lab Vision</a></li><li><a href="#focus">Research Focus</a></li><li><a href="#news">News</a></li></ul></aside>
  <div class="content">
    {sec("vision", "Lab Vision", f'<p class="lead" data-kv="Home_기본정보:비전 문장">{LEAD}</p><ul class="vision" data-live="vision">{vision}</ul><p class="intro" data-kv="Home_기본정보:연구실 소개">{INTRO}</p>')}
    {sec("focus", "Research Focus", f'<div class="focus" data-live="areas">{area_cards()}</div><p class="center"><a class="btn" href="research.html">See research details</a></p>')}
    {sec("news", "News", f'<ul class="news-list" data-live="news" data-limit="3">{news_items(3)}</ul><p class="center"><a class="btn" href="news.html#news">All news</a> <a class="btn" href="news.html#album">Album</a></p>')}
  </div>
</div>''')

# =========================================================================== TEAM
cv = ''.join(f'<li><span class="date">{e(d)}</span><span>{e(t)}</span></li>' for d, t in PROF['cv'])
page('team.html', 'Team', f'''
{sec("professor", "Professor", f"""<div class="card prof"><figure class="prof-ph ph" data-kv-img="Team_교수:사진 링크"></figure><div>
  <h3><span data-kv="Team_교수:이름">{PROF["name"]}</span> <span class="en" data-kv="Team_교수:영문 이름">{PROF["name_en"]}</span></h3><p class="role" data-kv="Team_교수:직위">{PROF["title"]}</p>
  <p class="contact"><a href="mailto:{PROF["email"]}" data-kv="Team_교수:이메일">{PROF["email"]}</a><span class="sep">·</span><span data-kv="Team_교수:전화">{PROF["phone"]}</span></p>
  <h4 class="mini">Career</h4><ul class="timeline" data-live="cv">{cv}</ul>
  <h4 class="mini">Awards</h4><ul class="timeline" data-live="awards">{awards_items("수상")}</ul></div></div>""")}
{sec("members", "Members", f'<div data-live="members">{members_html()}</div>')}
{sec("alumni", "Alumni", f'<div class="tbl-wrap"><table class="tbl"><thead><tr><th>구분</th><th>이름</th><th>졸업</th><th>연구 분야</th><th>진로</th></tr></thead><tbody data-live="alumni">{alumni_rows()}</tbody></table></div>')}
''', toc=[('professor', 'Professor'), ('members', 'Members'), ('alumni', 'Alumni')],
     banner=('Team', '전기기기 설계와 제어를 함께 연구하는 ECSL 구성원을 소개합니다.'))

# =========================================================================== RESEARCH
apps = ''.join(f'<li><span class="chk" aria-hidden="true"></span><div><p class="v">{a}</p></div></li>' for a in APPLICATIONS)
page('research.html', 'Research', f'''
{sec("areas", "Research Areas", f'<div class="focus" data-live="areas">{area_cards(True)}</div><div class="gallery" data-live="research-figs"></div>')}
{sec("applications", "Applications", f'<ul class="vision" data-live="apps">{apps}</ul>')}
{sec("projects", "Projects", f'<p class="sub">국가·지자체 지원 연구과제</p><div class="tbl-wrap"><table class="tbl"><thead><tr><th>기간</th><th>과제명</th><th>지원기관</th></tr></thead><tbody data-live="projects">{projects_rows()}</tbody></table></div>')}
{sec("transfer", "Technology Transfer", f'<ul class="timeline" data-live="transfer">{awards_items("기술이전")}</ul>')}
''', toc=[('areas', 'Research Areas'), ('applications', 'Applications'), ('projects', 'Projects'), ('transfer', 'Technology Transfer')],
     banner=('Research', '전기기기 최적 설계와 제어, 다물리 연동 해석, 전자기장 요소해석 기반 신뢰성 연구'))

# =========================================================================== ACHIEVEMENTS
tabs = ''.join(f'<button type="button" class="tab" data-filter="{k}"{" aria-pressed=\"true\"" if i == 0 else " aria-pressed=\"false\""}>{n}</button>'
               for i, (k, n) in enumerate([('all', '전체'), ('국제저널', 'International Journals'), ('국제학회', 'International Conferences'),
                                           ('국내저널', 'Domestic Journals'), ('국내학회', 'Domestic Conferences')]))
page('achievements.html', 'Achievements', f'''
{sec("summary", "Summary", '<ul class="stats" data-live="stats"><li data-key="국제저널"><b>-</b><span>International Journals</span></li><li data-key="국제학회"><b>-</b><span>International Conferences</span></li><li data-key="국내논문"><b>-</b><span>Domestic Papers</span></li><li data-key="특허"><b>-</b><span>Patents</span></li></ul>')}
{sec("publications", "Publications", f'<div class="tabs" role="group" aria-label="논문 구분">{tabs}</div><ol class="pubs" data-live="pubs"><li class="none">논문 목록을 불러오는 중입니다.</li></ol>')}
{sec("patents", "Patents", '<ul class="pubs" data-live="patents"><li class="none">특허 목록을 불러오는 중입니다.</li></ul>')}
{sec("awards", "Awards", f'<ul class="timeline" data-live="awards">{awards_items("수상")}</ul>')}
''', toc=[('summary', 'Summary'), ('publications', 'Publications'), ('patents', 'Patents'), ('awards', 'Awards')],
     banner=('Achievements', '논문, 특허, 수상 실적'))

# =========================================================================== NEWS
page('news.html', 'News', f'''
{sec("news", "News", f'<ul class="news-list" data-live="news">{news_items()}</ul>')}
{sec("album", "Album", '<ul class="album" data-live="album"><li class="none">앨범 사진을 불러오는 중입니다.</li></ul>')}
''', toc=[('news', 'News'), ('album', 'Album')], banner=('News', '연구실 소식과 활동 사진'))

# =========================================================================== CONTACT
JOIN = ('전기기기 설계와 제어에 관심 있는 학생을 기다립니다.', '석사·박사 과정 진학이나 학부연구생 참여를 원하는 학생은 이메일로 연락해 주세요. 연구 분야와 진학 시기를 함께 적어 주시면 상담 일정을 잡아 드립니다.')
q = 'https://www.google.com/maps?q=' + '인천대학교 송도캠퍼스 9호관'.replace(' ', '+') + '&output=embed'
page('contact.html', 'Contact', f'''
{sec("contact", "Contact", f"""<div class="card contact-card"><dl class="info">
  <dt>주소</dt><dd data-kv="Contact_연락처:주소">{SITE["address"]}</dd><dt>전화</dt><dd data-kv="Contact_연락처:전화">{SITE["phone"]}</dd>
  <dt>이메일</dt><dd><a href="mailto:{SITE["email"]}" data-kv="Contact_연락처:이메일">{SITE["email"]}</a></dd><dt>업무 시간</dt><dd data-kv="Contact_연락처:업무 시간">{SITE["hours"]}</dd></dl></div>
  <div class="map"><iframe title="ECSL 위치 지도" src="{q}" loading="lazy" referrerpolicy="no-referrer-when-downgrade" data-kv-map="Contact_연락처:지도 검색어"></iframe></div>""")}
{sec("join", "Join Us", f'<p class="lead" data-kv="Contact_연락처:참여 안내 제목">{JOIN[0]}</p><p data-kv="Contact_연락처:참여 안내 내용">{JOIN[1]}</p><p><a class="btn" href="mailto:{SITE["email"]}?subject=ECSL%20%EC%97%B0%EA%B5%AC%EC%8B%A4%20%EC%B0%B8%EC%97%AC%20%EB%AC%B8%EC%9D%98">이메일 보내기</a></p>')}
''', toc=[('contact', 'Contact'), ('join', 'Join Us')], banner=('Contact', '찾아오시는 길과 연구실 참여 안내'))

# --------------------------------------------------------------------------- runtime config
cfg = {'sheetId': SHEET_ID, 'logoId': LOGO['drive_id']}
(ROOT / 'assets/js/config.js').write_text('/* generated by tools/build.py: edit SHEET_ID in tools/content.py */\nwindow.ECSL = '
                                          + json.dumps(cfg, ensure_ascii=False) + ';\n', encoding='utf-8')
print('built', len(BUILT), 'pages')
