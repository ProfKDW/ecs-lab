#!/usr/bin/env python3
"""구글 시트를 읽어 홈페이지가 쓰는 자료로 옮깁니다. 방문자의 브라우저는 구글 시트에 접속하지 않고 이 자료만 읽습니다.
 1) 모든 탭 → assets/data/<탭 이름>.csv  (게시 N인 줄, 안내·작성자 칸은 빼고 저장)
 2) build.py가 쓰는 탭(메인사진·연구과제·구성원) → tools/fallback.json
시트 주소는 저장소에 적지 않고 환경 변수 SHEET_ID로 받습니다 (GitHub 저장소 Settings > Secrets and variables > Actions의 SHEET_ID).
드라이브 사진 링크는 사진을 내려받아 assets/img/sheet-….로 옮기고 파일 이름으로 바꿉니다 (tools/drive_images.py).
GitHub Actions(.github/workflows/refresh.yml)가 매시간 실행하고, 그 뒤 build.py로 페이지를 다시 만듭니다.
시트를 읽지 못하거나 열 이름이 맞지 않는 탭은 기존 내용을 그대로 둡니다.
Usage:  python3 tools/sync_sheet.py"""
import csv, io, json, os, pathlib, re, sys, urllib.parse, urllib.request
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from content import SHEET_ID
import drive_images as DI
ID_SOURCE = 'secret' if os.environ.get('SHEET_ID', '').strip() else 'file'
SHEET_ID = os.environ.get('SHEET_ID', '').strip() or SHEET_ID

LOCAL = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[1] == '--local' else None
ROOT = pathlib.Path(__file__).resolve().parent.parent
FB_PATH = ROOT / 'tools' / 'fallback.json'
DATA = ROOT / 'assets' / 'data'
# 홈페이지(live.js)가 읽는 모든 탭
SITE_TABS = ['Home_기본정보', 'Home_메인사진', 'Home_연구실비전', 'Team_교수', 'Team_교수약력', 'Team_구성원',
             'Research_연구분야', 'Research_응용분야', 'Research_연구그림', 'Research_연구과제', 'Research_기술이전',
             'Achievements_요약', 'Achievements_논문', 'Achievements_특허', 'Achievements_수상',
             'News_소식', 'News_앨범', 'Contact_연락처']
DROP_COLS = {'안내', '작성자'}            # 관리자용 칸: 홈페이지 자료에 넣지 않음
KEEP_UNPUBLISHED = {'전환 간격(초)'}      # 게시하지 않은 줄에서도 남기는 칸(설정값)
# fallback.json 이름: (시트 탭, 꼭 있어야 하는 열, 이 열이 비어 있는 줄은 메모로 보고 뺌)
TABS = {
    '메인사진': ('Home_메인사진', ['사진 링크', '게시'], '사진 링크'),
    '연구과제': ('Research_연구과제', ['기간', '과제명'], '과제명'),
    '구성원': ('Team_구성원', ['구분', '이름'], '이름'),
}


def fetch(tab):
    if LOCAL:  # 시험용: tools/sync_sheet.py --local DIR  (DIR/탭이름.csv)
        return localize_rows(list(csv.reader(io.StringIO((LOCAL / (tab + '.csv')).read_text(encoding='utf-8')))))
    url = (f'https://docs.google.com/spreadsheets/d/{SHEET_ID}/gviz/tq?tqx=out:csv&headers=1&sheet='
           + urllib.parse.quote(tab))
    req = urllib.request.Request(url, headers={'User-Agent': 'ecsl-site-refresh'})
    text = urllib.request.urlopen(req, timeout=60).read().decode('utf-8')
    return localize_rows(list(csv.reader(io.StringIO(text))))


def clean(c):
    return ' '.join(str(c).replace('\t', ' ').split('\n')).strip()


def _hidden(v):
    """게시 칸: 비었거나 Y면 보임, 그 밖(N 등)은 숨김"""
    v = str(v or '').strip()
    return bool(v) and not re.fullmatch(r'(y|yes|true|o|1|예|게시|v|✓|✔)', v, re.I)


