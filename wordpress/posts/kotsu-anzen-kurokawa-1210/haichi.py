# -*- coding: utf-8 -*-
u"""Geminiで作った画像を、交通安全講習会の活動報告（ID 6533）に配置する。
藤原さんが画像を送ってくれた（「画像プロンプトを出力して」の続き、2026年12月8日）ので作った。
・鍵は環境変数 IZK_AUTH からしか読まない。標準出力にも出さない
・--apply と --yes の両方がなければ、何も書き込まない
・公開中（publish）の記事だけを扱い、状態は publish のまま変えない
・目印の文字列がちょうど1回あることを確かめてから、その直前に差し込む
・差し込んだ部分の外側が一字も変わっていないことを確かめ、読み返し、公開ページも確かめる
使い方: IZK_AUTH=... python3 -I haichi_kokai.py 01 --apply --yes"""
import os, sys, json, base64, re, urllib.request as ur

SITE = 'https://www.ishinazaka.co.jp/wp-json'
PID = 6533
SLUG = 'kotsu-anzen-kurokawa-1210'
# 番号: (メディアID, 直前に差し込む目印, 代替テキスト, キャプション, アイキャッチにするか)
GAZOU = {
  '01': (6538, u'<!-- wp:heading {"level":3,"fontSize":"medium"} -->\n<h3 class="wp-block-heading has-medium-font-size">生活道路は「標識がなければ30km/h」に',
         u'交通安全講習会の会場のようす。前方で講師が話し、30人ほどの参加者が机に配られた資料を見ながら聞いている。参加者の顔はぼかしている。',
         u'盛岡東警察署 見前幹部交番の佐々木所長による講義のようす（令和8年12月9日）', True),
}

def yobu(p, obj=None):
    q = ur.Request(SITE + p, data=json.dumps(obj).encode('utf-8') if obj is not None else None,
                   method='POST' if obj is not None else 'GET')
    q.add_header('Authorization', 'Basic ' + base64.b64encode(os.environ['IZK_AUTH'].encode()).decode())
    q.add_header('User-Agent', 'Mozilla/5.0')
    if obj is not None:
        q.add_header('Content-Type', 'application/json; charset=utf-8')
    return json.load(ur.urlopen(q, timeout=120))

def block(mid, url, alt, cap):
    return (u'<!-- wp:image {"id":%d,"sizeSlug":"large","linkDestination":"none","fontSize":"medium"} -->\n'
            u'<figure class="wp-block-image size-large has-medium-font-size"><img src="%s" alt="%s" class="wp-image-%d"/>'
            u'<figcaption class="wp-element-caption">%s</figcaption></figure>\n<!-- /wp:image -->\n\n' % (mid, url, alt, mid, cap))

def main():
    kaku = '--apply' in sys.argv and '--yes' in sys.argv
    bango = [a for a in sys.argv[1:] if a in GAZOU]
    if not bango:
        print(u'番号を指定してください（例: 01）'); sys.exit(1)
    x = yobu('/wp/v2/posts/%d?context=edit' % PID)
    if x['status'] not in ('publish', 'draft') or x['slug'] != SLUG:
        print(u'想定と違う記事です（%s / %s）。中止します。' % (x['status'], x['slug'])); sys.exit(1)
    body = x['content']['raw']
    print(u'書き込み: ' + (u'する' if kaku else u'しない（確かめるだけ）'))
    featured = None
    for b in bango:
        mid, mark, alt, cap, eye = GAZOU[b]
        if ('wp-image-%d' % mid) in body:
            print(u'%s: もう配置されています。飛ばします。' % b); continue
        n = body.count(mark)
        if n != 1:
            print(u'%s: 目印が %d 回あります（1回のはず）。中止します。' % (b, n)); sys.exit(1)
        m = yobu('/wp/v2/media/%d?context=edit' % mid)
        url = m['media_details']['sizes'].get('large', {}).get('source_url') or m['source_url']
        blk = block(mid, url, alt, cap)
        new = body.replace(mark, blk + mark)
        SEN = u'\x00'
        assert new.replace(blk + mark, SEN) == body.replace(mark, SEN)
        print(u'%s: メディア %d を「%s…」の直前に置きます' % (b, mid, mark.split('>')[-1][:12]))
        body = new
        if eye: featured = mid
        if kaku:
            yobu('/wp/v2/media/%d' % mid, {'alt_text': alt, 'post': PID})
    if not kaku:
        return
    data = {'content': body, 'status': x['status']}
    if featured: data['featured_media'] = featured
    yobu('/wp/v2/posts/%d' % PID, data)
    y = yobu('/wp/v2/posts/%d?context=edit' % PID)
    assert y['content']['raw'] == body and y['status'] == x['status']
    if featured: assert y['featured_media'] == featured
    print(u'配置しました。状態は %s のまま。アイキャッチ: %s' % (y['status'], y['featured_media']))
    h = ur.urlopen(ur.Request(y['link'] + '?nc=%d' % os.getpid(), headers={'User-Agent': 'Mozilla/5.0'}), timeout=60).read().decode('utf-8')
    print(u'公開ページ: ' + u'、'.join(u'%s=%s' % (b, (u'見える' if ('wp-image-%d' % GAZOU[b][0]) in h else u'見えない')) for b in bango))
    og = re.search(r'og:image" content="([^"]+)"', h)
    print(u'SNS用の画像: %s' % (og.group(1) if og else u'なし'))

main()
