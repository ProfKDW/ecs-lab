#!/usr/bin/env python3
"""Builds every page of the ECSL website (Korean at the root, English in /en/) from tools/content.py.
Usage:  python3 tools/build.py"""
import hashlib, html, json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from content import *
from en_seed import T as EN_T

ROOT = pathlib.Path(__file__).resolve().parent.parent
FB = json.loads((ROOT / 'tools' / 'fallback.json').read_text(encoding='utf-8'))
e = html.escape
BUILT = []


# version of the site's data files (assets/data/*.csv, written by tools/sync_sheet.py): changes whenever the sheet content does
DATA_V = hashlib.md5(b''.join(f.read_bytes() for f in sorted((ROOT / 'assets/data').glob('*.csv')))).hexdigest()[:8]
IMG_V = hashlib.md5(b''.join(f.name.encode() + str(f.stat().st_size).encode() + hashlib.md5(f.read_bytes()).digest() for f in sorted((ROOT / 'assets/img').glob('*')) if f.is_file())).hexdigest()[:8]

def ver(rel):
    p = ROOT / rel
    return hashlib.md5(p.read_bytes()).hexdigest()[:8] if p.exists() else '0'


def tsv(name):
    """Rows of a fallback tab as dicts (same column names as the Google Sheet)."""
    lines = FB.get(name, '').split('\n')
    head = lines[0].split('\t')
    return [dict(zip(head, l.split('\t'))) for l in lines[1:] if l.strip()]


# --------------------------------------------------------------------------- words that differ per language
L = {
    'ko': dict(skip='본문으로 건너뛰기', home='ECSL 홈', mainnav='주 메뉴', menu='메뉴', toc='이 페이지의 내용',
               site='ECSL 에너지변환시스템연구실', home_title='ECSL 에너지변환시스템연구실 | 인천대학교 전기공학과',
               desc=f'{SITE["ko"]}(ECSL), {SITE["univ"]}. 전기기기 최적 설계와 제어, 다물리 연동 해석, 전기차·로봇 구동 시스템 연구.',
               switch='EN', switch_label='English',
               b_team='전기기기 설계와 제어를 함께 연구하는 ECSL 구성원을 소개합니다.',
               b_research='전기기기 최적 설계와 제어, 다물리 연동 해석, 전자기장 요소해석 기반 신뢰성 연구',
               b_ach='논문, 특허, 수상 실적', b_news='연구실 소식과 활동 사진', b_contact='찾아오시는 길과 연구실 참여 안내',
               alumni_head=('구분', '이름', '졸업', '연구 분야', '진로'), proj_sub='국가·지자체 지원 연구과제',
               proj_head=('기간', '과제명', '지원기관'), all='전체', pubs_aria='논문 구분',
               loading_pubs='논문 목록을 불러오는 중입니다.', loading_pat='특허 목록을 불러오는 중입니다.', loading_album='앨범 사진을 불러오는 중입니다.',
               c_addr='주소', c_tel='전화', c_mail='이메일', c_hours='업무 시간', map='ECSL 위치 지도', mail_btn='이메일 보내기',
               mail_subj='ECSL%20%EC%97%B0%EA%B5%AC%EC%8B%A4%20%EC%B0%B8%EC%97%AC%20%EB%AC%B8%EC%9D%98',
               groups={'박사과정': '박사과정', '석사과정': '석사과정', '학부연구생': '학부연구생'}),
    'en': dict(skip='Skip to content', home='ECSL home', mainnav='Main menu', menu='Menu', toc='On this page',
               site='ECSL Energy Conversion System Lab', home_title='ECSL Energy Conversion System Lab | Incheon National University',
               desc='Energy Conversion System Lab (ECSL), Department of Electrical Engineering, Incheon National University. Optimal design and control of electric machines, multiphysics analysis, EV and robot drive systems.',
               switch='KO', switch_label='한국어',
               b_team='Meet the ECSL members who research the design and control of electric machines.',
               b_research='Optimal design and control of electric machines, multiphysics analysis and FEA-based reliability research',
               b_ach='Publications, patents and awards', b_news='Lab news and photos', b_contact='How to find us and how to join',
               alumni_head=('Degree', 'Name', 'Graduated', 'Research', 'Career'), proj_sub='Government-funded research projects',
               proj_head=('Period', 'Project', 'Funding agency'), all='All', pubs_aria='Publication type',
               loading_pubs='Loading publications…', loading_pat='Loading patents…', loading_album='Loading photos…',
               c_addr='Address', c_tel='Phone', c_mail='Email', c_hours='Office hours', map='Map to ECSL', mail_btn='Send an email',
               mail_subj='ECSL%20inquiry',
               groups={'박사과정': 'Ph.D. Students', '석사과정': 'M.S. Students', '학부연구생': 'Undergraduate Researchers'}),
}
DEG_EN = {'박사 졸업': 'Ph.D.', '석사 졸업': 'M.S.', '학사 졸업': 'B.S.'}


