# -*- coding: utf-8 -*-
u"""適正原価の続報②に入れるGeminiの画像を、メディアに登録する。
鍵は IZK_AUTH からだけ読む。--apply と --yes の両方がなければ書き込まない。
使い方: IZK_AUTH=... python3 -I upload.py <jpg> <番号 01〜04> --apply --yes"""
import os, sys, json, base64, urllib.request as ur
SITE = 'https://www.ishinazaka.co.jp/wp-json'
ZU = {
 '01': ('tekisei-dai6-01-gyoshu.jpg', u'トラック運賃の最低ライン「適正原価」に関わる5つの業種（建設・採石・砂利・産廃・運送）。2028年夏から段階的に始まる', u'適正原価に関わる5つの業種'),
 '02': ('tekisei-dai6-02-kaidan.jpg', u'適正原価の判定の金額を毎年少しずつ引き上げる3段の階段。2028年夏は約967万円、2029年夏は約1,054万円、2030年6月までに約1,141万円（中型トラック1台・1年あたりの目安）', u'判定の金額の段階的な引き上げ'),
 '03': ('tekisei-dai6-03-dump.jpg', u'一般の箱型トラックとダンプ車の比較。ダンプ車は車両代が2割増し、燃料・修理が3割増しで、適正原価は約9％高く算定される。荷物を積まずに戻る道のりも原価に入る', u'ダンプ車の割増し'),
 '04': ('tekisei-dai6-04-junbi.jpg', u'いまから準備しておくこと。運ぶ側は毎月の記録を残す、書面で申し入れる。頼む側は運搬費の予算を組む、売り値に反映する', u'運ぶ側と頼む側の準備'),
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
