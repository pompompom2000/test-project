# -*- coding: utf-8 -*-
u"""下書き（ID 6548）の検索向けの説明文を、post.py の SEO_DESC に合わせる（121字→約110字）。
鍵は IZK_AUTH からだけ読む。--apply と --yes の両方がなければ書き込まない。題名とキーフレーズはそのまま送る。"""
import os, sys, json, base64, io, re, urllib.request as ur
SITE = 'https://www.ishinazaka.co.jp/wp-json'; PID = 6548
here = os.path.dirname(os.path.abspath(__file__))
t = io.open(os.path.join(here, 'post.py'), encoding='utf-8').read()
NEW = ''.join(re.findall(r"u'([^']*)'", t[t.index('SEO_DESC'):t.index('KEY =')]))
def yobu(p, obj=None):
    q = ur.Request(SITE + p, data=json.dumps(obj).encode('utf-8') if obj is not None else None, method='POST' if obj is not None else 'GET')
    q.add_header('Authorization', 'Basic ' + base64.b64encode(os.environ['IZK_AUTH'].encode()).decode()); q.add_header('User-Agent', 'Mozilla/5.0')
    if obj is not None: q.add_header('Content-Type', 'application/json; charset=utf-8')
    return json.load(ur.urlopen(q, timeout=120))
x = yobu('/wp/v2/posts/%d?context=edit&_fields=status,slug' % PID); assert x['slug'] == 'gx-bunya-betsu-toushi-ver4' and x['status'] == 'draft'
a = yobu('/aioseo/v1/post?postId=%d' % PID)['data']['currentPost']
kp = a.get('keyphrases'); kp = json.loads(kp) if isinstance(kp, str) else kp
print(u'説明文 %d字 → %d字' % (len(a['description']), len(NEW)))
if not ('--apply' in sys.argv and '--yes' in sys.argv): sys.exit()
yobu('/aioseo/v1/post', {'id': PID, 'title': a['title'], 'description': NEW, 'keyphrases': kp})
b = yobu('/aioseo/v1/post?postId=%d' % PID)['data']['currentPost']
assert b['description'] == NEW and b['title'] == a['title']
print(u'直しました。')