def tr(lang, v):
    """English text for a Korean fallback value (from en_seed), or the value itself."""
    return EN_T.get(v, v) if lang == 'en' else v


def years(lang, v):
    if lang != 'en':
        return v
    v = re.sub(r'(\d{4})\s*입학', r'Since \1', v)
    return re.sub(r'(\d{4})\s*졸업', r'\1', v).replace('현재', 'Present')


# --------------------------------------------------------------------------- page frame
# --------------------------------------------------------------------------- main-page photos (Home_메인사진)
HERO_W = (960, 1600, 2400)


def drive_id(u):
    m = re.search(r'(?:/d/|[?&]id=)([\w-]{20,})', u or '')
    return m.group(1) if m else ''


LOCAL_IMG = re.compile(r'^[\w.-]+\.(jpe?g|png|webp|gif)$', re.I)


def hero_ids():
    """Main-page photos marked 게시=Y, in 순서 order (from the fallback copy of the sheet):
    a file name in assets/img (photos copied from Drive by sync_sheet.py are sheet-<id>.<ext>), or a Drive id."""
    ok = ('y', 'yes', 'true', 'o', '1', '예', '게시', 'v')
    def key(r):
        link = r.get('사진 링크', '').strip()
        return link if LOCAL_IMG.match(link) and (ROOT / 'assets/img' / link).exists() else drive_id(link)
    rows = [r for r in tsv('메인사진') if r.get('게시', '').strip().lower() in ok and key(r)]
    rows.sort(key=lambda r: int(r['순서']) if r.get('순서', '').strip().isdigit() else 999)
    return [key(r) for r in rows]


def lh3(id_, w):
    return f'https://lh3.googleusercontent.com/d/{id_}=w{w}'


def hero_srcset(id_):
    return ', '.join(f'{lh3(id_, w)} {w}w' for w in HERO_W)


def logo_file():
    """The logo copied from Drive into assets/img by sync_sheet.py (sheet-<id>.<ext>), or '' if not there yet."""
    f = sorted((ROOT / 'assets/img').glob(f"sheet-{LOGO['drive_id']}.*"))
    return f[0].name if f else ''


def logo_html(h=40, prefix=''):
    W, H, x0, y0, x1, y1 = LOGO['crop']
    k = h / (y1 - y0)
    lf = logo_file()
    url = f"{prefix}assets/img/{lf}?v={ver('assets/img/' + lf)}" if lf else f"https://lh3.googleusercontent.com/d/{LOGO['drive_id']}=w1600"
    style = (f"width:{(x1 - x0) * k:.1f}px;height:{h}px;background-image:url('{url}');"
             f"background-size:{W * k:.1f}px {H * k:.1f}px;background-position:-{x0 * k:.1f}px -{y0 * k:.1f}px")
    return f'<span class="logo-crop" role="img" aria-label="ECSL Energy Conversion System Lab" style="{style}"></span>'


