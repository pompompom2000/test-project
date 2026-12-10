# -*- coding: utf-8 -*-
u"""黒川地区道路愛護会の交通安全講習会（令和8年12月10日）の活動報告。
講義の中身は藤原さんのメモ（12月11日）から。法定速度は内閣府の令和7年交通安全白書、
特殊詐欺の全国の数字は警察庁（令和8年10月末・暫定値、12月4日公表）、相談先は当日配られた岩手県警察のチラシで確かめた。"""
import io, os

def p(t):
    return (u'<!-- wp:paragraph {"fontSize":"medium"} -->\n'
            u'<p class="has-medium-font-size">%s</p>\n<!-- /wp:paragraph -->\n\n' % t)
def h3(t):
    return (u'<!-- wp:heading {"level":3,"fontSize":"medium"} -->\n'
            u'<h3 class="wp-block-heading has-medium-font-size">%s</h3>\n<!-- /wp:heading -->\n\n' % t)
def ul(items, medium=True):
    a = u' {"fontSize":"medium"}' if medium else u''
    c = u' has-medium-font-size' if medium else u''
    li = u''.join(u'<!-- wp:list-item -->\n<li>%s</li>\n<!-- /wp:list-item -->\n' % i for i in items)
    return u'<!-- wp:list%s -->\n<ul class="wp-block-list%s">\n%s</ul>\n<!-- /wp:list -->\n\n' % (a, c, li)
def table(head, rows, cap):
    th = u''.join(u'<th>%s</th>' % x for x in head)
    tr = u''.join(u'<tr>%s</tr>' % u''.join(u'<td>%s</td>' % x for x in r) for r in rows)
    return (u'<!-- wp:table {"fontSize":"medium"} -->\n'
            u'<figure class="wp-block-table has-medium-font-size"><table><thead><tr>%s</tr></thead>'
            u'<tbody>%s</tbody></table><figcaption class="wp-element-caption">%s</figcaption></figure>\n'
            u'<!-- /wp:table -->\n\n' % (th, tr, cap))
def a(href, text, ext=False):
    return u'<a href="%s"%s>%s</a>' % (href, u' target="_blank" rel="noopener"' if ext else u'', text)

S = u'https://www.ishinazaka.co.jp/'
HAKUSHO = u'https://www8.cao.go.jp/koutu//taisaku/r07kou_haku/zenbun/genkyo/topics/topic_1.html'
NPA = u'https://www.npa.go.jp/bureau/safetylife/sos47/new-topics/261204/01.html'
AUG = S + u'kotsu-anzen-kowa-kurokawa-2026/'

b = u''
b += p(u'令和8年12月10日（木）17時30分から、黒川地区道路愛護会で<strong>交通安全講習会</strong>を開催しました。講師は、岩手県盛岡東警察署 見前幹部交番の佐々木所長です。')
b += p(u'自転車のヘルメット、飲酒運転の根絶、9月から変わった生活道路の速度、そして<strong>特殊詐欺の対策</strong>まで、幅広くお話しいただきました。この記事では、その要点をご報告します。')
b += p(u'黒川地区道路愛護会の講習は、' + a(AUG, u'8月6日の交通安全講話') + u'に続いて今年2回目です。ダンプや配達の車で毎日地域の道路を走る石名坂にとって、<strong>日々の運転を見直す大切な機会</strong>になりました。')

b += h3(u'生活道路は「標識がなければ30km/h」に')
b += p(u'講義でまず取り上げられたのが、道路交通法施行令の改正です。<strong>2026年（令和8年）9月1日から</strong>、標識のない生活道路の最高速度（法定速度）が、これまでの60km/hから<strong>30km/h</strong>に引き下げられました。')
b += p(u'ここでいう生活道路とは、<strong>中央線や車線の区切り、中央分離帯がない道路</strong>のことです。住宅街の細い道や、集落の中の道の多くが当てはまります。')
b += table([u'道路', u'標識がないときの最高速度'], [
    [u'中央線・車線の区切り・中央分離帯のない一般道路（生活道路）', u'<strong>30km/h</strong>（9月1日から）'],
    [u'中央線や車線の区切りがある一般道路', u'60km/h（これまでどおり）'],
    [u'速度の標識がある道路', u'標識の速度（たとえば40km/hの標識なら40km/h）'],
], u'出典：内閣府「令和7年交通安全白書」生活道路の法定速度の見直しについて')
b += p(u'背景には、生活道路では歩行者と車の通る場所が分かれていないことが多く、車の速度が高いと事故の危険が大きくなる、という事情があります。<strong>「標識がないから60km/hまで出せる」は、もう通用しません。</strong>')

b += h3(u'自転車もヘルメットで頭を守る')
b += p(u'自転車に乗るときのヘルメットの大切さについても、お話がありました。自転車のヘルメットは、2023年4月から<strong>年齢を問わず、かぶるよう努めること</strong>とされています。事故のとき、頭を守れるかどうかが命にかかわることから、家族ぐるみで習慣にしてほしい、という呼びかけでした。')

b += h3(u'飲酒運転は、しない・させない')
b += p(u'飲酒運転の根絶も、あらためて強く呼びかけられました。飲酒運転は、運転した本人だけでなく、<strong>車や自転車を貸した人、お酒を出した人、同乗した人</strong>も処罰の対象になります。罰則の重さや県内の検挙の状況は、' + a(AUG, u'8月の講話の記事') + u'でもご紹介しています。')

