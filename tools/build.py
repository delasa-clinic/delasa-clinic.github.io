#!/usr/bin/env python3
"""Builds the site's extra pages from the files in tools/:

  tools/minds_content.py      -> minds/<key>.html  + the psychologist cards on index.html
  tools/content/sara.md       -> sara.html
  tools/content/blog/*.md     -> blog/index.html, blog/<slug>.html + the latest-articles strip on index.html
  tools/content/podcast/*.md  -> podcast/index.html + the podcast section (player and episode list) on index.html

Run from anywhere:  python3 tools/build.py
See tools/README.md for the article format.
"""
import html
import pathlib
import re
import sys

SITE = pathlib.Path(__file__).resolve().parent.parent
TOOLS = SITE / 'tools'
sys.path.insert(0, str(TOOLS))
from minds_content import MINDS  # noqa: E402

VERSION = '8'  # bump to bust browser caches of site.css / site.js / page.js
FA_DIGITS = str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹')
FA_MONTHS = ['فروردین', 'اردیبهشت', 'خرداد', 'تیر', 'مرداد', 'شهریور', 'مهر', 'آبان', 'آذر', 'دی', 'بهمن', 'اسفند']
EN_MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
e = html.escape


def bi(fa, en, tag='span'):
    """Both languages; the stylesheet shows the one matching <html lang>."""
    return f'<{tag} lang="fa">{e(fa)}</{tag}><{tag} lang="en">{e(en)}</{tag}>'


def fa_num(value):
    return str(value).translate(FA_DIGITS)


