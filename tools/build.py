"""Składa wersje językowe strony. Uruchomienie:  python tools/build.py

Wzorem jest strona angielska. Polska jest pisana ręcznie, pozostałe języki powstają z angielskiej
i z tłumaczeń w tools/lang/<język>.txt. We wszystkich stronach (także EN i PL) skrypt odświeża też
listę języków, odnośniki hreflang i skrypt wyboru języka.

Plik tłumaczeń: pary wierszy  „= tekst angielski”  i pod nim tłumaczenie. Znaczniki są bez atrybutów
(<a>…</a>), skrypt wstawia atrybuty z wzoru w tej samej kolejności.
  python tools/build.py --list   wypisuje wszystkie teksty wzoru
"""
import html, posixpath, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = 'https://spiscom-apps.github.io'
PAGES = ['/', '/orbiroad/', '/orbiroad/viewer/', '/orbiroad/support/', '/orbiroad/privacy/', '/orbiroad/terms/']
LEGAL = ['/orbiroad/privacy/', '/orbiroad/terms/']  # dokumenty tylko po angielsku i polsku
NAMES = {'en': 'English', 'cs': 'Čeština', 'de': 'Deutsch', 'es': 'Español', 'fr': 'Français', 'it': 'Italiano',
         'nl': 'Nederlands', 'pl': 'Polski', 'pt': 'Português', 'sk': 'Slovenčina', 'tr': 'Türkçe',
         'ru': 'Русский', 'uk': 'Українська'}
LABEL = {'en': 'Language', 'pl': 'Język', 'cs': 'Jazyk', 'de': 'Sprache', 'es': 'Idioma', 'fr': 'Langue', 'it': 'Lingua',
         'nl': 'Taal', 'pt': 'Idioma', 'sk': 'Jazyk', 'tr': 'Dil', 'ru': 'Язык', 'uk': 'Мова'}
SAME = {'Orbiroad', 'Orbiroad Viewer', 'Google Play', 'Spiscom', 'website', 'Pro', '50 MB', '—'}

INLINE = re.compile(r'</?(?:a|b|strong|code|span|br)\b|<svg/>')
NAME = re.compile(r'\b(?:Orbiroad(?: Pro| Viewer)?|Spiscom|Pro)\b')
SVG = re.compile(r'<svg.*?</svg>', re.S)
TOKEN = re.compile(r'<[^>]*>|[^<]+')
ATTR = re.compile(r'((?:alt|aria-label|data-title|data-play|data-pause)=")([^"]*)(")')
META = re.compile(r'(<meta (?:name="description"|property="og:title"|property="og:description") content=")([^"]*)(")')


def place(page, lang):
    """Adres strony w danym języku."""
    if lang == 'en': return page
    return f'/{lang}/' if page == '/' else page.replace('/orbiroad/', f'/orbiroad/{lang}/', 1)


def exists(page, lang): return page not in LEGAL or lang in ('en', 'pl')


def file(url): return ROOT / url.strip('/') / 'index.html'


def rel(frm, to):
    to, dash, frag = to.partition('#')
    if to == frm: return dash + frag if dash else './'
    r = posixpath.relpath(to, frm)
    return (r + '/' if to.endswith('/') else r) + dash + frag


def norm(s): return re.sub(r'\s+', ' ', s).strip()


def bare(s): return re.sub(r'<(\w+)\s[^>]*?>', r'<\1>', s)


def tags(s): return sorted(re.findall(r'<[^>]*>', s))


def runs(text, change):
    """Woła change() dla każdego kawałka tekstu między znacznikami blokowymi."""
    out, run = [], []
    for t in TOKEN.findall(text):
        if t[0] != '<' or INLINE.match(t): run.append(t)
        else: out += [change(''.join(run)), t]; run = []
    return ''.join(out + [change(''.join(run))])


def has_text(s): return re.search(r'[^\W\d_]{2}', re.sub(r'<code>.*?</code>|<[^>]*>|&\w+;', '', s))


def translate(text, tr, missing):
    """Podmienia tekst strony: treść między blokami, atrybuty widoczne dla ludzi i opis strony."""
    svgs = []
    def hide(m): svgs.append(m[0]); return '<svg/>'

    def look(s):
        key = norm(html.unescape(bare(s)))
        if key in tr: return tr[key]
        if re.sub(r'<[^>]*>', '', key) not in SAME and not re.fullmatch(r'[0-9a-f]{64}', key): missing.setdefault(key)
        return None

    def run(s):
        if not has_text(s): return s
        t = look(s)
        if t is None: return s
        if tags(t) != tags(bare(s)): raise SystemExit(f'Inne znaczniki:\n  {norm(bare(s))}\n  {t}')
        opens = {}
        for tag in re.finditer(r'<(\w+)(\s[^>]*)?>', s): opens.setdefault(tag[1], []).append(tag[0])
        t = t.replace('&', '&amp;')
        t = re.sub(r'<(\w+)>', lambda g: opens[g[1]].pop(0), t)
        return s[:len(s) - len(s.lstrip())] + t + s[len(s.rstrip()):]

    def attr(m):
        t = look(m[2]) if has_text(m[2]) else None
        return m[0] if t is None else m[1] + html.escape(t) + m[3]

    head, sep, body = text.partition('<body>')
    head = META.sub(attr, re.sub(r'(?<=<title>).*?(?=</title>)', lambda m: run(m[0]), head))
    body = SVG.sub(hide, body)
    body, cut, tail = body.partition('<script')
    body = runs(ATTR.sub(attr, body), run)
    body = re.sub(r'<svg/>', lambda _: svgs.pop(0), body)
    return head + sep + body + cut + tail


