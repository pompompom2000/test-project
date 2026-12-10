# -*- coding: utf-8 -*-
u"""交通安全講習会の記事（ID 6533）の日付の誤りを直す。12月10日（木）→ 12月9日（水）。
私が資料のスキャン時刻を講習会の日と取り違えた。藤原さんのメモの「昨日」が正しい。
・鍵は IZK_AUTH からだけ読む。--apply と --yes の両方がなければ書き込まない
・本文は、直す前の article-mae.html と直した後の article.html の違いだけを置き換える
・題名と、検索向けの説明文の日付も直す。スラッグ（アドレス）は変えない"""
import os, sys, io, json, base64, difflib, urllib.request as ur
SITE = 'https://www.ishinazaka.co.jp/wp-json'; PID = 6533
OLD_T = u'【活動報告】交通安全講習会を開催｜黒川地区道路愛護会・盛岡東警察署（令和8年12月10日）'
NEW_T = u'【活動報告】交通安全講習会を開催｜黒川地区道路愛護会・盛岡東警察署（令和8年12月9日）'
def yobu(p, obj=None):
    q = ur.Request(SITE + p, data=json.dumps(obj).encode('utf-8') if obj is not None else None, method='POST' if obj is not None else 'GET')
    q.add_header('Authorization', 'Basic ' + base64.b64encode(os.environ['IZK_AUTH'].encode()).decode()); q.add_header('User-Agent', 'Mozilla/5.0')
    if obj is not None: q.add_header('Content-Type', 'application/json; charset=utf-8')
    return json.load(ur.urlopen(q, timeout=120))
here = os.path.dirname(os.path.abspath(__file__))
mae = io.open(os.path.join(here, 'article-mae.html'), encoding='utf-8').read().split(u'\n\n')
ato = io.open(os.path.join(here, 'article.html'), encoding='utf-8').read().split(u'\n\n')
kaku = '--apply' in sys.argv and '--yes' in sys.argv
x = yobu('/wp/v2/posts/%d?context=edit' % PID)
assert x['slug'] == 'kotsu-anzen-kurokawa-1210' and x['status'] == 'publish'
assert x['title']['raw'] == OLD_T, x['title']['raw']
body = x['content']['raw']; new = body
for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, mae, ato, autojunk=False).get_opcodes():
    if tag == 'equal': continue
    assert tag == 'replace' and (i2 - i1) == (j2 - j1), tag
    for o, n in zip(mae[i1:i2], ato[j1:j2]):
        assert new.count(o) == 1, o[:60]
        new = new.replace(o, n); print(u'本文:', o.split('>')[1][:40] if '>' in o else o[:40])
a = yobu('/aioseo/v1/post?postId=%d' % PID)['data']['currentPost']
kp = a.get('keyphrases'); kp = json.loads(kp) if isinstance(kp, str) else kp
assert a['description'].count(u'令和8年12月10日') == 1
nd = a['description'].replace(u'令和8年12月10日', u'令和8年12月9日')
print(u'書き込み: ' + (u'する' if kaku else u'しない'), u'／ 本文に12月10日が残る数:', new.count(u'12月10日'))
if not kaku: sys.exit()
yobu('/wp/v2/posts/%d' % PID, {'content': new, 'title': NEW_T, 'status': 'publish'})
yobu('/aioseo/v1/post', {'id': PID, 'title': a['title'], 'description': nd, 'keyphrases': kp})
y = yobu('/wp/v2/posts/%d?context=edit' % PID); a2 = yobu('/aioseo/v1/post?postId=%d' % PID)['data']['currentPost']
assert y['content']['raw'] == new and y['title']['raw'] == NEW_T and y['status'] == 'publish' and a2['description'] == nd
print(u'直しました。読み返しも確かめました。')