def localize_rows(rows):
    """게시된 줄의 드라이브 사진 링크를 홈페이지 안의 파일 이름으로 바꿈 (사진은 assets/img에 내려받음)."""
    if not rows:
        return rows
    head = [h.strip() for h in rows[0]]
    pub = head.index('게시') if '게시' in head else -1
    for r in rows[1:]:
        if pub < 0 or (pub < len(r) and not _hidden(r[pub])):
            r[:] = [DI.localize(c, head[i] if i < len(head) else '') for i, c in enumerate(r)]
    return rows


STATUS = {'source': ID_SOURCE, 'tabs_read': 0, 'tabs_failed': 0}


def export_data():
    """모든 탭을 assets/data/<탭 이름>.csv로 저장. 홈페이지(live.js)가 구글 대신 이 파일을 읽음."""
    DATA.mkdir(parents=True, exist_ok=True)
    for tab in SITE_TABS:
        try:
            rows = fetch(tab)
        except Exception as ex:
            print(f'::warning::{tab}: 시트를 읽지 못해 이전 자료를 유지합니다 ({ex})')
            STATUS['tabs_failed'] += 1
            continue
        head = [h.strip() for h in (rows[0] if rows else [])]
        cols = [i for i, h in enumerate(head) if h and h not in DROP_COLS]
        if not cols:
            print(f'::warning::{tab}: 1행 제목이 없어 이전 자료를 유지합니다')
            continue
        pub = head.index('게시') if '게시' in head else -1
        out = [[head[i] for i in cols]]
        for r in rows[1:]:
            r = [c.replace('\r\n', '\n').strip() for c in r] + [''] * (len(head) - len(r))
            if pub >= 0 and _hidden(r[pub]):
                r = [c if head[i] in KEEP_UNPUBLISHED else '' for i, c in enumerate(r[:len(head)])]
            vals = [r[i] for i in cols]
            if any(vals):
                out.append(vals)
        buf = io.StringIO()
        csv.writer(buf, quoting=csv.QUOTE_ALL, lineterminator='\n').writerows(out)
        (DATA / f'{tab}.csv').write_text(buf.getvalue(), encoding='utf-8')
        STATUS['tabs_read'] += 1
        print(f'{tab} → assets/data/{tab}.csv: {len(out) - 1}줄')


def main():
    if not SHEET_ID and not LOCAL:
        sys.exit('::error::SHEET_ID가 없습니다. GitHub 저장소 Settings > Secrets and variables > Actions에 SHEET_ID를 등록하세요.')
    export_data()
    fb = json.loads(FB_PATH.read_text(encoding='utf-8'))
    for key, (tab, need, must) in TABS.items():
        try:
            rows = fetch(tab)
        except Exception as ex:
            print(f'::warning::{tab}: 시트를 읽지 못해 기존 내용을 유지합니다 ({ex})')
            continue
        if not rows:
            print(f'::warning::{tab}: 빈 탭이라 기존 내용을 유지합니다')
            continue
        head = [h.strip() for h in rows[0]]
        miss = [n for n in need if n not in head]
        if miss:
            print(f'::warning::{tab}: {", ".join(miss)} 열이 없어 기존 내용을 유지합니다')
            continue
        body = [r + [''] * (len(head) - len(r)) for r in rows[1:]]
        body = [r for r in body if clean(r[head.index(must)])]
        fb[key] = '\n'.join('\t'.join(clean(c) for c in r[:len(head)]) for r in [head] + body)
        print(f'{tab}: {len(body)}줄')
    FB_PATH.write_text(json.dumps(fb, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')

    if not STATUS['tabs_failed']:
        DI.prune()
    # 어느 주소 설정으로 읽었는지, 읽은 탭 수, 옮긴 사진 수만 기록 (주소 자체는 적지 않음)
    STATUS.update(DI.STATS)
    (ROOT / 'tools' / 'sync-status.json').write_text(json.dumps(STATUS) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