def common(text, page, lang):
    """Elementy wspólne dla wszystkich języków, także EN i PL."""
    here = place(page, lang)
    names = {l: n for l, n in NAMES.items() if exists(page, l)}
    alt = ''.join(f'<link rel="alternate" hreflang="{l}" href="{SITE}{place(page, l)}">\n' for l in names)
    alt += f'<link rel="alternate" hreflang="x-default" href="{SITE}{page}">\n'
    alt += f'<script src="{rel(here, "/assets/lang.js")}"></script>\n'
    text = re.sub(r'<script src="[^"]*lang\.js"></script>\n', '', text)
    text = re.sub(r'(<link rel="alternate" hreflang=[^\n]*\n)+', lambda _: alt, text, count=1)
    items = ''.join(f'<li><a href="{rel(here, place(page, l))}" hreflang="{l}" lang="{l}"'
                    f'{" aria-current=\"true\"" if l == lang else ""}>{n}</a></li>' for l, n in names.items())
    menu = f'<details class="lang"><summary aria-label="{LABEL[lang]}: {NAMES[lang]}">{NAMES[lang]}</summary><ul>{items}</ul></details>'
    return re.sub(r'<(span|details) class="lang">.*?</\1>(?=\n)', lambda _: menu, text, count=1)


def unprotect(text): return re.sub(r'<span translate="no">(.*?)</span>', r'\1', text)


def protect(text):
    """Nazwy własne poza tłumaczeniem automatycznym: tłumacz w przeglądarce potrafi zrobić z „Pro” słowo „Zawodowiec”."""
    head, sep, body = text.partition('<body')
    out, skip = [], None
    for t in TOKEN.findall(sep + body):
        tag = re.match(r'<(/?)(script|style|svg|code)\b', t)
        if tag: skip = None if tag[1] else skip or tag[2]
        elif t[0] != '<' and not skip: t = NAME.sub(r'<span translate="no">\g<0></span>', t)
        out.append(t)
    return head + ''.join(out)


def links(text, page, lang):
    here = place(page, lang)
    def fix(m):
        url = m[2]
        if re.match(r'[a-z]+:|#', url): return m[0]
        path, dash, frag = url.partition('#')
        full = posixpath.normpath(posixpath.join(page, path)) + ('/' if path.endswith('/') else '')
        full = full.replace('//', '/')
        if full in PAGES and exists(full, lang): full = place(full, lang)
        elif full in LEGAL: return m[1] + rel(here, full + dash + frag) + '" hreflang="en"'
        return m[1] + rel(here, full + dash + frag) + '"'
    text = re.sub(r'((?:href|src|poster|data-film)=")([^"]*)"', fix, text)
    return text.replace(f'{SITE}{page}">', f'{SITE}{here}">').replace('<html lang="en">', f'<html lang="{lang}">')


def load(lang):
    out, key = {}, None
    for line in (ROOT / 'tools/lang' / f'{lang}.txt').read_text('utf-8').splitlines():
        if line.startswith('= '): key = line[2:].strip()
        elif line.strip() and key: out[key], key = line.strip(), None
    return out


def main():
    def write(url, text):
        p = file(url); p.parent.mkdir(parents=True, exist_ok=True)
        if not p.exists() or p.read_text('utf-8') != text: p.write_text(text, 'utf-8', newline='\n')

    source = {p: unprotect(file(p).read_text('utf-8')) for p in PAGES}
    clean = {p: re.sub(r'<(span|details) class="lang">.*?</\1>(?=\n)', '<i class="lang"></i>', t, count=1) for p, t in source.items()}
    if '--list' in sys.argv:
        found = {}
        for p, t in clean.items():
            if p not in LEGAL: translate(t, {}, found)
        print('\n'.join('= ' + k for k in found)); return
    bad = False
    for lang in NAMES:
        tr = {} if lang in ('en', 'pl') else load(lang)
        missing = {}
        for page in PAGES:
            if not exists(page, lang): continue
            if lang in ('en', 'pl'): text = unprotect(file(place(page, lang)).read_text('utf-8'))
            else:
                text = links(translate(clean[page], tr, missing), page, lang)
                if lang in ('ru', 'uk'): text = re.sub(r'<link rel="preload"[^\n]*\n', '', text)  # bez cyrylicy w kroju
                text = text.replace('<i class="lang"></i>', '<span class="lang"></span>')
            write(place(page, lang), protect(common(text, page, lang)))
        if missing:
            bad = True
            print(f'{lang}: brak tłumaczenia:', *('  ' + k for k in missing), sep='\n')
    print('Są braki.' if bad else f'Gotowe: {sum(exists(p, l) for p in PAGES for l in NAMES)} stron, {len(NAMES)} języków.')
    sys.exit(bad)


if __name__ == '__main__':
    main()
