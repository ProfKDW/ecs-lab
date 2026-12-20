#!/usr/bin/env python3
"""구글 시트에서 build.py가 쓰는 탭(메인사진·연구과제·구성원)을 읽어 tools/fallback.json에 적습니다.
GitHub Actions(.github/workflows/refresh.yml)가 매시간 실행하고, 그 뒤 build.py로 페이지를 다시 만듭니다.
시트를 읽지 못하거나 열 이름이 맞지 않는 탭은 기존 내용을 그대로 둡니다.
Usage:  python3 tools/sync_sheet.py"""
import csv, io, json, pathlib, sys, urllib.parse, urllib.request
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from content import SHEET_ID

LOCAL = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[1] == '--local' else None
ROOT = pathlib.Path(__file__).resolve().parent.parent
FB_PATH = ROOT / 'tools' / 'fallback.json'
# fallback.json 이름: (시트 탭, 꼭 있어야 하는 열, 이 열이 비어 있는 줄은 메모로 보고 뺌)
TABS = {
    '메인사진': ('Home_메인사진', ['사진 링크', '게시'], '사진 링크'),
    '연구과제': ('Research_연구과제', ['기간', '과제명'], '과제명'),
    '구성원': ('Team_구성원', ['구분', '이름'], '이름'),
}


def fetch(tab):
    if LOCAL:  # 시험용: tools/sync_sheet.py --local DIR  (DIR/탭이름.csv)
        return list(csv.reader(io.StringIO((LOCAL / (tab + '.csv')).read_text(encoding='utf-8'))))
    url = (f'https://docs.google.com/spreadsheets/d/{SHEET_ID}/gviz/tq?tqx=out:csv&headers=1&sheet='
           + urllib.parse.quote(tab))
    req = urllib.request.Request(url, headers={'User-Agent': 'ecsl-site-refresh'})
    text = urllib.request.urlopen(req, timeout=60).read().decode('utf-8')
    return list(csv.reader(io.StringIO(text)))


def clean(c):
    return ' '.join(str(c).replace('\t', ' ').split('\n')).strip()


def main():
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


if __name__ == '__main__':
    main()
