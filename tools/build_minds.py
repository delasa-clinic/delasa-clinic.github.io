#!/usr/bin/env python3
"""Builds minds/<key>.html for each psychologist and refreshes the cards on the home page.

Content lives in tools/minds_content.py. Run from anywhere: python3 tools/build_minds.py
"""
import html
import pathlib
import re
import sys

SITE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SITE / 'tools'))
from minds_content import MINDS  # noqa: E402

CSS_VERSION = '5'
FA_DIGITS = str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹')
e = html.escape


def bi(fa, en, tag='span'):
    """Both languages; the stylesheet shows the one that matches <html lang>."""
    return f'<{tag} lang="fa">{e(fa)}</{tag}><{tag} lang="en">{e(en)}</{tag}>'


def years(m):
    return bi(m['years'].translate(FA_DIGITS), m['years'])


home = (SITE / 'index.html').read_text(encoding='utf-8')

# Reuse the home page's icon sprite (plus an arrow) and header, pointed back at the home page.
symbols = re.search(r'<svg class="symbols".*?</svg>', home, re.S).group(0)
symbols = symbols.replace('</svg>', '<symbol id="i-arrow" viewBox="0 0 24 24"><path d="M5 12h14m-5-5 5 5-5 5"/></symbol></svg>', 1)
header = re.search(r'<header>.*?</header>', home, re.S).group(0)
header = header.replace('href="#main" class="brand"', 'href="../index.html" class="brand"')
header = re.sub(r'<a href="#([\w-]+)"', r'<a href="../index.html#\1"', header)
header = header.replace('src="assets/', 'src="../assets/')

light_control = ('<div class="light-control" role="group" aria-label="نور صفحه" data-label-fa="نور صفحه" data-label-en="Page lighting">'
                 '<button data-light-choice="day" aria-pressed="true"><svg class="icon" aria-hidden="true"><use href="#i-sun"/></svg>' + bi('روز', 'Daylight') + '</button>'
                 '<button data-light-choice="dusk" aria-pressed="false"><svg class="icon" aria-hidden="true"><use href="#i-moon"/></svg>' + bi('غروب', 'Dusk') + '</button></div>')


