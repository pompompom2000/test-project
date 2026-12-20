# -*- coding: utf-8 -*-
u"""リンク切れの点検（1）：サイトマップの全ページを取り、ページ内のリンク・画像・埋め込みを集める。読むだけ。
使い方: python3 -I atsume.py <出力フォルダ>"""
import re, json, io, sys, time, html, hashlib
import urllib.request as ur, urllib.error as ue
from concurrent.futures import ThreadPoolExecutor
OUT = sys.argv[1]
A = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36', 'Accept-Language': 'ja'}
def toru(u):
    r = ur.urlopen(ur.Request(u, headers=A), timeout=60); return r.getcode(), r.read().decode('utf-8', 'replace')
def locs(s): return re.findall(r'<loc>\s*(?:<!\[CDATA\[)?\s*(https?://[^\]<\s]+?)\s*(?:\]\]>)?\s*</loc>', s)
_, s = toru('https://www.ishinazaka.co.jp/sitemap.xml')
pages = []
for k in locs(s):
    _, ss = toru(k); pages += locs(ss)
pages = sorted(set(pages)); print(u'ページ', len(pages))
def hon(t):
    # 本文の範囲（ヘッダー・フッター・メニューは全ページ共通なので、別に1回だけ数える）
    if '<section id="main">' in t:
        return t.split('<section id="main">', 1)[1].split('<footer', 1)[0], False
    return t, True
def yomu(u):
    time.sleep(0.2)
    try: c, t = toru(u)
    except ue.HTTPError as e: return u, e.code, [], ''
    except Exception as e: return u, type(e).__name__, [], ''
    b, zen = hon(t)
    title = re.search(r'<title>(.*?)</title>', t, re.S); title = html.unescape(title.group(1)).strip() if title else ''
    out = []
    for m in re.finditer(r'<a\b[^>]*?\bhref\s*=\s*["\']([^"\']+)["\'][^>]*>(.*?)</a>', b, re.S | re.I):
        out.append(('a', html.unescape(m.group(1)).strip(), html.unescape(re.sub(r'<[^>]+>', '', m.group(2))).strip()[:60]))
    for m in re.finditer(r'<img\b[^>]*>', b, re.I):
        tag = m.group(0)
        src = re.search(r'\bdata-src=["\']([^"\']+)', tag) or re.search(r'\bsrc=["\']([^"\']+)', tag)
        if src and not src.group(1).startswith('data:'):
            alt = re.search(r'\balt=["\']([^"\']*)', tag)
            out.append(('img', html.unescape(src.group(1)).strip(), (alt.group(1) if alt else '')[:60]))
    for m in re.finditer(r'<(iframe|video|source)\b[^>]*?\b(?:data-src|src)=["\']([^"\']+)', b, re.I):
        out.append((m.group(1).lower(), html.unescape(m.group(2)).strip(), ''))
    # 全ページ共通の部分（メニュー・フッター）
    kyotsu = []
    if '<section id="main">' in t:
        k = t.split('<section id="main">', 1)[0] + '<footer' + t.split('<footer', 1)[-1] if '<footer' in t else t.split('<section id="main">', 1)[0]
        for m in re.finditer(r'<a\b[^>]*?\bhref\s*=\s*["\']([^"\']+)["\'][^>]*>(.*?)</a>', k, re.S | re.I):
            kyotsu.append(('a', html.unescape(m.group(1)).strip(), html.unescape(re.sub(r'<[^>]+>', '', m.group(2))).strip()[:40]))
    return u, c, out, title, kyotsu
res = []
with ThreadPoolExecutor(max_workers=4) as ex:
    for r in ex.map(yomu, pages): res.append(r)
data = []
for r in res:
    if len(r) == 4: data.append({'page': r[0], 'code': r[1], 'links': [], 'title': '', 'kyotsu': []}); continue
    u, c, out, title, kyotsu = r
    data.append({'page': u, 'code': c, 'links': out, 'title': title, 'kyotsu': kyotsu})
json.dump(data, io.open(OUT + '/atsume.json', 'w', encoding='utf-8'), ensure_ascii=False)
print(u'取得できなかったページ', [(d['page'], d['code']) for d in data if d['code'] != 200])
print(u'本文内のリンク等', sum(len(d['links']) for d in data))
