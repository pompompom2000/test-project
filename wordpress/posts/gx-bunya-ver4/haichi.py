# -*- coding: utf-8 -*-
u"""Geminiで作った画像を、GX分野別投資戦略の解説記事（ID 6548）に配置する。
藤原さんが画像を送ってくれた（「画像プロンプトを出力して」の続き、2026年12月8日）ので作った。
・鍵は環境変数 IZK_AUTH からしか読まない。標準出力にも出さない
・--apply と --yes の両方がなければ、何も書き込まない
・公開中（publish）の記事だけを扱い、状態は publish のまま変えない
・目印の文字列がちょうど1回あることを確かめてから、その直前に差し込む
・差し込んだ部分の外側が一字も変わっていないことを確かめ、読み返し、公開ページも確かめる
使い方: IZK_AUTH=... python3 -I haichi_kokai.py 01 --apply --yes"""
import os, sys, json, base64, re, urllib.request as ur

SITE = 'https://www.ishinazaka.co.jp/wp-json'
PID = 6548
SLUG = 'gx-bunya-betsu-toushi-ver4'
# 番号: (メディアID, 直前に差し込む目印, 代替テキスト, キャプション, アイキャッチにするか)
GAZOU = {
  # 画像を受け取ったら、メディアIDと説明を入れて有効にする。目印は記事の中にちょうど1回ずつあることを確かめ済み（12月22日）
  '01': (6551, u'<!-- wp:heading {"level":3,"fontSize":"medium"} -->\n<h3 class="wp-block-heading has-medium-font-size">そもそも「GX」と、この資料は何か',
         u'国のGX投資戦略がどの仕事に関わるかを示す図。建設、採石、砂利、運送の4つの絵が並び、下に「二酸化炭素を減らしながら、仕事を続ける」。',
         u'建設・採石・砂利・運送。国のGX投資戦略は、この4つの仕事にも関わってきます。', True),
  '02': (6553, u'<!-- wp:heading {"level":3,"fontSize":"medium"} -->\n<h3 class="wp-block-heading has-medium-font-size">建設業：公共工事で「グリーン鉄」を使っていく',
         u'二酸化炭素にだんだんお金がかかる仕組みを、右へ上がる3段の階段で示した図。2026年度は排出量の取引、2028年度は燃料に賦課金、2033年度は排出枠を有料に。最初は軽く、少しずつ引き上げ。',
         u'2028年度からの燃料への賦課金が、ダンプや重機の燃料代に関わってきます。', False),
  '03': (6555, u'<!-- wp:heading {"level":3,"fontSize":"medium"} -->\n<h3 class="wp-block-heading has-medium-font-size">建設業：工事が増えそうな分野',
         u'公共工事でグリーン鉄を使っていく流れを、3つの箱と矢印で示した図。2026年度は道路と河川で試す（これまでに18件）、2027年度は港湾でも試す、2030年度は本格的に使う。グリーン鉄は、つくるときの二酸化炭素を減らした鉄。',
         u'国の公共工事では、2030年度からグリーン鉄を本格的に使う方針です。', False),
  '04': (6557, u'<!-- wp:heading {"level":3,"fontSize":"medium"} -->\n<h3 class="wp-block-heading has-medium-font-size">運送業：トラックの電動化',
         u'壊したコンクリートの2つの行き先を示した図。道路の下地に使う再生砕石と、二酸化炭素を吸わせて石灰石に戻すセメントの原料。間に「取り合いになるかも」、下に「回収と運搬の仕事も生まれる」。',
         u'壊したコンクリートは、再生砕石の原料にも、これからのセメントの原料にもなります。', False),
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
