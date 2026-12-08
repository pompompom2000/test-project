# -*- coding: utf-8 -*-
u"""Geminiで作った画像を、公開中の価格転嫁の解説記事（ID 6522）に配置する。
藤原さんが画像を送ってくれた（「画像プロンプトを出力して」の続き、2026年12月8日）ので作った。
・鍵は環境変数 IZK_AUTH からしか読まない。標準出力にも出さない
・--apply と --yes の両方がなければ、何も書き込まない
・公開中（publish）の記事だけを扱い、状態は publish のまま変えない
・目印の文字列がちょうど1回あることを確かめてから、その直前に差し込む
・差し込んだ部分の外側が一字も変わっていないことを確かめ、読み返し、公開ページも確かめる
使い方: IZK_AUTH=... python3 -I haichi_kokai.py 01 --apply --yes"""
import os, sys, json, base64, re, urllib.request as ur

SITE = 'https://www.ishinazaka.co.jp/wp-json'
PID = 6522
SLUG = 'kakaku-tenka-2026-09'
# 番号: (メディアID, 直前に差し込む目印, 代替テキスト, キャプション, アイキャッチにするか)
GAZOU = {
  '01': (6525, u'<!-- wp:heading {"level":3,"fontSize":"medium"} -->\n<h3 class="wp-block-heading has-medium-font-size">どんな調査か',
         u'価格転嫁率の説明図。コストが1万円上がり、取引先と話し合って値段に乗せられたのが5,750円、会社がかぶったのが4,250円。この場合の価格転嫁率は57.5％。',
         u'上がったコストのうち、値段に乗せられた割合が「価格転嫁率」です。', True),
  '02': (6527, u'<!-- wp:paragraph {"fontSize":"medium"} -->\n<p class="has-medium-font-size">建設と砕石は、半年前より',
         u'業種別の、値上げを認めてもらえた割合。化学72.6％、建設55.9％、砕石など53.7％、トラック運送37.6％。全体の平均は57.5％。',
         u'建設と砕石は真ん中あたり。トラック運送は32業種の中で下から3番目です。', False),
  '03': (6529, u'<!-- wp:paragraph {"fontSize":"medium"} -->\n<p class="has-medium-font-size">国から市町村へと',
         u'発注した役所ごとの、値上げを認めてもらえた割合を、右へ下がる4段の階段で示した図。国59.5％、独立行政法人など55.1％、都道府県53.9％、市町村51.5％。役所との取引の平均は52.7％。',
         u'国から市町村へ、役所が小さくなるほど割合が下がります。', False),
  '04': (6531, u'<!-- wp:heading {"level":3,"fontSize":"medium"} -->\n<h3 class="wp-block-heading has-medium-font-size">まとめ',
         u'石名坂の3つの立場を示した図。ヘルメットと三角コーンの絵に「市の工事を請ける」、砕石の山とショベルの絵に「砕石を売る」、ダンプカーの絵に「運送を頼む」。上に「根拠を見せて、話し合って決める」、下に「頼む側も、頼まれる側も」。',
         u'工事、砕石、運送。石名坂は、頼む側と頼まれる側の両方に立っています。', False),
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
    if x['status'] != 'publish' or x['slug'] != SLUG:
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
    data = {'content': body, 'status': 'publish'}
    if featured: data['featured_media'] = featured
    yobu('/wp/v2/posts/%d' % PID, data)
    y = yobu('/wp/v2/posts/%d?context=edit' % PID)
    assert y['content']['raw'] == body and y['status'] == 'publish'
    if featured: assert y['featured_media'] == featured
    print(u'配置しました。状態は %s のまま。アイキャッチ: %s' % (y['status'], y['featured_media']))
    h = ur.urlopen(ur.Request(y['link'] + '?nc=%d' % os.getpid(), headers={'User-Agent': 'Mozilla/5.0'}), timeout=60).read().decode('utf-8')
    print(u'公開ページ: ' + u'、'.join(u'%s=%s' % (b, (u'見える' if ('wp-image-%d' % GAZOU[b][0]) in h else u'見えない')) for b in bango))
    og = re.search(r'og:image" content="([^"]+)"', h)
    print(u'SNS用の画像: %s' % (og.group(1) if og else u'なし'))

main()