# connection hint to Google's image host: only while a photo or the logo still comes from Drive
LH3_HINT = '' if (logo_file() and all(LOCAL_IMG.match(h) for h in hero_ids())) else '<link rel="preconnect" href="https://lh3.googleusercontent.com">\n'


def header(lang, active):
    w = L[lang]
    links = ''.join(f'<li><a href="{h}"{" aria-current=\"page\"" if h == active else ""}>{n}</a></li>' for h, n in NAV)
    other = f'en/{active}' if lang == 'ko' else f'../{active}'
    return f'''<a class="skip" href="#main">{w["skip"]}</a>
<header class="head"><div class="head-in">
  <a class="brand" href="index.html" aria-label="{w["home"]}"><span class="logo-chip">{logo_html(prefix="" if lang == "ko" else "../")}</span></a>
  <nav class="nav" id="nav" aria-label="{w["mainnav"]}"><ul>{links}</ul></nav>
  <a class="join" href="contact.html#join">Join Us</a>
  <a class="lang" href="{other}" hreflang="{"en" if lang == "ko" else "ko"}" lang="{"en" if lang == "ko" else "ko"}" title="{w["switch_label"]}">{w["switch"]}</a>
  <button class="menu-btn" type="button" aria-expanded="false" aria-controls="nav" aria-label="{w["menu"]}"><span></span><span></span><span></span></button>
</div></header>'''


def footer(lang):
    addr = SITE['address'] if lang == 'ko' else EN['address']
    return f'''<footer class="foot"><div class="wrap foot-in">
  <div class="fb"><b>ECSL</b><span>{SITE["full"]}<br>{SITE["univ_en"]}</span></div>
  <div class="fc">
    <p data-kv="Contact_연락처:주소">{addr}</p>
    <p>Tel <span data-kv="Contact_연락처:전화">{SITE["phone"]}</span> <span class="sep">·</span> <a href="mailto:{SITE["email"]}" data-kv="Contact_연락처:이메일">{SITE["email"]}</a></p>
    <p class="copy">&copy; 2026 ECSL, Incheon National University. All rights reserved.</p>
    <p class="visits" data-visits hidden>{"방문자 오늘" if lang == "ko" else "Visitors today"} <b data-v="today">0</b><span class="sep">|</span>{"전체" if lang == "ko" else "total"} <b data-v="total">0</b></p>
  </div>
</div></footer>'''


def page(lang, fn, title, body, toc=None, banner=None, head_extra=''):
    w = L[lang]
    P = '' if lang == 'ko' else '../'
    t = f'{title} | {w["site"]}' if fn != 'index.html' else w['home_title']
    side = ''
    if toc:
        side = f'<aside class="toc" aria-label="{w["toc"]}"><ul>' + ''.join(f'<li><a href="#{i}">{n}</a></li>' for i, n in toc) + '</ul></aside>'
    top = f'<section class="banner"><div class="wrap"><h1>{banner[0]}</h1><p>{banner[1]}</p></div></section>' if banner else ''
    main = f'<div class="wrap layout{" has-toc" if toc else ""}">{side}<div class="content">{body}</div></div>' if toc is not None else body
    ko_url, en_url = f'{"" if lang == "ko" else "../"}{fn}', f'{"en/" if lang == "ko" else ""}{fn}'
    doc = f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<script>document.documentElement.classList.add("js")</script>