b += h3(u'特殊詐欺は「お年寄りだけの犯罪」ではない')
b += p(u'講義の後半では、特殊詐欺の対策を取り上げていただきました。SNSが広がったことで、特殊詐欺はお年寄りを狙う犯罪ではなくなり、<strong>若い世代が被害にあうケースが多く見られる</strong>とのお話でした。いくつもの事例を挙げながら、<strong>家族でも話し合ってほしい</strong>と呼びかけられました。')
b += p(u'全国の数字を見ても、被害は増えています。警察庁によると、令和8年10月末までの特殊詐欺は<strong>36,931件、被害額は2,864.2億円</strong>で、前の年の同じ時期より15.4％増えました。手口別では、SNSで知り合った相手から投資に誘われる「SNS型投資詐欺」が1,041.5億円、警察官を名乗る「ニセ警察詐欺」が970.8億円と、この2つが大きな割合を占めています。')
b += p(u'当日配られた岩手県警察のチラシには、<strong>「すべて詐欺です！」</strong>として、こんな言葉が並んでいました。')
b += ul([u'「今日中」「今すぐに！」と<strong>急がせる</strong>言葉',
         u'「あなたを逮捕する」と<strong>脅す</strong>言葉',
         u'「必ず儲かる」「あなたのため」という<strong>甘い</strong>言葉',
         u'「電子マネーで支払いを」「ATMで操作して」と<strong>お金を動かさせる</strong>言葉',
         u'「君だけが頼り」「2人の秘密」と<strong>優しさにつけこむ</strong>言葉'])
b += p(u'チラシには、<strong>「＋」から始まる電話番号の多くは詐欺</strong>だという注意もありました。また、SNSで見かけた「高額報酬」のアルバイトに応募して、強盗や詐欺に加わってしまう例（いわゆる闇バイト）にも触れ、悩んでいる人はすぐに警察に相談してほしい、と書かれています。')
b += p(u'佐々木所長からは、<strong>特殊詐欺は意外と身近な犯罪</strong>であり、おかしいと思ったら一人で思い詰めずに相談してほしい、というお話がありました。')

b += h3(u'困ったときの相談先')
b += table([u'こんなとき', u'連絡先'], [
    [u'詐欺かもしれない、どうしたらいいか分からない', u'警察相談ダイヤル <strong>#9110</strong>'],
    [u'いま事件・事故が起きている', u'<strong>110番</strong>'],
    [u'固定電話・ひかり電話で、海外からの電話を止めたい', u'国際電話不取扱受付センター 0120-210-364（無料）'],
], u'出典：岩手県警察のチラシ（講習会で配布）')
b += p(u'チラシでは、警察庁が勧める特殊詐欺対策アプリ（無料）を、自分だけでなく両親や子ども、孫のスマートフォンにも入れておくことも勧めていました。')

b += h3(u'石名坂として')
b += p(u'石名坂では、ダンプでの運搬や砕石の配達で、毎日たくさんの車が地域の道路を走っています。生活道路の30km/hは、住宅街の現場やお客様のお宅への配達で、まさに私たちが通る道の話です。今回の内容を社内の安全運転の指導にも取り入れ、<strong>大きな車ほど、ゆっくり、よく見て</strong>を徹底していきます。')
b += p(u'特殊詐欺の話も、社員とその家族で共有します。ご多忙のなか講師をお務めいただいた盛岡東警察署 見前幹部交番の佐々木所長、ご参加いただいた黒川地区道路愛護会の皆様に、あらためて御礼申し上げます。')

b += h3(u'まとめ')
b += ul([u'令和8年12月10日、黒川地区道路愛護会で交通安全講習会を開催しました。講師は盛岡東警察署 見前幹部交番の佐々木所長です',
         u'9月1日から、標識のない生活道路の最高速度は30km/hになりました',
         u'自転車のヘルメットと、飲酒運転の根絶をあらためて確認しました',
         u'特殊詐欺は若い世代も被害にあう身近な犯罪です。家族で話し合い、困ったら<strong>#9110</strong>へ'])
b += p(u'<small>※本稿の講義内容は令和8年12月10日の講習会でのお話をまとめたものです。全国の特殊詐欺の数字は、警察庁が公表した令和8年10月末時点の暫定値です。</small>')

b += h3(u'参考・出典')
b += ul([a(HAKUSHO, u'内閣府「令和7年交通安全白書」生活道路の法定速度の見直しについて', True),
         a(NPA, u'警察庁「令和8年10月末における特殊詐欺の認知・検挙状況等について（暫定値）」（2026年12月4日）', True),
         u'岩手県警察「すべて詐欺です！」チラシ（講習会で配布）',
         a(AUG, u'【活動報告】交通安全講話を開催｜黒川地区道路愛護会・盛岡東警察署（令和8年8月6日）')], medium=False)

HERE = os.path.dirname(os.path.abspath(__file__))
tail = io.open(os.path.join(HERE, 'tail.html'), encoding='utf-8').read()
io.open(os.path.join(HERE, 'article.html'), 'w', encoding='utf-8').write(b + tail)
print(u'書き出しました', len(b + tail))