# ---------- dates ----------
def to_jalali(gy, gm, gd):
    g_d_m = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334]
    gy2 = gy + 1 if gm > 2 else gy
    days = 355666 + 365 * gy + (gy2 + 3) // 4 - (gy2 + 99) // 100 + (gy2 + 399) // 400 + gd + g_d_m[gm - 1]
    jy = -1595 + 33 * (days // 12053)
    days %= 12053
    jy += 4 * (days // 1461)
    days %= 1461
    if days > 365:
        jy += (days - 1) // 365
        days = (days - 1) % 365
    if days < 186:
        return jy, 1 + days // 31, 1 + days % 31
    return jy, 7 + (days - 186) // 30, 1 + (days - 186) % 30


def date_bi(iso):
    y, m, d = map(int, iso.split('-'))
    jy, jm, jd = to_jalali(y, m, d)
    return bi(f'{fa_num(jd)} {FA_MONTHS[jm - 1]} {fa_num(jy)}', f'{d} {EN_MONTHS[m - 1]} {y}')


# ---------- content files ----------
def read_doc(path):
    """Header lines `key: value`, then `=== fa` and optionally `=== en` bodies."""
    text = path.read_text(encoding='utf-8')
    head, _, rest = text.partition('\n=== fa\n')
    meta = dict(line.split(':', 1) for line in head.strip().splitlines() if ':' in line)
    meta = {k.strip(): v.strip() for k, v in meta.items()}
    fa, _, en = rest.partition('\n=== en\n')
    meta['body_fa'], meta['body_en'] = fa.strip(), en.strip()
    return meta


def inline(text):
    return re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', e(text))


def markdown(text):
    """Paragraphs, ## headings, > quotes, - lists, **bold**. Blocks are separated by blank lines."""
    out = []
    for block in re.split(r'\n\s*\n', text.strip()):
        lines = block.strip().splitlines()
        if lines[0].startswith('## '):
            out.append(f'<h2>{inline(lines[0][3:])}</h2>')
            lines = lines[1:]
            if not lines:
                continue
        if all(line.startswith('- ') for line in lines):
            out.append('<ul>' + ''.join(f'<li>{inline(line[2:])}</li>' for line in lines) + '</ul>')
        elif lines[0].startswith('> '):
            out.append('<blockquote><p>' + inline(' '.join(line.lstrip('> ') for line in lines)) + '</p></blockquote>')
        else:
            out.append(f'<p>{inline(" ".join(lines))}</p>')
    return '\n'.join(out)


def body_bi(doc):
    if doc['body_en']:
        return f'<div lang="fa">{markdown(doc["body_fa"])}</div><div lang="en">{markdown(doc["body_en"])}</div>'
    # Persian only: shown in both languages, with a note for English readers.
    return (f'<p lang="en" class="lang-note">This piece is available in Persian only.</p>'
            f'<div dir="rtl" class="fa-only">{markdown(doc["body_fa"])}</div>')


def minutes(doc):
    words = len(re.findall(r'\S+', doc['body_fa']))
    n = max(1, round(words / 200))
    return bi(f'{fa_num(n)} دقیقه مطالعه', f'{n} min read')


# ---------- shared page shell ----------
home_path = SITE / 'index.html'
home = home_path.read_text(encoding='utf-8')
ARROW = '<symbol id="i-arrow" viewBox="0 0 24 24"><path d="M5 12h14m-5-5 5 5-5 5"/></symbol>'
if 'id="i-arrow"' not in home:
    home = home.replace('</svg>', ARROW + '</svg>', 1)
SYMBOLS = re.search(r'<svg class="symbols".*?</svg>', home, re.S).group(0)
HOME_HEADER = re.search(r'<header>.*?</header>', home, re.S).group(0)


def header(prefix, current=None):
    h = HOME_HEADER.replace('href="#main" class="brand"', f'href="{prefix}index.html" class="brand"')
    h = re.sub(r'<a href="#([\w-]+)"', rf'<a href="{prefix}index.html#\1"', h)
    h = h.replace('href="blog/index.html"', f'href="{prefix}blog/index.html"')
    h = h.replace('src="assets/', f'src="{prefix}assets/')
    if current:
        h = h.replace(f'href="{prefix}{current}"', f'href="{prefix}{current}" aria-current="page"')
    return h


LIGHT = ('<div class="light-control" role="group" aria-label="نور صفحه" data-label-fa="نور صفحه" data-label-en="Page lighting">'
         '<button data-light-choice="day" aria-pressed="true"><svg class="icon" aria-hidden="true"><use href="#i-sun"/></svg>' + bi('روز', 'Daylight') + '</button>'
         '<button data-light-choice="dusk" aria-pressed="false"><svg class="icon" aria-hidden="true"><use href="#i-moon"/></svg>' + bi('غروب', 'Dusk') + '</button></div>')


def shell(prefix, titles, description, back, main, body_class, current=None, image=None):
    back_href, back_fa, back_en = back
    og_image = f'<meta property="og:image" content="https://delasa-clinic.github.io/assets/{image}.webp">' if image else ''
    return f'''<!doctype html>
<html lang="fa" dir="rtl" data-light="day">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(titles[0])}</title>
<meta name="description" content="{e(description)}">
<meta property="og:title" content="{e(titles[0])}"><meta property="og:description" content="{e(description)}">{og_image}
<meta name="theme-color" content="#f7eeda">
<script>try {{ if (localStorage.getItem('delasa-room-light') === 'dusk') document.documentElement.dataset.light = 'dusk'; if (/[?&]lang=en/.test(location.search) || (!/[?&]lang=fa/.test(location.search) && localStorage.getItem('delasa-site-language') === 'en')) {{ document.documentElement.lang = 'en'; document.documentElement.dir = 'ltr'; }} }} catch {{}}</script>
<link rel="icon" href="{prefix}assets/logo-mark.webp">
<link rel="preload" href="{prefix}assets/markazi-text.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{prefix}assets/vazirmatn.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{prefix}site.css?v={VERSION}"><script defer src="{prefix}page.js?v={VERSION}"></script>
</head><body class="{body_class}" data-title-fa="{e(titles[0])}" data-title-en="{e(titles[1])}">{SYMBOLS}
<a class="skip" href="#main">{bi('رفتن به محتوا', 'Skip to content')}</a>
{header(prefix, current)}
<div class="cover-rail"><div class="wrap">{LIGHT}
<a class="tour-link" href="{back_href}"><svg class="icon back" aria-hidden="true"><use href="#i-arrow"/></svg>{bi(back_fa, back_en)}</a>
</div></div>
<main id="main">
{main}
</main>
<footer><div class="wrap foot"><a href="{prefix}index.html" class="brand" aria-label="دل‌آسا، خانه" data-label-fa="دل‌آسا، خانه" data-label-en="Del Asa home"><img class="brand-mark" src="{prefix}assets/logo-mark.webp" alt=""><img class="brand-word" src="{prefix}assets/logo-word.webp" alt="دل‌آسا · Del Asa"></a>
<p>{bi('کلینیک روانشناسی و روان‌درمانی سارا موسوی', 'Sara Mousavi Psychology & Psychotherapy Clinic')}</p>
<a href="#main" class="foot-top">{bi('بازگشت به بالا', 'Back to top')}</a></div></footer>
</body></html>
'''


def write(rel, text):
    path = SITE / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding='utf-8')


# ---------- psychologists ----------
def mind_page(i, m):
    prev_m, next_m = MINDS[i - 1], MINDS[(i + 1) % len(MINDS)]
    fa_name, en_name = m['name']
    intro = ''.join(f'<p>{bi(fa, en)}</p>' for fa, en in zip(*m['intro']))
    quotes = ''.join(
        f'<figure class="mp-quote"><blockquote>{bi("«" + qfa + "»", "“" + qen + "”")}</blockquote>'
        f'<figcaption>{bi(sfa, sen)}</figcaption></figure>' for qfa, qen, sfa, sen in m['quotes'])
    ideas = ''.join(f'<li><h3>{bi(*title)}</h3><p>{bi(*text)}</p></li>' for title, text in m['ideas'])
    main = f'''<section class="mp-hero wrap">
<div class="mp-portrait mind-frame"><img src="../assets/mind-{m['key']}.webp" alt="{e(fa_name)}" data-alt-fa="{e(fa_name)}" data-alt-en="{e(en_name)}" width="454" height="582"></div>
<div class="mp-text"><p class="kicker">{bi(*m['field'])}</p>
<h1>{bi(fa_name, en_name)}</h1>
<p class="mp-role">{bi(*m['role'])} <span class="mp-years">{bi(fa_num(m['years']), m['years'])}</span></p>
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
</nav>'''
    return shell('../', (f'{fa_name} | دل‌آسا', f'{en_name} | Del Asa'), f'{m["blurb"][0]} {m["blurb"][1]}',
                 ('../index.html#minds', 'همهٔ روان‌شناسان', 'All psychologists'), main, 'mind-page', image=f'mind-{m["key"]}')


def mind_cards(prefix=''):
    return '<ul class="mind-grid" role="list">' + ''.join(
        f'<li class="mind"><a href="{prefix}minds/{m["key"]}.html"><figure><div class="mind-frame">'
        f'<img src="{prefix}assets/mind-{m["key"]}.webp" alt="" loading="lazy" width="454" height="582"></div>'
        f'<figcaption><strong>{bi(*m["name"])}</strong><small>{bi(*m["field"])}</small>'
        f'<span class="mind-blurb">{bi(*m["blurb"])}</span>'
        f'<span class="mind-more">{bi("نقل‌قول‌ها و ایده‌ها", "Quotes & ideas")}<svg class="icon" aria-hidden="true"><use href="#i-arrow"/></svg></span>'
        f'</figcaption></figure></a></li>' for m in MINDS) + '</ul>'


# ---------- Sara's letter ----------
def sara_page(doc):
    main = f'''<section class="sara-letter"><article class="letter-card letter-page">
<div class="stamp" aria-hidden="true"><img src="assets/logo-mark.webp" alt=""></div>
<p class="kicker">{bi('از زبان بنیان‌گذار', 'From our founder')}</p>
<h1>{bi(doc['title_fa'], doc['title_en'])}</h1>
<p class="letter-sub">{bi(doc['subtitle_fa'], doc['subtitle_en'])}</p>
<div class="prose">{body_bi(doc)}</div>
<div class="attribution"><span class="signature">{bi(doc['author_fa'], doc['author_en'])}</span><span class="muted">{bi(doc['role_fa'], doc['role_en'])}</span></div>
</article></section>'''
    return shell('', (f'{doc["title_fa"]} | دل‌آسا', f'{doc["title_en"]} | Del Asa'),
                 f'{doc["subtitle_fa"]}. {doc["subtitle_en"]}.',
                 ('index.html#sara', 'بازگشت به صفحهٔ اصلی', 'Back to home'), main, 'letter-body', current='sara.html')


# ---------- blog ----------
def post_card(p, href_prefix='', asset_prefix='../', heading='h3'):
    return (f'<li class="post-card"><a href="{href_prefix}{p["slug"]}.html">'
            f'<img src="{asset_prefix}assets/{p["cover"]}.webp" alt="" loading="lazy" width="600" height="420">'
            f'<span class="post-meta">{date_bi(p["date"])}<span class="sep" aria-hidden="true"></span>{minutes(p)}</span>'
            f'<{heading}>{bi(p["title_fa"], p["title_en"])}</{heading}>'
            f'<p>{bi(p["summary_fa"], p["summary_en"])}</p>'
            f'<span class="mind-more">{bi("خواندن", "Read")}<svg class="icon" aria-hidden="true"><use href="#i-arrow"/></svg></span>'
            f'</a></li>')


def article_page(p, posts):
    others = [q for q in posts if q is not p][:3]
    more = ''
    if others:
        more = (f'<section class="more-posts wrap"><p class="kicker">{bi("نوشته‌های دیگر", "More to read")}</p>'
                f'<ul class="post-grid" role="list">{"".join(post_card(q) for q in others)}</ul></section>')
    main = f'''<article class="article">
<div class="article-head wrap">
<p class="kicker">{bi('بلاگ دل‌آسا', 'Del Asa blog')}</p>
<h1>{bi(p['title_fa'], p['title_en'])}</h1>
<p class="article-lead">{bi(p['summary_fa'], p['summary_en'])}</p>
<p class="post-meta">{bi(p['author_fa'], p['author_en'])}<span class="sep" aria-hidden="true"></span>{date_bi(p['date'])}<span class="sep" aria-hidden="true"></span>{minutes(p)}</p>
</div>
<figure class="article-cover wrap"><img src="../assets/{p['cover']}.webp" alt="" width="1100" height="700"></figure>
<div class="prose article-body">{body_bi(p)}</div>
</article>
{more}'''
    return shell('../', (f'{p["title_fa"]} | دل‌آسا', f'{p["title_en"]} | Del Asa'), p['summary_fa'],
                 ('index.html', 'همهٔ نوشته‌ها', 'All articles'), main, 'blog-page', current='blog/index.html', image=p['cover'])


def blog_index(posts):
    cards = ''.join(post_card(p, heading='h2') for p in posts)
    minds = ''.join(f'<li><a href="../minds/{m["key"]}.html"><img src="../assets/mind-{m["key"]}.webp" alt="" loading="lazy" width="454" height="582">'
                    f'<span>{bi(*m["name"])}</span></a></li>' for m in MINDS)
    main = f'''<section class="blog-head wrap">
<p class="kicker">{bi('بلاگ دل‌آسا', 'Del Asa blog')}</p>
<h1>{bi('نوشته‌هایی برای', 'Writing for')}<br><em>{bi('شناختن خود.', 'knowing yourself.')}</em></h1>
<p class="body-copy">{bi('دربارهٔ احساس‌ها، رابطه‌ها، مهاجرت و مسیر بازگشت به خود؛ از زبان دل‌آسا.', 'On feelings, relationships, migration and finding your way back to yourself — from Del Asa.')}</p>
</section>
<section class="wrap"><ul class="post-grid" role="list">{cards}</ul></section>
<section class="blog-minds"><div class="wrap">
<p class="kicker">{bi('مجموعه', 'Series')}</p>
<h2>{bi('روان‌شناسانی که از آن‌ها آموختیم', 'The psychologists we learn from')}</h2>
<ul class="mini-minds" role="list">{minds}</ul>
</div></section>'''
    return shell('../', ('بلاگ | دل‌آسا', 'Blog | Del Asa'), 'نوشته‌های دل‌آسا دربارهٔ احساس‌ها، رابطه‌ها، مهاجرت و شناخت خود.',
                 ('../index.html', 'صفحهٔ اصلی', 'Home'), main, 'blog-page', current='blog/index.html')


def home_teaser(posts):
    cards = ''.join(post_card(p, 'blog/', '') for p in posts[:3])
    return (f'<!--blog-teaser--><section class="blog-teaser" id="blog"><div class="wrap">'
            f'<div class="teaser-head"><div><p class="kicker">{bi("بلاگ دل‌آسا", "Del Asa blog")}</p>'
            f'<h2>{bi("تازه‌ترین نوشته‌ها", "Latest writing")}</h2></div>'
            f'<a class="text-button" href="blog/index.html">{bi("همهٔ نوشته‌ها", "All articles")}<svg class="icon" aria-hidden="true"><use href="#i-arrow"/></svg></a></div>'
            f'<ul class="post-grid" role="list">{cards}</ul></div></section><!--/blog-teaser-->')


# ---------- podcast ----------
PLAY_ICONS = ('<svg class="icon" aria-hidden="true"><use href="#i-play"/></svg>'
              '<svg class="icon" aria-hidden="true"><use href="#i-pause"/></svg>')


def ep_label(ep):
    n = int(ep['number'])
    return f'قسمت {fa_num(n)}', f'Episode {n}'


def ep_num(ep):
    n = int(ep['number'])
    return bi(fa_num(n), f'{n:02}')


def ep_meta(ep):
    sep = '<span class="sep" aria-hidden="true"></span>'
    length = f'{sep}<span dir="ltr">{e(ep["length"])}</span>' if ep.get('length') else ''
    return f'{date_bi(ep["date"])}{length}'


def ep_player(ep, prefix):
    """A self-contained player for the podcast page (page.js drives it)."""
    fa, en = ep_label(ep)
    return (f'<div class="player ep-player" hidden><audio preload="none" src="{prefix}assets/{ep["audio"]}"></audio>'
            f'<button class="play-pause" aria-label="پخش {fa}" data-label-fa="پخش {fa}" data-label-en="Play {en}">{PLAY_ICONS}</button>'
            f'<div class="wave-track"><div class="wave-ink" aria-hidden="true"></div><i class="playhead" aria-hidden="true"></i>'
            f'<input class="seek" dir="ltr" type="range" min="0" max="100" step="0.1" value="0" aria-label="موقعیت پخش" data-label-fa="موقعیت پخش" data-label-en="Playback position"></div>'
            f'<div class="player-time" dir="ltr"><output class="elapsed">0:00</output><span aria-hidden="true"> / </span><span class="duration">{e(ep.get("length", ""))}</span></div></div>'
            f'<p class="ep-fallback"><a href="{prefix}assets/{ep["audio"]}">{bi("گوش دادن به فایل صوتی", "Listen to the audio file")}</a></p>')


def podcast_page(episodes):
    cards = []
    for ep in episodes:
        fa, en = ep_label(ep)
        notes = f'<div class="prose ep-notes">{body_bi(ep)}</div>' if ep['body_fa'] else ''
        cards.append(
            f'<li class="ep-card" id="episode-{int(ep["number"])}"><span class="ep-card-num" aria-hidden="true">{ep_num(ep)}</span>'
            f'<div class="ep-card-body"><p class="post-meta">{bi(fa, en)}<span class="sep" aria-hidden="true"></span>{ep_meta(ep)}</p>'
            f'<h2>{bi(ep["title_fa"], ep["title_en"])}</h2><p class="ep-summary">{bi(ep["summary_fa"], ep["summary_en"])}</p>'
            f'{notes}{ep_player(ep, "../")}</div></li>')
    count = len(episodes)
    main = f'''<section class="blog-head pod-head wrap">
<p class="kicker">{bi('پادکست دل‌آسا', 'The Del Asa podcast')}</p>
<h1>{bi('صدای', 'The voice')}<br><em>{bi('دل‌آسا.', 'of Del Asa.')}</em></h1>
<p class="body-copy">{bi('گفت‌وگوهایی دربارهٔ احساسات، رابطه‌ها، مهاجرت و بازگشت به خود؛ بیرون از اتاق درمان.', 'Conversations about feelings, relationships, migration and finding your way back to yourself — beyond the therapy room.')}</p>
<p class="episode-info"><svg class="icon" aria-hidden="true"><use href="#i-headphones"/></svg>{bi(f'{fa_num(count)} قسمت · به زبان فارسی', f'{count} episode{"s" if count != 1 else ""} · In Persian')}</p>
</section>
<section class="wrap pod-list"><ol class="ep-cards" role="list">{"".join(cards)}</ol></section>'''
    return shell('../', ('پادکست | دل‌آسا', 'Podcast | Del Asa'), 'پادکست دل‌آسا: گفت‌وگوهایی دربارهٔ احساسات، رابطه‌ها، مهاجرت و بازگشت به خود.',
                 ('../index.html#podcast', 'صفحهٔ اصلی', 'Home'), main, 'podcast-page', current='index.html#podcast')


def home_podcast(episodes):
    latest = episodes[0]
    rows = []
    for i, ep in enumerate(episodes[:4]):
        fa, en = ep_label(ep)
        rows.append(
            f'<li><button class="ep-row" type="button" aria-pressed="{str(i == 0).lower()}" data-src="assets/{ep["audio"]}" '
            f'data-length="{e(ep.get("length", ""))}" data-fa="{e(fa)} · {e(ep["title_fa"])}" data-en="{e(en)} · {e(ep["title_en"])}">'
            f'<span class="ep-num" aria-hidden="true">{ep_num(ep)}</span>'
            f'<span class="ep-text"><strong>{bi(ep["title_fa"], ep["title_en"])}</strong><small class="post-meta">{ep_meta(ep)}</small></span>'
            f'<span class="ep-state">{PLAY_ICONS}</span></button></li>')
    fa, en = ep_label(latest)
    src = f'assets/{latest["audio"]}'
    return f'''<!--podcast--><section class="pod-section" id="podcast"><div class="wrap podcast-grid">
<div class="record-set" aria-hidden="true"><div class="vinyl"><i></i></div><div class="record-sleeve"><div class="sleeve-inner"><b>DEL ASA</b><div class="record-rings"><i></i></div><span>صدای دل‌آسا</span><small>THE VOICE OF DEL ASA</small></div></div></div>
<div class="pod-copy"><p class="kicker">{bi('بیرون از اتاق درمان', 'Beyond the therapy room')}</p><h2>{bi('صدای دل‌آسا', 'The voice of Del Asa')}</h2>
<p class="body-copy">{bi('گفت‌وگوهایی دربارهٔ احساسات، رابطه‌ها، مهاجرت و بازگشت به خود.', 'Conversations about feelings, relationships, migration and finding your way back to yourself.')}</p>
<div class="episode-info"><svg class="icon" aria-hidden="true"><use href="#i-headphones"/></svg><span id="now-playing" aria-live="polite">{bi(f'{fa} · {latest["title_fa"]}', f'{en} · {latest["title_en"]}')}</span></div>
<audio id="episode" controls preload="metadata" src="{src}"></audio>
<div id="player" class="player" hidden><button class="play-pause" aria-label="پخش {e(fa)}" data-label-fa="پخش {e(fa)}" data-label-en="Play {e(en)}">{PLAY_ICONS}</button>
<div class="wave-track"><div class="wave-ink" aria-hidden="true"></div><i class="playhead" aria-hidden="true"></i><input id="seek" dir="ltr" type="range" min="0" max="100" step="0.1" value="0" aria-label="موقعیت پخش" data-label-fa="موقعیت پخش" data-label-en="Playback position">
</div><div class="player-time" dir="ltr"><output id="elapsed">0:00</output><span aria-hidden="true"> / </span><span id="duration">{e(latest.get('length', ''))}</span></div></div><p id="audio-message" hidden>{bi('امکان پخش در این مرورگر وجود ندارد.', 'Playback is unavailable in this browser.')} <a href="{src}">{bi('باز کردن فایل صوتی', 'Open the audio file')}</a></p>
<div class="episodes"><div class="episodes-head"><h3>{bi('قسمت‌ها', 'Episodes')}</h3><a class="text-button" href="podcast/index.html">{bi('همهٔ قسمت‌ها', 'All episodes')}<svg class="icon" aria-hidden="true"><use href="#i-arrow"/></svg></a></div>
<ol class="episode-list" role="list">{"".join(rows)}</ol></div>
</div></div></section><!--/podcast-->'''


# ---------- build ----------
for i, m in enumerate(MINDS):
    write(f'minds/{m["key"]}.html', mind_page(i, m))

write('sara.html', sara_page(read_doc(TOOLS / 'content' / 'sara.md')))

posts = [read_doc(p) for p in sorted((TOOLS / 'content' / 'blog').glob('*.md'))]
# Newest first; posts from the same day keep their file order (01-, 02-, …).
posts.sort(key=lambda p: p['date'], reverse=True)
for p in posts:
    write(f'blog/{p["slug"]}.html', article_page(p, posts))
write('blog/index.html', blog_index(posts))

episodes = [read_doc(p) for p in sorted((TOOLS / 'content' / 'podcast').glob('*.md'))]
episodes.sort(key=lambda ep: int(ep['number']), reverse=True)
write('podcast/index.html', podcast_page(episodes))

if '<!--podcast-->' not in home:
    home = re.sub(r'<section class="pod-section".*?</section>', r'<!--podcast-->\g<0><!--/podcast-->', home, count=1, flags=re.S)
home = re.sub(r'<!--podcast-->.*?<!--/podcast-->', lambda _: home_podcast(episodes), home, count=1, flags=re.S)
home = re.sub(r'<ul class="mind-grid" role="list">.*?</ul>', lambda _: mind_cards(), home, count=1, flags=re.S)
home = re.sub(r'<!--blog-teaser-->.*?<!--/blog-teaser-->', lambda _: home_teaser(posts), home, count=1, flags=re.S)
home = re.sub(r'site\.(css|js)\?v=\d+', rf'site.\1?v={VERSION}', home)
home_path.write_text(home, encoding='utf-8')
print(f'built {len(MINDS)} psychologist pages, sara.html, {len(posts)} articles + blog index, {len(episodes)} podcast episodes')