<title>{t}</title>
<meta name="description" content="{w["desc"]}">
<meta property="og:title" content="{t}">
<meta name="theme-color" content="#FFFFFF">
<link rel="alternate" hreflang="ko" href="{ko_url}">
<link rel="alternate" hreflang="en" href="{en_url}">
{LH3_HINT}{head_extra}<link rel="icon" href="{P}assets/img/favicon.svg?v={ver("assets/img/favicon.svg")}" type="image/svg+xml">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<link rel="stylesheet" href="{P}assets/css/style.css?v={ver("assets/css/style.css")}">
</head>
<body class="{"is-home" if fn == "index.html" else "is-inner"}">
{header(lang, fn)}
<main id="main">
{top}{main}
</main>
{footer(lang)}
<script src="{P}assets/js/config.js?v={DATA_V}{IMG_V}"></script>
<script src="{P}assets/js/main.js?v={ver("assets/js/main.js")}"></script>
<script src="{P}assets/js/live.js?v={ver("assets/js/live.js")}"></script>
<script src="{P}assets/js/visits.js?v={ver("assets/js/visits.js")}" data-site="ecsl" data-endpoint="{VISITS_URL}"></script>
</body>
</html>
'''
    out = ROOT / (fn if lang == 'ko' else f'en/{fn}')
    out.parent.mkdir(exist_ok=True)
    out.write_text(doc, encoding='utf-8')
    BUILT.append(str(out.relative_to(ROOT)))


def slogan_html(text):
    w = text.split(' ')
    if len(w) >= 2:
        w[0] = f'<span class="d">{w[0][0]}</span>{w[0][1:]}'
        w[-1] = f'<span class="c">{w[-1][0]}</span>{w[-1][1:]}'
    return ' '.join(x if x != '&' else '<span class="amp">&amp;</span>' for x in w)


def sec(id_, title, inner, sub=None):
    return f'<section class="sec" id="{id_}"><h2 class="h">{title}</h2>' + (f'<p class="sub">{sub}</p>' if sub else '') + inner + '</section>'


# --------------------------------------------------------------------------- fallback list markup (live.js renders the same from the sheet)
def news_items(lang, limit=0):
    rows = NEWS[:limit] if limit else NEWS
    out = ''
    for d, t, s in rows:
        out += (f'<li class="card news-card"><span class="thumb ph" aria-hidden="true"></span><div><span class="date">{e(d)}</span>'
                f'<h3>{e(tr(lang, t))}</h3>' + (f'<p>{e(tr(lang, s))}</p>' if s else '') + '</div></li>')
    return out


def en(lang, r, col):
    """Sheet value of a column for the page language: the '(영문)' column on English pages if filled, else the Korean text."""
    v = (r.get(col + '(영문)') or '').strip() if lang == 'en' else ''
    return v or tr(lang, r.get(col, ''))


def projects_rows(lang):
    return ''.join(f'<tr><td class="nowrap">{e(years(lang, r["기간"]))}</td><td>{e(en(lang, r, "과제명"))}</td><td>{e(en(lang, r, "지원기관"))}</td></tr>'
                   for r in tsv('연구과제'))


def awards_items(lang, kind):
    return ''.join(f'<li><span class="date">{e(d)}</span><span>{e(tr(lang, t))}</span></li>' for k, d, t in AWARDS if k == kind)


def members_html(lang):
    rows = tsv('구성원')
    out = ''
    for g, label in L[lang]['groups'].items():
        ms = [r for r in rows if r['구분'] == g]
        if ms:
            out += f'<h3 class="mini">{label}</h3><ul class="people">' + ''.join(
                f'<li class="card person"><span class="avatar" aria-hidden="true">{e(r["이름"][:1])}</span><div><b>{e(r["이름"])}</b>'
                f'<span>{e(en(lang, r, "연구 분야"))}</span><span class="muted">{e(years(lang, r["입학·졸업 연도"]))}</span></div></li>' for r in ms) + '</ul>'
    return out


def alumni_rows(lang):
    rows = [r for r in tsv('구성원') if '졸업' in r['구분']]
    deg = (lambda v: DEG_EN.get(v, v)) if lang == 'en' else (lambda v: v)
    return ''.join(f'<tr><td>{e(deg(r["구분"]))}</td><td>{e(r["이름"])}</td><td>{e(years(lang, r["입학·졸업 연도"]))}</td>'
                   f'<td>{e(en(lang, r, "연구 분야"))}</td><td>{e(en(lang, r, "진로"))}</td></tr>' for r in rows)


def area_cards(lang):
    out = ''
    for a in AREAS:
        title, sub = (a['title'], a['en']) if lang == 'ko' else (a['en'], '')
        out += (f'<article class="card area" id="area-{a["key"]}"><figure class="fig ph"></figure>'
                f'<h3>{title}</h3>' + (f'<p class="en">{sub}</p>' if sub else '') + f'<p>{e(tr(lang, a["text"]))}</p>'
                f'<p class="kw-h">Research keywords</p><ul class="tags">' + ''.join(f'<li>{t}</li>' for t in a['tags']) + '</ul></article>')
    return out


# =========================================================================== pages
def build(lang):
    w = L[lang]
    ko = lang == 'ko'

    # ---- HOME
    vis = VISION if ko else EN['vision']
    vision = ''.join(f'<li><span class="chk" aria-hidden="true"></span><div><p class="v"><b>{k}:</b> {a} <span class="to">{b}</span></p><p>{n}</p></div></li>'
                     for k, a, b, n in vis)
    lead = 'ECSL은 전기기기의 설계와 제어로 친환경 모빌리티를 실현합니다.' if ko else EN['lead']
    # 첫 사진은 페이지에 바로 넣어 시트를 읽기 전부터 내려받기 시작 (나머지는 live.js가 하나씩 이어서 불러옴)
    hids = hero_ids()
    first_img = preload = ''
    if hids and LOCAL_IMG.match(hids[0]):      # a photo file in the site (copied from Drive by sync_sheet.py)
        src = f'{"" if ko else "../"}assets/img/{hids[0]}?v={ver("assets/img/" + hids[0])}'
        first_img = f'<img class="on" src="{src}" alt="" fetchpriority="high" decoding="async" data-id="{hids[0]}">'
        preload = f'<link rel="preload" as="image" href="{src}" fetchpriority="high">\n'
    elif hids:
        first_img = (f'<img class="on" src="{lh3(hids[0], 1600)}" srcset="{hero_srcset(hids[0])}" sizes="100vw" alt="" '
                     f'fetchpriority="high" decoding="async" data-id="{hids[0]}">')
        preload = (f'<link rel="preload" as="image" href="{lh3(hids[0], 1600)}" imagesrcset="{hero_srcset(hids[0])}" '
                   f'imagesizes="100vw" fetchpriority="high">\n')
    page(lang, 'index.html', 'Home', f'''
