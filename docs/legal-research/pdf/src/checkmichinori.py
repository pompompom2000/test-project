#!/usr/bin/env python3
"""説明用PDF（2024年から2030年への道のり）の常設チェック。

    python3 checkmichinori.py

src/ で実行する。HTMLとPDFの両方を見て、過去に実際に起きた崩れを検出する。
"""
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
HTML = HERE / "michinori.html"
GEN = HERE / "gen_michinori.py"
PDF = HERE.parent / "2024年から2030年への道のり.pdf"

NG = []


def ng(label, detail):
    NG.append(f"{label}: {detail}")


def strip_tags(x):
    return re.sub(r"<[^>]+>", "", x)


html = HTML.read_text(encoding="utf-8")
gen = GEN.read_text(encoding="utf-8")

# 1. 表紙の法令基準日とフッターの日付が一致するか（2026-12-25 にずれた実績あり）
cover = re.search(r"法令基準日.*?<strong>([0-9]+年[0-9]+月[0-9]+日)</strong>", html, re.S)
footer = re.search(r"([0-9]+年[0-9]+月[0-9]+日)</span>", gen) or re.search(
    r"([0-9]+年[0-9]+月[0-9]+日)", gen
)
if not cover:
    ng("日付", "表紙の法令基準日が見つからない")
elif not footer:
    ng("日付", "gen_michinori.py のフッター日付が見つからない")
elif cover.group(1) != footer.group(1):
    ng("日付", f"表紙 {cover.group(1)} とフッター {footer.group(1)} が不一致")

# 2. 各PARTの節番号が 1 から連番か（節を挿入したとき飛んだ実績あり）
for i, blk in enumerate(re.split(r'<div class="part">', html)[1:]):
    nums = [int(m) for m in re.findall(r"<h2>(\d+)[\u3000 ]", blk)]
    if nums != list(range(1, len(nums) + 1)):
        ng("節番号", f"PART {i} が {nums}")

# 3. SVGの折れ線パスに fill 指定があるか（無いと囲む領域が黒く塗られる）
for fig in re.finditer(r"<svg\b.*?</svg>", html, re.S):
    body = fig.group(0)
    figno = "?"
    before = html[: fig.start()]
    m = re.findall(r'<div class="figno">(.*?)</div>', before, re.S)
    if m:
        figno = strip_tags(m[-1]).strip()[:12]
    # fill="none" を持つ <g> が開いている区間を求める
    open_spans = []
    depth_stack = []
    for t in re.finditer(r"<g\b([^>]*)>|</g>", body):
        if t.group(0) == "</g>":
            if depth_stack:
                start, has_fill = depth_stack.pop()
                if has_fill:
                    open_spans.append((start, t.end()))
        else:
            depth_stack.append((t.start(), 'fill="none"' in (t.group(1) or "")))
    for start, has_fill in depth_stack:  # 閉じていない <g>
        if has_fill:
            open_spans.append((start, len(body)))
    for pth in re.finditer(r"<path\b([^>]*)>", body):
        attrs = pth.group(1)
        d = re.search(r'd="([^"]*)"', attrs)
        if not d or len(re.findall(r"[LlHhVv]", d.group(1))) < 2:
            continue  # 直線は囲む面積がないので対象外
        if "fill=" in attrs:
            continue
        if any(a <= pth.start() < b for a, b in open_spans):
            continue
        ng("SVG", f'{figno} の折れ線パスに fill="none" がない（{d.group(1)[:40]}）')

# 4. 社内限りの表現が残っていないか
for word, why in [
    ("【要確認】", "作業用タグ"),
    ("docs/legal-research", "社内リポジトリのパス"),
    ("当社", "自社目線の語（「自社」は可）"),
]:
    if word in strip_tags(html):
        ng("社外配布", f"{why}「{word}」が残っている")

# 5. 本文が参照する図番号が実在するか
defined = set(re.findall(r'<div class="figno">図(\d+)', html))
for ref in set(re.findall(r"図(\d+)", strip_tags(html))):
    if ref not in defined:
        ng("図版", f"本文が図{ref}を参照しているが、その図がない")

# 6. PDF側：ページ数と、HTMLのh1がすべて出ているか
if not PDF.exists():
    ng("PDF", f"{PDF.name} がない（先に gen_michinori.py を実行）")
else:
    import pypdfium2 as pdfium

    doc = pdfium.PdfDocument(str(PDF))
    text = "".join(
        doc[i].get_textpage().get_text_range() for i in range(len(doc))
    )
    flat = re.sub(r"\s", "", text)
    for h1 in re.findall(r"<h1>(.*?)</h1>", html, re.S):
        plain = re.sub(r"\s", "", strip_tags(h1))
        if plain and plain not in flat:
            ng("PDF", f"見出し「{plain[:24]}」がPDFに出ていない")
    print(f"PDF: 全 {len(doc)} ページ")

print(f"図版: {len(defined)} 点")
if NG:
    print(f"\n要修正 {len(NG)} 件")
    for x in NG:
        print("  NG " + x)
    sys.exit(1)
print("\n異常なし")
