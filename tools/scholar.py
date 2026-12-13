#!/usr/bin/env python3
"""Reads the public Google Scholar profile and writes data/scholar.json for the website.

Run weekly by .github/workflows/scholar.yml. If Scholar refuses the request (it sometimes shows a
robot check to automated visitors), the previous data/scholar.json is kept unchanged."""
import html, json, pathlib, re, sys, time, urllib.request
from datetime import datetime, timezone

USER = 'FDNDCCQAAAAJ'
OUT = pathlib.Path(__file__).resolve().parent.parent / 'data' / 'scholar.json'
UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) '
      'Chrome/126.0 Safari/537.36')


def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Language': 'en-US,en;q=0.9'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode('utf-8', 'replace')


def text(s):
    return html.unescape(re.sub(r'<[^>]+>', '', s or '')).strip()


def main():
    papers, stats, name = [], {}, ''
    for start in range(0, 1000, 100):
        url = f'https://scholar.google.com/citations?user={USER}&hl=en&cstart={start}&pagesize=100&sortby=pubdate'
        page = get(url)
        if 'gsc_a_tr' not in page and start == 0:
            print('Scholar did not return the profile (robot check?). Keeping the previous file.')
            return 0
        if start == 0:
            name = text((re.search(r'id="gsc_prf_in"[^>]*>(.*?)</div>', page, re.S) or [None, ''])[1])
            nums = [text(x) for x in re.findall(r'class="gsc_rsb_std"[^>]*>(.*?)</td>', page, re.S)]
            if len(nums) >= 6:
                stats = {'citations': nums[0], 'h_index': nums[2], 'i10_index': nums[4]}
        rows = re.findall(r'<tr class="gsc_a_tr">(.*?)</tr>', page, re.S)
        for row in rows:
            m = re.search(r'<a href="([^"]+)" class="gsc_a_at">(.*?)</a>', row, re.S)
            if not m:
                continue
            grays = re.findall(r'<div class="gs_gray">(.*?)</div>', row, re.S)
            venue = text(grays[1]) if len(grays) > 1 else ''
            venue = re.sub(r',?\s*\d{4}\s*$', '', venue).strip()
            year = text((re.search(r'class="gsc_a_h gsc_a_hc gs_ibl">(.*?)</span>', row, re.S) or [None, ''])[1])
            cited = text((re.search(r'class="gsc_a_ac gs_ibl">(.*?)</a>', row, re.S) or [None, ''])[1])
            papers.append({'title': text(m.group(2)), 'authors': text(grays[0]) if grays else '', 'venue': venue,
                           'year': year, 'cited': cited,
                           'link': 'https://scholar.google.com' + html.unescape(m.group(1))})
        if len(rows) < 100:
            break
        time.sleep(4)
    if not papers:
        print('No papers found. Keeping the previous file.')
        return 0
    data = {'updated': datetime.now(timezone.utc).strftime('%Y-%m-%d'), 'profile': f'https://scholar.google.com/citations?user={USER}',
            'name': name, 'stats': stats, 'papers': papers}
    old = json.loads(OUT.read_text(encoding='utf-8')) if OUT.exists() else {}
    if {k: v for k, v in old.items() if k != 'updated'} == {k: v for k, v in data.items() if k != 'updated'}:
        print('No change.')
        return 0
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'Saved {len(papers)} papers.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