<section class="hero" aria-label="ECSL">
  <div class="hero-bg"><div class="hero-slides" data-live="hero-photos" data-interval="5">{first_img}</div></div>
  <div class="hero-in">
    <p class="logo-txt"><b data-kv="Home_기본정보:연구실 이름">ECSL</b><span data-kv="Home_기본정보:영문 이름">Energy Conversion System Lab</span></p>
    <p class="slogan" data-kv="Home_기본정보:슬로건" data-fmt="slogan">{slogan_html(SITE["slogan"])}</p>
    <p class="tag" data-kv="Home_기본정보:소개 문구">{SITE["tagline"] if ko else EN["tagline"]}</p>
  </div>
  <a class="down" href="#vision"><span class="dia" aria-hidden="true"></span><small>Scroll down</small></a>
</section>
<div class="wrap layout has-toc">
  <aside class="toc" aria-label="{w["toc"]}"><ul><li><a href="#vision">Lab Vision</a></li><li><a href="#focus">Research Focus</a></li><li><a href="#news">News</a></li></ul></aside>
  <div class="content">
    {sec("vision", "Lab Vision", f'<p class="lead" data-kv="Home_기본정보:비전 문장">{lead}</p><ul class="vision" data-live="vision">{vision}</ul><p class="intro" data-kv="Home_기본정보:연구실 소개">{INTRO if ko else EN["intro"]}</p>')}
    {sec("focus", "Research Focus", f'<div class="focus" data-live="areas">{area_cards(lang)}</div><p class="center"><a class="btn" href="research.html">See research details</a></p>')}
    {sec("news", "News", f'<ul class="news-list" data-live="news" data-limit="3">{news_items(lang, 3)}</ul><p class="center"><a class="btn" href="news.html#news">All news</a> <a class="btn" href="news.html#album">Album</a></p>')}
  </div>
