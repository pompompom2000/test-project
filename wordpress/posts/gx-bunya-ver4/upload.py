# -*- coding: utf-8 -*-
u"""GX投資戦略の解説記事に入れるGeminiの画像を、メディアに登録する。
鍵は IZK_AUTH からだけ読む。--apply と --yes の両方がなければ書き込まない。
使い方: IZK_AUTH=... python3 -I upload.py <jpg> <番号 01〜04> --apply --yes"""
import os, sys, json, base64, urllib.request as ur
SITE = 'https://www.ishinazaka.co.jp/wp-json'
ZU = {
 '01': ('gx-bunya-ver4-01-kakawaru.jpg',
        u'国のGX投資戦略がどの仕事に関わるかを示す図。建設、採石、砂利、運送の4つの絵が並び、下に「二酸化炭素を減らしながら、仕事を続ける」。',
        u'GX投資戦略 01 どこに関わる'),
 '02': ('gx-bunya-ver4-02-kaidan.jpg', u'二酸化炭素にだんだんお金がかかる仕組みを、右へ上がる3段の階段で示した図。2026年度は排出量の取引、2028年度は燃料に賦課金、2033年度は排出枠を有料に。最初は軽く、少しずつ引き上げ。', u'GX投資戦略 02 だんだんお金がかかる'),
 '03': ('gx-bunya-ver4-03-greentetsu.jpg', u'公共工事でグリーン鉄を使っていく流れを、3つの箱と矢印で示した図。2026年度は道路と河川で試す（これまでに18件）、2027年度は港湾でも試す、2030年度は本格的に使う。グリーン鉄は、つくるときの二酸化炭素を減らした鉄。', u'GX投資戦略 03 公共工事のグリーン鉄'),
 '04': ('gx-bunya-ver4-04-concrete.jpg', u'壊したコンクリートの2つの行き先を示した図。道路の下地に使う再生砕石と、二酸化炭素を吸わせて石灰石に戻すセメントの原料。間に「取り合いになるかも」、下に「回収と運搬の仕事も生まれる」。', u'GX投資戦略 04 壊したコンクリートの行き先'),
}
SRC, BAN = sys.argv[1], sys.argv[2]
NAME, ALT, TITLE = ZU[BAN]
kaku = '--apply' in sys.argv and '--yes' in sys.argv
data = open(SRC, 'rb').read()
assert data[:3] == b'\xff\xd8\xff', u'JPEGではありません'
print(u'書き込み: ' + (u'する' if kaku else u'しない'), u'／ %s ／ 画像 %d KB' % (NAME, len(data) // 1024))
if not kaku: sys.exit()
A = 'Basic ' + base64.b64encode(os.environ['IZK_AUTH'].encode()).decode()
q = ur.Request(SITE + '/wp/v2/media', data=data, method='POST')
for k, v in (('Authorization', A), ('User-Agent', 'Mozilla/5.0'), ('Content-Type', 'image/jpeg'), ('Content-Disposition', 'attachment; filename="%s"' % NAME)): q.add_header(k, v)
m = json.load(ur.urlopen(q, timeout=180))
q2 = ur.Request(SITE + '/wp/v2/media/%d' % m['id'], data=json.dumps({'alt_text': ALT, 'title': TITLE}).encode('utf-8'), method='POST')
for k, v in (('Authorization', A), ('User-Agent', 'Mozilla/5.0'), ('Content-Type', 'application/json; charset=utf-8')): q2.add_header(k, v)
m2 = json.load(ur.urlopen(q2, timeout=60))
print(u'登録しました。メディアID %d ／ %s ／ %sx%s' % (m2['id'], m2['source_url'], m2['media_details'].get('width'), m2['media_details'].get('height')))
