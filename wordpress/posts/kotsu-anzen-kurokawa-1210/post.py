# -*- coding: utf-8 -*-
u"""article.html を WordPress に「下書き」として登録する。
・鍵は環境変数 IZK_AUTH からしか読まない。標準出力にも出さない
・--apply と --yes の両方がなければ、何も書き込まない
・status は draft 固定。このスクリプトから公開することはできない
・同じスラッグの投稿が既にあれば、新しく作らずに中止する"""
import os, sys, io, json, base64, urllib.request as ur

SITE = 'https://www.ishinazaka.co.jp/wp-json'
SLUG = 'kotsu-anzen-kurokawa-1210'
TITLE = u'【活動報告】交通安全講習会を開催｜黒川地区道路愛護会・盛岡東警察署（令和8年12月10日）'
SEO_TITLE = u'交通安全講習会｜生活道路30km/hと特殊詐欺対策を学ぶ（盛岡）'
SEO_DESC = (u'令和8年12月10日、黒川地区道路愛護会で交通安全講習会を開催。盛岡東警察署見前幹部交番の佐々木所長から、生活道路の法定速度30km/h、'
            u'自転車のヘルメット、飲酒運転の根絶、若い世代にも広がる特殊詐欺の対策を学びました。')
KEY = u'交通安全講習会'
CATS, TAGS = [1, 5], [52, 49, 50, 51, 48]   # 8月の講話の記事と同じ分類。52 交通安全、49 交通安全講話、50 盛岡東警察署、51 黒川地区道路愛護会、48 盛岡

def yobu(p, obj=None):
    q = ur.Request(SITE + p, data=json.dumps(obj).encode('utf-8') if obj is not None else None,
                   method='POST' if obj is not None else 'GET')
    q.add_header('Authorization', 'Basic ' + base64.b64encode(os.environ['IZK_AUTH'].encode()).decode())
    q.add_header('User-Agent', 'Mozilla/5.0')
    if obj is not None:
        q.add_header('Content-Type', 'application/json; charset=utf-8')
    return json.load(ur.urlopen(q, timeout=120))

def main():
    kaku = '--apply' in sys.argv and '--yes' in sys.argv
    here = os.path.dirname(os.path.abspath(__file__))
    body = io.open(os.path.join(here, 'article.html'), encoding='utf-8').read()
    print(u'書き込み: ' + (u'する（下書き）' if kaku else u'しない（確かめるだけ）'))
    print(u'題名: %s（%d字）' % (TITLE, len(TITLE)))
    print(u'検索向けの題名: %d字 ／ 説明文: %d字' % (len(SEO_TITLE), len(SEO_DESC)))
    aru = yobu('/wp/v2/posts?slug=%s&status=publish,draft,pending,future,private&_fields=id,status' % SLUG)
    if aru:
        print(u'同じスラッグの投稿が既にあります（ID %s）。中止します。' % aru[0]['id']); sys.exit(1)
    if not kaku:
        return
    x = yobu('/wp/v2/posts', {'title': TITLE, 'content': body, 'slug': SLUG, 'status': 'draft',
                              'categories': CATS, 'tags': TAGS})
    pid = x['id']
    yobu('/aioseo/v1/post', {'id': pid, 'title': SEO_TITLE, 'description': SEO_DESC,
                             'keyphrases': {'focus': {'keyphrase': KEY}, 'additional': []}})
    y = yobu('/wp/v2/posts/%d?context=edit' % pid)
    c = yobu('/aioseo/v1/post?postId=%d' % pid)['data']['currentPost']
    assert y['status'] == 'draft', y['status']
    assert y['content']['raw'] == body
    assert c['title'] == SEO_TITLE and c['description'] == SEO_DESC, (c['title'], c['description'])
    print(u'下書きを作りました。ID %d ／ 状態 %s' % (pid, y['status']))
    print(u'プレビュー: https://www.ishinazaka.co.jp/?p=%d&preview=true' % pid)

main()