def page(i, m):
    prev_m, next_m = MINDS[i - 1], MINDS[(i + 1) % len(MINDS)]
    fa_name, en_name = m['name']
    intro = ''.join(f'<p>{bi(fa, en)}</p>' for fa, en in zip(*m['intro']))
    quotes = ''.join(
        f'<figure class="mp-quote"><blockquote>{bi("«" + qfa + "»", "“" + qen + "”")}</blockquote>'
        f'<figcaption>{bi(sfa, sen)}</figcaption></figure>'
        for qfa, qen, sfa, sen in m['quotes'])
    ideas = ''.join(
        f'<li><h3>{bi(*title)}</h3><p>{bi(*text)}</p></li>' for title, text in m['ideas'])
    title_fa = f'{fa_name} | دل‌آسا'
    title_en = f'{en_name} | Del Asa'
    return f'''<!doctype html>
<html lang="fa" dir="rtl" data-light="day">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title_fa)}</title>
<meta name="description" content="{e(m['blurb'][0])} {e(m['blurb'][1])}">
<meta name="theme-color" content="#f7eeda">
<script>try {{ if (localStorage.getItem('delasa-room-light') === 'dusk') document.documentElement.dataset.light = 'dusk'; if (localStorage.getItem('delasa-site-language') === 'en' || /[?&]lang=en/.test(location.search)) {{ document.documentElement.lang = 'en'; document.documentElement.dir = 'ltr'; }} }} catch {{}}</script>
<link rel="icon" href="../assets/logo-mark.webp">
<link rel="preload" href="../assets/markazi-text.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="../assets/vazirmatn.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="../site.css?v={CSS_VERSION}"><script defer src="../minds.js?v={CSS_VERSION}"></script>
</head><body class="mind-page" data-title-fa="{e(title_fa)}" data-title-en="{e(title_en)}">{symbols}
<a class="skip" href="#main">{bi('رفتن به محتوا', 'Skip to content')}</a>
{header}
<div class="cover-rail"><div class="wrap">{light_control}
<a class="tour-link" href="../index.html#minds"><svg class="icon back" aria-hidden="true"><use href="#i-arrow"/></svg>{bi('همهٔ روان‌شناسان', 'All psychologists')}</a>
</div></div>
<main id="main">
<section class="mp-hero wrap">
<div class="mp-portrait mind-frame"><img src="../assets/mind-{m['key']}.webp" alt="{e(fa_name)}" data-alt-fa="{e(fa_name)}" data-alt-en="{e(en_name)}" width="454" height="582"></div>
<div class="mp-text"><p class="kicker">{bi(*m['field'])}</p>
<h1>{bi(fa_name, en_name)}</h1>
<p class="mp-role">{bi(*m['role'])} <span class="mp-years">{years(m)}</span></p>
<div class="mp-intro">{intro}</div></div>
</section>
<section class="mp-quotes"><div class="wrap">
<p class="kicker">{bi('از زبان خودش', 'In their own words')}</p>
<div class="mp-quote-list">{quotes}</div>
<p class="mp-note">{bi('ترجمهٔ فارسی نقل‌قول‌ها از دل‌آساست.', 'Persian translations of the quotes are by Del Asa.')}</p>
</div></section>
<section class="mp-ideas wrap"><p class="kicker">{bi('ایده‌های کلیدی', 'Key ideas')}</p>
<ul class="idea-list" role="list">{ideas}</ul></section>
<nav class="mp-pager wrap" aria-label="روان‌شناسان دیگر" data-label-fa="روان‌شناسان دیگر" data-label-en="More psychologists">
<a href="{prev_m['key']}.html" class="prev"><small>{bi('قبلی', 'Previous')}</small><strong>{bi(*prev_m['name'])}</strong></a>
<a href="{next_m['key']}.html" class="next"><small>{bi('بعدی', 'Next')}</small><strong>{bi(*next_m['name'])}</strong></a>
</nav>
</main>
<footer><div class="wrap foot"><a href="../index.html" class="brand" aria-label="دل‌آسا، خانه" data-label-fa="دل‌آسا، خانه" data-label-en="Del Asa home"><img class="brand-mark" src="../assets/logo-mark.webp" alt=""><img class="brand-word" src="../assets/logo-word.webp" alt="دل‌آسا · Del Asa"></a>
<p>{bi('کلینیک روانشناسی و روان‌درمانی سارا موسوی', 'Sara Mousavi Psychology & Psychotherapy Clinic')}</p>
<a href="#main" class="foot-top">{bi('بازگشت به بالا', 'Back to top')}</a></div></footer>
</body></html>
'''


def cards():
    out = []
    for m in MINDS:
        out.append(
            f'<li class="mind"><a href="minds/{m["key"]}.html"><figure><div class="mind-frame">'
            f'<img src="assets/mind-{m["key"]}.webp" alt="" loading="lazy" width="454" height="582"></div>'
            f'<figcaption><strong>{bi(*m["name"])}</strong><small>{bi(*m["field"])}</small>'
            f'<span class="mind-blurb">{bi(*m["blurb"])}</span>'
            f'<span class="mind-more">{bi("نقل‌قول‌ها و ایده‌ها", "Quotes & ideas")}<svg class="icon" aria-hidden="true"><use href="#i-arrow"/></svg></span>'
            f'</figcaption></figure></a></li>')
    return '<ul class="mind-grid" role="list">' + ''.join(out) + '</ul>'


(SITE / 'minds').mkdir(exist_ok=True)
for i, m in enumerate(MINDS):
    (SITE / 'minds' / f'{m["key"]}.html').write_text(page(i, m), encoding='utf-8')

home = re.sub(r'<ul class="mind-grid" role="list">.*?</ul>', lambda _: cards(), home, count=1, flags=re.S)
if 'id="i-arrow"' not in home:
    home = home.replace('</svg>', '<symbol id="i-arrow" viewBox="0 0 24 24"><path d="M5 12h14m-5-5 5 5-5 5"/></symbol></svg>', 1)
home = re.sub(r'site\.(css|js)\?v=\d+', rf'site.\1?v={CSS_VERSION}', home)
(SITE / 'index.html').write_text(home, encoding='utf-8')
print(f'built {len(MINDS)} pages')
