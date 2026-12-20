# -*- coding: utf-8 -*-
u"""会社概要（固定ページ ID 10）のロゴ画像のファイル名を元に戻す。
9月の社名の一括置き換え（shamei.py）で「株式会社石名坂-黒.png」が「株式会社 石名坂-黒.png」に書き換わり、
画像が表示されなくなっていた（12月20日のリンク切れ点検で発見）。藤原さんの「これを直したい」を受けて作った。
・鍵は環境変数 IZK_AUTH からしか読まない。標準出力にも出さない
・--apply と --yes の両方がなければ、何も書き込まない
・画像のアドレスの中にある「株式会社 石名坂-黒.png」（空白あり、%20あり）だけを戻す。それ以外は1字も変えない
・書き込んだら読み返し、公開ページで画像が開けることを確かめる"""
import os, sys, json, base64, re, urllib.request as ur, urllib.parse as up
SITE = 'https://www.ishinazaka.co.jp/wp-json'; PID = 10
GOOD = u'uploads/2025/02/株式会社石名坂-黒.png'
BADS = [u'uploads/2025/02/株式会社 石名坂-黒.png', u'uploads/2025/02/株式会社%20石名坂-黒.png']
def yobu(p, obj=None):
    q = ur.Request(SITE + p, data=json.dumps(obj).encode('utf-8') if obj is not None else None, method='POST' if obj is not None else 'GET')
    q.add_header('Authorization', 'Basic ' + base64.b64encode(os.environ['IZK_AUTH'].encode()).decode()); q.add_header('User-Agent', 'Mozilla/5.0')
    if obj is not None: q.add_header('Content-Type', 'application/json; charset=utf-8')
    return json.load(ur.urlopen(q, timeout=120))
kaku = '--apply' in sys.argv and '--yes' in sys.argv
x = yobu('/wp/v2/pages/%d?context=edit' % PID)
assert x['slug'] == 'about' and x['status'] == 'publish', (x['slug'], x['status'])
body = x['content']['raw']
n = {b: body.count(b) for b in BADS}
print(u'書き込み: ' + (u'する' if kaku else u'しない（確かめるだけ）'))
print(u'直す箇所:', u'、'.join(u'「%s」%d か所' % (b.split('/')[-1], c) for b, c in n.items()), u'／すでに正しい箇所:', body.count(GOOD))
if sum(n.values()) == 0:
    print(u'直す箇所がありません。中止します。'); sys.exit(0)
new = body
for b in BADS: new = new.replace(b, GOOD)
SEN = u'\x00'
a_ = body
for b in BADS: a_ = a_.replace(b, SEN)
assert new.replace(GOOD, SEN) == a_.replace(GOOD, SEN), u'画像のアドレス以外が変わっています'
assert len(body) - len(new) == sum(len(b) - len(GOOD) for b in BADS for _ in range(n[b]))
for m in re.finditer(r'.{0,40}株式会社石名坂-黒\.png.{0,20}', new): print(u'  直した後:', m.group(0).replace('\n', ' '))
if not kaku: sys.exit()
yobu('/wp/v2/pages/%d' % PID, {'content': new, 'status': 'publish'})
y = yobu('/wp/v2/pages/%d?context=edit' % PID)
assert y['content']['raw'] == new and y['status'] == 'publish'
print(u'直しました。読み返しも確かめました。')
img = 'https://www.ishinazaka.co.jp/common/files/' + up.quote(GOOD)
r = ur.urlopen(ur.Request(img, headers={'User-Agent': 'Mozilla/5.0'}), timeout=60)
print(u'画像ファイル:', r.getcode(), r.headers.get('Content-Type'))
h = ur.urlopen(ur.Request(y['link'] + '?nc=%d' % os.getpid(), headers={'User-Agent': 'Mozilla/5.0'}), timeout=60).read().decode('utf-8')
print(u'公開ページ: 正しいファイル名 %d か所 ／ 空白入りのファイル名 %d か所' % (h.count(u'株式会社石名坂-黒.png'), h.count(u'株式会社 石名坂-黒.png') + h.count(u'株式会社%20石名坂-黒.png')))
