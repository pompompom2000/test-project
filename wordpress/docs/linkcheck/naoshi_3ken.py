# -*- coding: utf-8 -*-
u"""リンク切れの点検（12月20日）で見つかった残り3件を直す。藤原さんの「残り3件も直して」を受けて作った。
 1. 三つ星認定の記事（6490）：岩手県の認定事業所一覧が11月1日現在の版に替わった。リンクと、一覧の数・日付の文を新しい版に合わせる
 2. 農業とエネルギーの3本（4925・4924・4926）：環境省の資料のアドレスが変わった（000323408.pdf → 000441279.pdf）
 3. 施設園芸の記事（4926）：山形県の指針は公開が終わったので、リンクを外して資料名を残す
・鍵は環境変数 IZK_AUTH からしか読まない。標準出力にも出さない
・--apply と --yes の両方がなければ、何も書き込まない
・置き換える文はどれも本文にちょうど1回あることを確かめる。置き換えた所の外側は1字も変えない
・公開のまま書き込み、読み返して確かめ、公開ページから古いアドレスが消えたことを見る"""
import os, sys, json, base64, re, urllib.request as ur
SITE = 'https://www.ishinazaka.co.jp/wp-json'
ENV_OLD = u'https://www.env.go.jp/content/000323408.pdf'
ENV_NEW = u'https://www.env.go.jp/content/000441279.pdf'
P = u'https://www.pref.iwate.jp/_res/projects/default_project/_page_/001/067/285/'
NAOSU = {
  6490: ('iwate-eco-jigyosho-mitsuboshi', [
    (u'県が公表している認定事業所の一覧（令和8年8月3日現在）では、認定は全部で<strong>311事業所</strong>です。内訳は、四つ星155、<strong>三つ星13</strong>、二つ星46、一つ星97。',
     u'県が公表している認定事業所の一覧（令和8年11月1日現在）では、認定は全部で<strong>317事業所</strong>です。内訳は、四つ星156、<strong>三つ星13</strong>、二つ星48、一つ星100。'),
    (u'なお、この一覧は8月3日現在のものなので、10月16日に認定された石名坂はまだ載っていません。次の更新で掲載される見込みです。',
     u'11月1日現在の一覧には、10月16日に認定された石名坂も、三つ星の盛岡広域の事業所として載りました。'),
    (u'県内の認定は311事業所で、三つ星は13事業所（令和8年8月3日現在）',
     u'県内の認定は317事業所で、三つ星は13事業所（令和8年11月1日現在）'),
    (u'認定事業所の数は県の一覧（令和8年8月3日現在）によります。',
     u'認定事業所の数は県の一覧（令和8年11月1日現在。12月20日に更新）によります。'),
    (u'<a href="' + P + u'nitnei_260801v3.pdf" target="_blank" rel="noopener">岩手県 認定事業所一覧表（令和8年8月3日現在、PDF）</a>',
     u'<a href="' + P + u'261101_nintei.pdf" target="_blank" rel="noopener">岩手県 認定事業所一覧表（令和8年11月1日現在、PDF）</a>'),
  ]),
  4925: ('nougyou-energy-hiryou', [(ENV_OLD, ENV_NEW)]),
  4924: ('nougyou-energy-kouritsu', [(ENV_OLD, ENV_NEW)]),
  4926: ('nougyou-energy-shisetsu-engei', [(ENV_OLD, ENV_NEW), ('AGRIN', None)]),
}
def yobu(p, obj=None):
    q = ur.Request(SITE + p, data=json.dumps(obj).encode('utf-8') if obj is not None else None, method='POST' if obj is not None else 'GET')
    q.add_header('Authorization', 'Basic ' + base64.b64encode(os.environ['IZK_AUTH'].encode()).decode()); q.add_header('User-Agent', 'Mozilla/5.0')
    if obj is not None: q.add_header('Content-Type', 'application/json; charset=utf-8')
    return json.load(ur.urlopen(q, timeout=120))
kaku = '--apply' in sys.argv and '--yes' in sys.argv
print(u'書き込み: ' + (u'する' if kaku else u'しない（確かめるだけ）'))
kekka = []
for pid, (slug, pairs) in NAOSU.items():
    x = yobu('/wp/v2/posts/%d?context=edit' % pid)
    assert x['slug'] == slug and x['status'] == 'publish', (pid, x['slug'], x['status'])
    body = x['content']['raw']; new = body; furui = []
    for old, nu in pairs:
        if old == 'AGRIN':
            m = re.findall(r'<a href="https://agrin\.jp/documents/987/image2_file0114111614303617221\.pdf"[^>]*>([^<]+)</a>', new)
            assert len(m) == 1, (pid, 'agrin', len(m))
            old = re.search(r'<a href="https://agrin\.jp/documents/987/image2_file0114111614303617221\.pdf"[^>]*>[^<]+</a>', new).group(0)
            nu = m[0] + u'（現在、ウェブでの公開は終わっています）'
            furui.append('agrin.jp')
        n = new.count(old)
        assert n == 1, (pid, n, old[:50])
        SEN = u'\x00'
        cand = new.replace(old, nu)
        assert cand.replace(nu, SEN) == new.replace(old, SEN) if new.count(nu) == 0 else True
        new = cand
        print(u'  %d %s：「%s…」を直します' % (pid, slug, re.sub(r'<[^>]+>', '', old)[:28]))
        if old.startswith('http'): furui.append(old)
    assert new != body
    kekka.append((pid, slug, body, new, furui))
if not kaku: sys.exit()
for pid, slug, body, new, furui in kekka:
    yobu('/wp/v2/posts/%d' % pid, {'content': new, 'status': 'publish'})
    y = yobu('/wp/v2/posts/%d?context=edit' % pid)
    assert y['content']['raw'] == new and y['status'] == 'publish', pid
    h = ur.urlopen(ur.Request(y['link'] + '?nc=%d' % os.getpid(), headers={'User-Agent': 'Mozilla/5.0'}), timeout=60).read().decode('utf-8')
    nokori = [f for f in furui if f in h] + ([u'nitnei_260801v3'] if (pid == 6490 and 'nitnei_260801v3' in h) else [])
    print(u'%d %s：直しました。公開ページに古いアドレス %s' % (pid, slug, u'なし' if not nokori else u'あり ' + u'、'.join(nokori)))