</div>''', head_extra=preload)

    # ---- TEAM
    cv = ''.join(f'<li><span class="date">{e(years(lang, d))}</span><span>{e(tr(lang, t))}</span></li>' for d, t in PROF['cv'])
    name = f'<span data-kv="Team_교수:이름">{PROF["name"]}</span> <span class="en" data-kv="Team_교수:영문 이름">{PROF["name_en"]}</span>' if ko \
        else f'<span data-kv="Team_교수:이름">{PROF["name_en"]}</span>'
    page(lang, 'team.html', 'Team', f'''
{sec("professor", "Professor", f"""<div class="card prof"><figure class="prof-ph has-img" data-kv-img="Team_교수:사진 링크" style="--img:url('{"" if ko else "../"}assets/img/{PROF["photo"]}?v={ver("assets/img/" + PROF["photo"])}')"></figure><div>
  <h3>{name}</h3><p class="role" data-kv="Team_교수:직위">{PROF["title"] if ko else EN["prof_title"]}</p>
  <p class="contact"><a href="mailto:{PROF["email"]}" data-kv="Team_교수:이메일">{PROF["email"]}</a><span class="sep">·</span><span data-kv="Team_교수:전화">{PROF["phone"]}</span></p>
  <h4 class="mini">Career</h4><ul class="timeline" data-live="cv">{cv}</ul>
  <h4 class="mini">Awards</h4><ul class="timeline" data-live="awards">{awards_items(lang, "수상")}</ul></div></div>""")}
{sec("members", "Members", f'<div data-live="members">{members_html(lang)}</div>')}
{sec("alumni", "Alumni", '<div class="tbl-wrap"><table class="tbl"><thead><tr>' + ''.join(f'<th>{h}</th>' for h in w["alumni_head"]) + f'</tr></thead><tbody data-live="alumni">{alumni_rows(lang)}</tbody></table></div>')}
''', toc=[('professor', 'Professor'), ('members', 'Members'), ('alumni', 'Alumni')], banner=('Team', w['b_team']))

    # ---- RESEARCH
    apps = ''.join(f'<li><span class="chk" aria-hidden="true"></span><div><p class="v">{e(tr(lang, a))}</p></div></li>' for a in APPLICATIONS)
    ph = w['proj_head']
    page(lang, 'research.html', 'Research', f'''
{sec("areas", "Research Areas", f'<div class="focus" data-live="areas">{area_cards(lang)}</div><div class="gallery" data-live="research-figs"></div>')}
{sec("applications", "Applications", f'<ul class="vision" data-live="apps">{apps}</ul>')}
{sec("projects", "Projects", f'<p class="sub">{w["proj_sub"]}</p><div class="tbl-wrap"><table class="tbl"><thead><tr><th>{ph[0]}</th><th>{ph[1]}</th><th>{ph[2]}</th></tr></thead><tbody data-live="projects">{projects_rows(lang)}</tbody></table></div>')}
{sec("transfer", "Technology Transfer", f'<ul class="timeline" data-live="transfer">{awards_items(lang, "기술이전")}</ul>')}
''', toc=[('areas', 'Research Areas'), ('applications', 'Applications'), ('projects', 'Projects'), ('transfer', 'Technology Transfer')],
         banner=('Research', w['b_research']))

    # ---- ACHIEVEMENTS
    tabs = ''.join(f'<button type="button" class="tab" data-filter="{k}" aria-pressed="{"true" if i == 0 else "false"}">{n}</button>'
                   for i, (k, n) in enumerate([('all', w['all']), ('국제저널', 'International Journals'), ('국제학회', 'International Conferences'),
                                               ('국내저널', 'Domestic Journals'), ('국내학회', 'Domestic Conferences')]))
    page(lang, 'achievements.html', 'Achievements', f'''
{sec("summary", "Summary", '<ul class="stats" data-live="stats"><li data-key="국제저널"><b>-</b><span>International Journals</span></li><li data-key="국제학회"><b>-</b><span>International Conferences</span></li><li data-key="국내논문"><b>-</b><span>Domestic Papers</span></li><li data-key="특허"><b>-</b><span>Patents</span></li></ul>')}
{sec("publications", "Publications", f'<div class="tabs" role="group" aria-label="{w["pubs_aria"]}">{tabs}</div><ol class="pubs" data-live="pubs"><li class="none">{w["loading_pubs"]}</li></ol>')}
{sec("patents", "Patents", f'<ul class="pubs" data-live="patents"><li class="none">{w["loading_pat"]}</li></ul>')}
{sec("awards", "Awards", f'<ul class="timeline" data-live="awards">{awards_items(lang, "수상")}</ul>')}
''', toc=[('summary', 'Summary'), ('publications', 'Publications'), ('patents', 'Patents'), ('awards', 'Awards')], banner=('Achievements', w['b_ach']))

    # ---- NEWS
    page(lang, 'news.html', 'News', f'''
{sec("news", "News", f'<ul class="news-list" data-live="news">{news_items(lang)}</ul>')}
{sec("album", "Album", f'<ul class="album" data-live="album"><li class="none">{w["loading_album"]}</li></ul>')}
''', toc=[('news', 'News'), ('album', 'Album')], banner=('News', w['b_news']))

    # ---- CONTACT
    join = (('전기기기 설계와 제어에 관심 있는 학생을 기다립니다.',
             '석사·박사 과정 진학이나 학부연구생 참여를 원하는 학생은 이메일로 연락해 주세요. 연구 분야와 진학 시기를 함께 적어 주시면 상담 일정을 잡아 드립니다.')
            if ko else EN['join'])
    q = 'https://www.google.com/maps?q=' + '인천대학교 송도캠퍼스 9호관'.replace(' ', '+') + '&output=embed'
    page(lang, 'contact.html', 'Contact', f'''
{sec("contact", "Contact", f"""<div class="card contact-card"><dl class="info">
  <dt>{w["c_addr"]}</dt><dd data-kv="Contact_연락처:주소">{SITE["address"] if ko else EN["address"]}</dd><dt>{w["c_tel"]}</dt><dd data-kv="Contact_연락처:전화">{SITE["phone"]}</dd>
  <dt>{w["c_mail"]}</dt><dd><a href="mailto:{SITE["email"]}" data-kv="Contact_연락처:이메일">{SITE["email"]}</a></dd><dt>{w["c_hours"]}</dt><dd data-kv="Contact_연락처:업무 시간">{SITE["hours"] if ko else EN["hours"]}</dd></dl></div>
  <div class="map"><iframe title="{w["map"]}" src="{q}" loading="lazy" referrerpolicy="no-referrer-when-downgrade" data-kv-map="Contact_연락처:지도 검색어"></iframe></div>""")}
{sec("join", "Join Us", f'<p class="lead" data-kv="Contact_연락처:참여 안내 제목">{join[0]}</p><p data-kv="Contact_연락처:참여 안내 내용">{join[1]}</p><p><a class="btn" href="mailto:{SITE["email"]}?subject={w["mail_subj"]}">{w["mail_btn"]}</a></p>')}
''', toc=[('contact', 'Contact'), ('join', 'Join Us')], banner=('Contact', w['b_contact']))


build('ko')
build('en')

# --------------------------------------------------------------------------- runtime config
cfg = {'dataV': DATA_V, 'imgV': IMG_V, 'logoId': LOGO['drive_id']}
(ROOT / 'assets/js/config.js').write_text('/* generated by tools/build.py */\nwindow.ECSL = '
                                          + json.dumps(cfg, ensure_ascii=False) + ';\n', encoding='utf-8')
print('built', len(BUILT), 'pages')
