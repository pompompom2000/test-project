# -*- coding: utf-8 -*-
u"""リンク切れの点検（2）：集めたリンクを重複なしで1回ずつ開き、つながるかを調べる。読むだけ（GET/HEADのみ）。
使い方: python3 -I shiraberu.py <出力フォルダ>"""
import json, io, sys, time, socket, ssl
import urllib.request as ur, urllib.error as ue, urllib.parse as up
from concurrent.futures import ThreadPoolExecutor
OUT = sys.argv[1]
D = json.load(io.open(OUT + '/atsume.json', encoding='utf-8'))
A = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36', 'Accept-Language': 'ja', 'Accept': '*/*'}
urls = {}
def seiki(base, h):
    if not h or h.startswith(('#', 'mailto:', 'tel:', 'javascript:', 'sms:', 'line:')): return None
    u = up.urljoin(base, h).split('#')[0]
    return u if u.startswith(('http://', 'https://')) else None
for d in D:
    for kind, h, txt in d['links']:
        u = seiki(d['page'], h)
        if u: urls.setdefault(u, []).append((d['page'], kind, txt))
kyotsu = {}
for d in D:
    for kind, h, txt in d['kyotsu']:
        u = seiki(d['page'], h)
        if u: kyotsu.setdefault(u, txt)
for u in kyotsu: urls.setdefault(u, []).append(('（全ページ共通のメニュー・フッター）', 'a', kyotsu[u]))
print(u'調べるURL', len(urls), u'／うちサイト内', sum(1 for u in urls if 'ishinazaka.co.jp' in u))
class NoRedir(ur.HTTPRedirectHandler):
    def redirect_request(self, *a, **k): return None
nr = ur.build_opener(NoRedir)
def kodo(u):
    # 日本語や空白を含むアドレスを、ブラウザと同じように%で書き直す（中身は変えない）
    p = up.urlsplit(u.strip())
    return up.urlunsplit((p.scheme, p.netloc.encode('idna').decode() if any(ord(c) > 127 for c in p.netloc) else p.netloc,
                          up.quote(p.path, safe="/%:@!$&'()*+,;=-._~"), up.quote(p.query, safe="=&%:@!$'()*+,;/?-._~"), ''))
def hiraku(u, method, follow=True):
    q = ur.Request(kodo(u), headers=A, method=method)
    try:
        r = (ur.urlopen if follow else nr.open)(q, timeout=25)
        if method == 'GET': r.read(2048)
        return r.getcode(), r.geturl(), r.headers.get('Content-Type', '')
    except ue.HTTPError as e:
        return e.code, (e.headers.get('Location') if e.headers else None) or u, ''
    except Exception as e:
        return type(e).__name__ + ':' + str(getattr(e, 'reason', e))[:60], u, ''
def check(u):
    time.sleep(0.15)
    naibu = 'ishinazaka.co.jp' in up.urlparse(u).netloc
    first = None
    if naibu:
        first = hiraku(u, 'GET', follow=False)
    c, fin, ct = hiraku(u, 'HEAD')
    if not isinstance(c, int) or c >= 400:
        c2, fin2, ct2 = hiraku(u, 'GET')
        if isinstance(c2, int) or not isinstance(c, int): c, fin, ct = c2, fin2, ct2
    return u, {'code': c, 'final': fin, 'ctype': ct[:40], 'first': first[0] if first else None, 'naibu': naibu}
res = {}
import os
mae = {r['url']: r for r in json.load(io.open(OUT + '/shiraberu.json', encoding='utf-8'))} if ('--yarinaoshi' in sys.argv and os.path.exists(OUT + '/shiraberu.json')) else {}
todo = [u for u in urls if not (u in mae and isinstance(mae[u]['code'], int))]
for u in urls:
    if u not in todo: res[u] = {k: mae[u][k] for k in ('code', 'final', 'ctype', 'first', 'naibu')}
print(u'今回開くURL', len(todo))
with ThreadPoolExecutor(max_workers=6) as ex:
    for u, r in ex.map(check, todo): res[u] = r
out = [{'url': u, **res[u], 'where': urls[u]} for u in urls]
json.dump(out, io.open(OUT + '/shiraberu.json', 'w', encoding='utf-8'), ensure_ascii=False)
import collections
print(collections.Counter(str(r['code']) for r in out).most_common(12))
