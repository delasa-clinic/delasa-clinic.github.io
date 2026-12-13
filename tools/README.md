# Editing the extra pages

Everything outside the main page's own sections is generated. Edit the files below, then run:

    python3 tools/build.py

and commit + push. GitHub Pages publishes within a minute or two.

| What | Edit | Produces |
|---|---|---|
| Psychologists (bio, quotes, ideas, card text) | `tools/minds_content.py` | `minds/*.html`, cards on `index.html` |
| Sara's letter | `tools/content/sara.md` | `sara.html` |
| Blog articles | `tools/content/blog/*.md` | `blog/*.html`, blog index, "Latest writing" on `index.html` |

## Writing a new article

Copy one of the files in `tools/content/blog/`, give it a new name (e.g. `04-grief.md`) and change it:

    slug: grief-and-letting-go          ← the page address: blog/grief-and-letting-go.html (English letters, no spaces)
    date: 2027-01-10                    ← Gregorian; the Persian date is worked out automatically
    cover: therapy-3                    ← an image in assets/ without .webp
    author_fa: سارا موسوی
    author_en: Sara Mousavi
    title_fa: ...
    title_en: ...
    summary_fa: ...                     ← one or two sentences for the cards
    summary_en: ...
    === fa
    The Persian text.
    === en
    The English text (optional: leave out "=== en" and everything after it for a Persian-only article).

In the text, separate paragraphs with a blank line. Also available:

    ## A heading
    > A highlighted quote
    - A list item
    **bold words**

The newest articles appear first; the three newest are shown on the home page.
