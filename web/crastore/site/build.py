#!/usr/bin/env python3
"""株式会社Crastore 複数ページ版ホームページのビルド

src/ の共通部品（CSS・ヘッダー・フッター・JS）と src/pages/*.html の本文を組み合わせて、
  dist/wp-<slug>.html     … WordPressの「カスタムHTML」ブロックに貼り付ける完成品
  preview/<slug>.html     … ブラウザで直接開いて確認するためのプレビュー（ページ間リンクもローカルで動く）
を書き出す。共通部分を直したら、このスクリプトを実行して全ページを作り直す。

  python3 build.py
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
DIST = ROOT / "dist"
PREVIEW = ROOT / "preview"

SITE = "https://crastore.xyz"
FORM = "https://staffpro.jp/"
LINE = "https://lin.ee/qeO2S0T"
LINE_IMG = "https://scdn.line-apps.com/n/line_add_friends/btn/ja.png"
INSTAGRAM = "https://www.instagram.com/crastore_inc/"
TEL = "050-3700-3996"
TEL_LINK = "tel:05037003996"
HOURS = "受付 9:00〜17:00"
NEW_WIN = '<span class="sr-only">（別ウィンドウで開きます）</span>'

# ページの定義。slug は WordPress の固定ページの「URLスラッグ」と一致させる
PAGES = [
    dict(key="home", slug="", nav=None, name="ホーム",
         title="大阪の給湯器交換・設備工事・大工工事｜株式会社Crastore",
         desc="大阪の給湯器交換・トイレやキッチンなど設備の取り替え、大工工事なら株式会社Crastore（クラストア）。リフォーム・修繕など建物のことは何でもご相談ください。写真1枚から無料でお見積りします。"),
    dict(key="equipment", slug="equipment", nav="給湯器・設備", name="給湯器・設備の交換",
         title="給湯器交換・トイレ・キッチン・浴室など設備の取り替え｜大阪の株式会社Crastore",
         desc="大阪の給湯器交換、トイレ・キッチン・浴室・洗面台・水栓など設備の取り替えなら株式会社Crastore。給湯器の型番シールの写真を送るだけでお見積りします。見積り無料。",
         service="給湯器・住宅設備の交換"),
    dict(key="carpentry", slug="carpentry", nav="大工工事", name="大工工事",
         title="大工工事（間取り変更・造作棚・建具・床）｜大阪の株式会社Crastore",
         desc="大阪の大工工事なら株式会社Crastore。間取りの変更、造作棚・収納、ドアや建具の交換・調整、床の張り替えと下地補修、店舗の造作まで。棚ひとつからご相談ください。見積り無料。",
         service="大工工事"),
    dict(key="building", slug="building", nav="リフォーム・修繕", name="リフォーム・修繕",
         title="リフォーム・修繕（内装・外壁・屋根・原状回復）｜大阪の株式会社Crastore",
         desc="大阪のリフォーム・修繕なら株式会社Crastore。クロス・床、外壁・塗装、屋根・雨漏り、原状回復、部分補修、店舗の内装まで、建物のことは何でもご相談ください。見積り無料。",
         service="リフォーム・修繕"),
    dict(key="fire-insurance", slug="fire-insurance", nav=None, name="火災保険を使った修繕",
         title="火災保険を使った修繕（台風・雨漏り）｜大阪の株式会社Crastore",
         desc="台風・大雨・雪などで壊れた屋根・外壁・雨樋の修繕。保険金を決めるのは保険会社です。株式会社Crastoreは被害調査と、事実に基づく写真・所見・修理見積書の作成、施工を行います。成功報酬はいただきません。",
         service="火災保険を活用した建物の修繕"),
    dict(key="rust-proofing", slug="rust-proofing", nav=None, name="錆止め",
         title="錆止め工事 5,500円/㎡（税別）｜錆を変化させて再発を抑える｜株式会社Crastore",
         desc="塗装の下塗りではなく、錆そのものを変化させて再発を抑える錆止め。鉄骨階段・手すり・門扉・トタン屋根などに。錆止めだけのご依頼OK。1㎡あたり5,500円（税込6,050円）。大阪の株式会社Crastore。",
         service="錆止め施工"),
    dict(key="deodorize", slug="deodorize", nav=None, name="室内の除菌・消臭",
         title="室内の除菌・消臭（タバコ・ペット・カビの臭い）｜大阪の株式会社Crastore",
         desc="壁紙や床に染みついたタバコ・ペット・カビの臭い、退去後や長く閉め切った部屋の除菌・消臭。原因と建材の状態を確認して方法をご提案し、必要に応じて内装工事と組み合わせます。大阪の株式会社Crastore。",
         service="室内の除菌・消臭"),
    dict(key="ship-interior", slug="ship-interior", nav=None, name="船の内装工事",
         title="船の内装工事・船室リフォーム｜大阪の株式会社Crastore",
         desc="船の内装工事・船室のリフォームなら大阪の株式会社Crastore。床・壁・天井の張り替え、収納の取り付け、部分補修から船の外部の工事まで。湿気・揺れ・狭い空間など船ならではの条件に合わせて施工します。",
         service="船の内装工事・船室のリフォーム"),
    dict(key="company", slug="company", nav="会社概要", name="会社概要",
         title="会社概要｜株式会社Crastore（大阪市中央区）",
         desc="株式会社Crastore（クラストア）の会社概要。大阪市中央区北久宝寺町の建設会社です。給湯器・設備の交換、大工工事、リフォーム・修繕など、建物のことを幅広くお引き受けしています。"),
    dict(key="contact", slug="contact", nav="お問い合わせ", name="お問い合わせ",
         title="お問い合わせ・無料見積り｜株式会社Crastore",
         desc="株式会社Crastoreへのお問い合わせ。フォーム（24時間受付）・お電話・LINEで、写真1枚からご相談いただけます。相談・現地調査・お見積りまで無料です。"),
]
BY_KEY = {p["key"]: p for p in PAGES}

# 各ページの英字見出し（ページ上部に大きく表示）
EN = {"equipment": "EQUIPMENT", "carpentry": "CARPENTRY", "building": "REFORM", "fire-insurance": "INSURANCE", "ship-interior": "MARINE",
      "rust-proofing": "RUST PROOFING", "deodorize": "DEODORIZE", "company": "COMPANY", "contact": "CONTACT"}

# ▼写真：WordPressの「メディア」にアップロードした画像のURLを入れると、その場所に写真が入ります。
#   空のままなら、写真の代わりにデザインされた図版を表示します（空白にはなりません）。
#   hero は複数枚入れると自動でスライドショーになります（3〜5枚、横長がおすすめ）。
PHOTOS = {
    "hero": [],
    "equipment": "",   # トップの大きな枠（給湯器・設備）
    "carpentry": "",   # トップの大きな枠（大工工事）
    "building": "",
    "ship-interior": "",
    "rust-proofing": "",
    "deodorize": "",
    "fire-insurance": "",
    "company": "",
    # 各ページの工事タイル（equipment-1〜6、carpentry-1〜6、building-1〜6、ship-interior-1〜6、rust-proofing-1〜6、deodorize-1〜6、fire-insurance-1〜6）
    # 例: "building-1": "https://crastore.xyz/wp-content/uploads/2026/12/naisou.jpg",
}

# ▼お知らせ（新しいものを上に）。(日付, 区分, 本文, リンク先ページのキー or None)
NEWS = [
    ("2026.12", "お知らせ", "ホームページをリニューアルしました。", None),  # 要確認: 公開日に合わせて日付を変更
    ("2026.11", "新サービス", "錆止め施工を始めました（5,500円／㎡・税込6,050円）。", "rust-proofing"),  # 要確認: 開始日
]

# ▼施工事例（写真がそろったら追加）。1件あると、トップページに「施工事例」欄が自動で表示されます。
#   dict(photo="画像URL", tag="建築", title="〇〇市 戸建て 外壁の補修", meta=["外壁補修", "大阪府〇〇市"])
WORKS = []

ICONS = {
    "equipment": '<rect x="6" y="3" width="12" height="15" rx="2"/><path d="M12 7c1.6 1.7 2 2.7 2 3.7a2 2 0 0 1-4 0c0-1 .5-2 2-3.7z"/><path d="M9 21v-3M15 21v-3"/>',
    "carpentry": '<path d="M13 3h5l3 3v3h-3l-2-2"/><path d="M15 7L5 17a2.1 2.1 0 0 0 3 3l10-10"/>',
    "tank": '<rect x="7" y="3" width="10" height="18" rx="5"/><path d="M10 9h4M10 13h4"/>',
    "toilet": '<path d="M6 3h6v7H6z"/><path d="M4 10h14c0 4-3 6-6 6H9l-1 5h6"/>',
    "kitchen": '<path d="M7 21V9a4 4 0 0 1 8 0v1"/><path d="M13 10h4"/><path d="M4 21h16"/>',
    "bath": '<path d="M3 12h18v3a4 4 0 0 1-4 4H7a4 4 0 0 1-4-4z"/><path d="M6 12V6a2 2 0 0 1 4 0"/><path d="M7 19l-1 2M17 19l1 2"/>',
    "basin": '<path d="M4 11h16a8 8 0 0 1-16 0z"/><path d="M12 11V5h3"/>',
    "layout": '<rect x="3" y="4" width="18" height="16"/><path d="M12 4v7M12 15v5M3 12h6"/>',
    "shelf": '<path d="M4 4v16M20 4v16M4 9h16M4 15h16"/>',
    "door": '<path d="M6 21V3h12v18"/><path d="M4 21h16"/><circle cx="15" cy="12" r="1"/>',
    "floor": '<path d="M3 17l9 4 9-4-9-4z"/><path d="M7.5 15l9 4M12 13l-4.5 2"/>',
    "room": '<rect x="3" y="5" width="18" height="14"/><path d="M3 12h18M10 5v7"/>',
    "store": '<path d="M4 9l1.5-5h13L20 9"/><path d="M4 9a2.7 2.7 0 0 0 5.3 0 2.7 2.7 0 0 0 5.4 0 2.7 2.7 0 0 0 5.3 0"/><path d="M5 11v9h14v-9"/>',
    "roller": '<rect x="4" y="3" width="14" height="5" rx="1"/><path d="M18 5h2v5h-8v3"/><rect x="10.5" y="13" width="3" height="8" rx="1"/>',
    "wallpaper": '<path d="M5 3h10l4 4v14H5z"/><path d="M15 3v4h4"/><path d="M9 11h6M9 15h6"/>',
    "roof": '<path d="M2 12l10-8 10 8"/><path d="M12 12c1.5 1.8 2 3 2 4a2 2 0 0 1-4 0c0-1 .5-2.2 2-4z"/>',
    "key": '<circle cx="8" cy="12" r="4"/><path d="M12 12h9M18 12v3M21 12v2"/>',
    "wrench": '<path d="M15 4a4 4 0 0 0-4.7 5.3L4 15.6 8.4 20l6.3-6.3A4 4 0 0 0 20 9l-2.5 2.5-3-3L17 6a4 4 0 0 0-2-2z"/>',
    "building": '<path d="M3 11l9-7 9 7"/><path d="M5 9.5V20h14V9.5"/><path d="M10 20v-6h4v6"/>',
    "ship-interior": '<path d="M2 15h20l-3 5H5z"/><path d="M12 3v12"/><path d="M12 4l7 8h-7"/>',
    "rust-proofing": '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M8.5 12l2.5 2.5 4.5-5"/>',
    "deodorize": '<path d="M12 3l1.8 4.2L18 9l-4.2 1.8L12 15l-1.8-4.2L6 9l4.2-1.8z"/><path d="M18 14.5l.9 2.1 2.1.9-2.1.9-.9 2.1-.9-2.1-2.1-.9 2.1-.9z"/>',
    "fire-insurance": '<path d="M12 3a9 9 0 0 1 9 9H3a9 9 0 0 1 9-9z"/><path d="M12 12v6.5a2 2 0 0 0 4 0"/>',
}


def url(key):
    p = BY_KEY[key]
    return f"{SITE}/{p['slug']}/" if p["slug"] else f"{SITE}/"


def icon(name):
    return ('<span class="svc-icon" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</svg></span>')


def photo(key, alt="", label=None, ic_name=None):
    """写真があれば写真、なければアイコンの図版"""
    src = PHOTOS.get(key) or ""
    if src:
        return f'<figure class="ph"><img src="{src}" alt="{alt}" loading="lazy"></figure>'
    base = ic_name or (key if key in ICONS else key.rsplit("-", 1)[0])
    ic = ICONS.get(base, ICONS["building"])
    label = EN.get(key, "") if label is None else label
    lab = f"<span>{label}</span>" if label else ""
    return ('<figure class="ph ph-empty" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round">{ic}</svg>{lab}</figure>')


def tile(key, title, sub, ic_name=None):
    """工事名を大きく見せる写真タイル"""
    return (f'<div class="tile reveal">{photo(key, title, "", ic_name)}'
            f'<h3>{title}</h3><p>{sub}</p></div>')


def hero_slides():
    imgs = PHOTOS["hero"]
    if not imgs:
        return ""
    n, per = len(imgs), 6
    total = n * per
    fade = 1.5 / total * 100
    show = per / total * 100
    css = (f"#crastore-lp .hero-slides span{{animation:clFade {total}s infinite}}"
           f"@keyframes clFade{{0%{{opacity:0}}{fade:.2f}%{{opacity:1}}{show:.2f}%{{opacity:1}}{show + fade:.2f}%{{opacity:0}}100%{{opacity:0}}}}")
    css += "".join(f"#crastore-lp .hero-slides span:nth-child({i + 1}){{animation-delay:{i * per}s}}" for i in range(n))
    spans = "".join(f'<span style="background-image:url(\'{u}\')"></span>' for u in imgs)
    return f'<style>{css}</style><div class="hero-slides" aria-hidden="true">{spans}</div>'


def news():
    rows = []
    for date, cat, text, key in NEWS:
        body = f'<a href="{url(key)}">{text}</a>' if key else text
        rows.append(f'        <li><time>{date}</time><span class="cat-tag">{cat}</span><p>{body}</p></li>')
    return "\n".join(rows)


def works():
    if not WORKS:
        return "<!-- 施工事例：build.py の WORKS に追加すると、ここに表示されます -->"
    cards = []
    for w in WORKS:
        meta = "".join(f"<span>{m}</span>" for m in w.get("meta", []))
        cards.append(f'''        <article class="case reveal"><img src="{w["photo"]}" alt="{w["title"]}" loading="lazy">
          <p class="case-tag">{w["tag"]}</p><h3>{w["title"]}</h3><p class="case-meta">{meta}</p></article>''')
    return f'''<section class="soft" id="works" aria-labelledby="worksTitle">
    <div class="wrap">
      <p class="sec-label">Works</p>
      <h2 class="sec-title" id="worksTitle">施工事例</h2>
      <div class="case-grid">
{chr(10).join(cards)}
      </div>
    </div>
  </section>'''


def toc(body):
    """下層ページ：見出しから「このページの内容」リンクを自動で作る"""
    items = re.findall(r'<section[^>]*\bid="([a-z-]+)"[^>]*>\s*<div class="wrap">\s*<p class="sec-label">[^<]*</p>\s*<h2 class="sec-title"[^>]*>(.*?)</h2>', body, re.S)
    items = [(i, re.sub(r"<[^>]+>", "", t)) for i, t in items if i not in ("contact", "top")]
    if len(items) < 2:
        return ""
    links = "".join(f'<li><a href="#{i}">{t}</a></li>' for i, t in items)
    return f'<nav class="toc" aria-label="このページの内容"><div class="wrap"><p class="toc-h">CONTENTS</p><ol>{links}</ol></div></nav>'


def line_cta(text="ちょっと聞きたいだけなら、LINEでも気軽にどうぞ。"):
    return (f'<p class="line-cta"><span>{text}</span><a href="{LINE}" target="_blank" rel="noopener">'
            f'<img src="{LINE_IMG}" alt="LINEで友だち追加" height="36" border="0"></a></p>')


def sec_cta(label):
    return (f'<div class="sec-cta">\n        <a class="btn-primary" href="{FORM}" target="_blank" rel="noopener">{label}{NEW_WIN}</a>\n'
            f'        {line_cta()}\n      </div>')


def cta_band(title, lead):
    return f'''<section class="contact" id="contact" aria-labelledby="contactTitle">
    <div class="wrap">
      <p class="sec-label">Contact</p>
      <h2 class="sec-title" id="contactTitle">{title}</h2>
      <p class="sec-lead">{lead}</p>
      <div class="contact-actions">
        <a class="btn-primary" href="{FORM}" target="_blank" rel="noopener">写真を送って無料見積り{NEW_WIN}</a>
        <a class="contact-tel" href="{TEL_LINK}">
          <span class="num">{TEL}</span>
          <span class="hours">{HOURS}</span>
        </a>
      </div>
      {line_cta("LINEでも気軽にどうぞ。")}
      <p class="cta-note">
        <span><span class="ck" aria-hidden="true">✓</span>24時間受付</span>
        <span><span class="ck" aria-hidden="true">✓</span>見積りまで無料</span>
        <span><span class="ck" aria-hidden="true">✓</span>お断りOK</span>
      </p>
    </div>
  </section>'''


RELATED_TEXT = {
    "equipment": "給湯器・トイレ・キッチン・浴室",
    "carpentry": "間取り変更・造作・建具・床",
    "building": "内装・外壁・屋根・原状回復",
    "fire-insurance": "台風・雨漏りの被害の修繕",
    "ship-interior": "船室の床・壁・天井、外部の工事",
    "rust-proofing": "5,500円／㎡（税込6,050円）",
    "deodorize": "タバコ・ペット・カビの臭い",
}


def related(current):
    keys = [k for k in ("equipment", "carpentry", "building", "fire-insurance", "rust-proofing", "deodorize", "ship-interior") if k != current]
    items = "\n".join(
        f'        <a href="{url(k)}">{icon(k)}<span>{BY_KEY[k]["name"]}<small>{RELATED_TEXT[k]}</small></span></a>'
        for k in keys)
    return f'''<section class="related-sec" aria-labelledby="relTitle">
    <div class="wrap">
      <p class="sec-label">Other Services</p>
      <h2 class="sec-title" id="relTitle">建物のことは、まとめてどうぞ</h2>
      <div class="related">
{items}
      </div>
    </div>
  </section>'''


def flow():
    return f'''<section id="flow" aria-labelledby="flowTitle">
    <div class="wrap">
      <p class="sec-label">Flow</p>
      <h2 class="sec-title" id="flowTitle">ご依頼の流れ</h2>
      <ol class="steps3">
        <li class="reveal"><span>01</span><b>写真を送る</b><small>フォーム・LINE・電話</small></li>
        <li class="reveal"><span>02</span><b>現地調査・見積り</b><small>ここまで無料</small></li>
        <li class="reveal"><span>03</span><b>施工・お引き渡し</b><small>ご納得いただいてから着工</small></li>
      </ol>
    </div>
  </section>'''


def header(page):
    links = []
    for p in PAGES:
        if not p["nav"]:
            continue
        cur = ' aria-current="page"' if p["key"] == page["key"] else ""
        links.append(f'      <a href="{url(p["key"])}"{cur}>{p["nav"]}</a>')
    return f'''<header class="cl-header">
  <div class="wrap header-inner">
    <a href="{SITE}/" class="logotype" aria-label="株式会社Crastore ホーム">CRA<span class="s">S</span>TORE</a>
    <button class="menu-btn" id="clMenuBtn" type="button" aria-label="メニューを開く" aria-expanded="false" aria-controls="clGnav"><span></span><span></span><span></span></button>
    <nav class="gnav" id="clGnav" aria-label="メインメニュー">
{chr(10).join(links)}
      <a class="head-tel" href="{TEL_LINK}">
        <span class="num">{TEL}</span>
        <span class="sub">{HOURS}</span>
      </a>
      <a class="btn-cta" href="{FORM}" target="_blank" rel="noopener">無料見積り{NEW_WIN}</a>
    </nav>
  </div>
</header>'''


def footer():
    nav = "\n".join(f'      <a href="{url(p["key"])}">{p["name"]}</a>' for p in PAGES)
    return f'''<footer class="cl-footer">
  <div class="wrap footer-inner">
    <div>
      <p class="logotype">CRA<span class="s">S</span>TORE</p>
      <p class="footer-info">
        株式会社Crastore（クラストア）<br>
        〒541-0057 大阪市中央区北久宝寺町2-6-10-404<br>
        TEL <a href="{TEL_LINK}">{TEL}</a>（{HOURS}）<br>
        Instagram <a href="{INSTAGRAM}" target="_blank" rel="noopener">@crastore_inc</a>
      </p>
      <p class="footer-copy">&copy; <span id="clYear">2026</span> 株式会社Crastore</p>
    </div>
    <nav class="footer-nav" aria-label="フッターメニュー">
{nav}
    </nav>
  </div>
</footer>

<!-- スマホ用の追従ボタン（電話 / LINE / 見積り） -->
<div class="sticky-cta">
  <a class="s-tel" href="{TEL_LINK}">電話で相談<span class="sub">{TEL}</span></a>
  <a class="s-line" href="{LINE}" target="_blank" rel="noopener">LINE<span class="sub">気軽に相談</span></a>
  <a class="s-form" href="{FORM}" target="_blank" rel="noopener">無料見積り<span class="sub">写真を送る・24時間</span></a>
</div>'''


ORG = {
    "@type": "GeneralContractor",
    "@id": f"{SITE}/#org",
    "name": "株式会社Crastore",
    "alternateName": "株式会社クラストア",
    "url": f"{SITE}/",
    "telephone": "+81-50-3700-3996",
    "sameAs": [INSTAGRAM],
    "address": {
        "@type": "PostalAddress",
        "streetAddress": "北久宝寺町2-6-10-404",
        "addressLocality": "大阪市中央区",
        "addressRegion": "大阪府",
        "postalCode": "541-0057",
        "addressCountry": "JP",
    },
    "areaServed": {"@type": "AdministrativeArea", "name": "大阪府"},
}


def jsonld(page):
    if page["key"] == "home":
        org = dict(ORG)
        org["description"] = page["desc"]
        org["openingHoursSpecification"] = [{
            "@type": "OpeningHoursSpecification",
            "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"],
            "opens": "09:00", "closes": "17:00"}]
        data = {"@context": "https://schema.org", **org}
    else:
        graph = []
        if page.get("service"):
            svc = {"@type": "Service", "name": page["service"], "description": page["desc"],
                   "areaServed": ORG["areaServed"], "provider": ORG, "url": url(page["key"])}
            if page["key"] == "rust-proofing":
                svc["offers"] = {"@type": "Offer", "priceSpecification": {
                    "@type": "UnitPriceSpecification", "price": 5500, "priceCurrency": "JPY",
                    "unitText": "㎡", "valueAddedTaxIncluded": False}}
            graph.append(svc)
        elif page["key"] == "company":
            graph.append(ORG)
        graph.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "ホーム", "item": f"{SITE}/"},
            {"@type": "ListItem", "position": 2, "name": page["name"], "item": url(page["key"])}]})
        data = {"@context": "https://schema.org", "@graph": graph}
    return json.dumps(data, ensure_ascii=False, indent=2)


def crumb(page):
    en = EN.get(page["key"])
    big = f'<p class="hero-en" aria-hidden="true">{en}</p>' if en else ""
    bg = ""
    if PHOTOS.get(page["key"]):
        bg = f'<div class="sub-bg" aria-hidden="true" style="background-image:url(\'{PHOTOS[page["key"]]}\')"></div>'
    return bg + big + (f'<nav class="crumb" aria-label="パンくずリスト"><a href="{SITE}/">ホーム</a>'
            f'<span aria-hidden="true">›</span><span>{page["name"]}</span></nav>')


def expand(body, page):
    """本文中の {{...}} を部品に置き換える"""
    def rep(m):
        name, _, arg = m.group(1).partition(":")
        args = arg.split("||") if arg else []
        if name == "url":
            return url(args[0])
        if name == "icon":
            return icon(args[0])
        if name == "form":
            return FORM
        if name == "newwin":
            return NEW_WIN
        if name == "line":
            return line_cta(*args)
        if name == "seccta":
            return sec_cta(args[0])
        if name == "cta":
            return cta_band(args[0], args[1])
        if name == "related":
            return related(page["key"])
        if name == "flow":
            return flow(*args)
        if name == "crumb":
            return crumb(page)
        if name == "photo":
            return photo(args[0], args[1] if len(args) > 1 else "")
        if name == "tile":
            return tile(*args)
        if name == "heroslides":
            return hero_slides()
        if name == "news":
            return news()
        if name == "works":
            return works()
        if name in ("tel", "tellink", "hours", "lineurl", "lineimg", "instagram"):
            return {"tel": TEL, "tellink": TEL_LINK, "hours": HOURS, "lineurl": LINE,
                    "lineimg": LINE_IMG, "instagram": INSTAGRAM}[name]
        raise KeyError(f"unknown token {m.group(0)} in {page['key']}")
    return re.sub(r"\{\{([^}]+)\}\}", rep, body)


JS = (SRC / "script.js").read_text(encoding="utf-8")
CSS = (SRC / "base.css").read_text(encoding="utf-8")
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
         '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
         '<link href="https://fonts.googleapis.com/css2?family=Shippori+Mincho+B1:wght@700;800'
         '&family=Zen+Kaku+Gothic+New:wght@400;500;700;900&family=Archivo:wght@600;700;800&display=swap" rel="stylesheet">')


def render(page):
    body = expand((SRC / "pages" / f"{page['key']}.html").read_text(encoding="utf-8"), page)
    if page["key"] != "home":
        first_end = body.index("</section>") + len("</section>")
        body = body[:first_end] + "\n\n  " + toc(body) + body[first_end:]
    where = (f"{SITE}/{page['slug']}/" if page["slug"] else f"{SITE}/（設定 → 表示設定 →「ホームページ」に指定）")
    note = f'''<!-- ============================================================
  株式会社Crastore ホームページ ／ {page["name"]}
  公開URL : {where}
  ページタイトル : {page["name"]}
  URLスラッグ   : {page["slug"] or "（自由。表示設定でホームページに指定）"}

  ▼ 検索結果に出る文言（SEOプラグインや「抜粋」欄があれば設定）
  タイトル : {page["title"]}
  説明文   : {page["desc"]}

  このファイルは build.py で自動生成しています。直接直さず src/ を直して作り直してください。
  「要確認」で検索すると、事実の確認・追記が必要な箇所が見つかります。
============================================================ -->'''
    return f'''<!-- wp:html -->
{note}
{FONTS}
<style>
{CSS}</style>

<div id="crastore-lp">

{header(page)}

<main>
{body.rstrip()}
</main>

{footer()}

</div>

<script type="application/ld+json">
{jsonld(page)}
</script>

<script>
{JS.rstrip()}
</script>
<!-- /wp:html -->
'''


def to_preview(html, page):
    """本番URLをローカルのプレビューファイル名に置き換える"""
    def rep(m):
        slug = m.group(1)
        return f"{slug or 'index'}.html"
    html = re.sub(r"https://crastore\.xyz/([a-z-]*)/?(?=[\"#])", rep, html)
    return (f'<!doctype html>\n<html lang="ja">\n<head>\n<meta charset="utf-8">\n'
            f'<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            f'<title>{page["title"]}</title>\n<meta name="description" content="{page["desc"]}">\n'
            f'<style>body{{margin:0}}</style>\n</head>\n<body>\n{html}</body>\n</html>\n')


def main():
    DIST.mkdir(exist_ok=True)
    PREVIEW.mkdir(exist_ok=True)
    for page in PAGES:
        html = render(page)
        name = page["slug"] or "home"
        (DIST / f"wp-{name}.html").write_text(html, encoding="utf-8")
        (PREVIEW / f"{page['slug'] or 'index'}.html").write_text(to_preview(html, page), encoding="utf-8")
        print(f"wp-{name}.html  {len(html.encode()):>7,} bytes")


if __name__ == "__main__":
    main()
