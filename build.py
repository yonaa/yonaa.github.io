#!/usr/bin/env python3
"""Reads the title, lead and picture of every introduction page in this folder (copied by paket-offline/tayang.py), in both languages,
and writes index.html, lainnya.html and img/. Run after an introduction changes: python3 build.py   (needs Pillow)"""
import html, json, re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image

HERE = Path(__file__).parent
SITE = 'https://yonaa.github.io/'
TWO = 'Indonesia dan Inggris'  # every demo has both languages
ENG = json.loads((HERE / 'en.json').read_text())  # Indonesian text: English text
# The one list for the main page, lainnya.html, the README and the offline package. Priorities: "Portfolio Assesment" sheet.
GROUPS = [
    ('operasi', 'Operasi dan lapangan', [('armada', TWO), ('tepati', TWO), ('dapur-raya', TWO), ('alur-kerja', TWO), ('pit-flow', TWO), ('sld-review', TWO)]),
    ('penjualan', 'Penjualan dan pengadaan', [('sales-crm', TWO), ('order-portal', TWO), ('eproc-portal', TWO), ('vendor-portal', TWO), ('promo-lens', TWO), ('gaid', TWO), ('jamuan', TWO)]),
    ('karyawan', 'Karyawan dan pelatihan', [('hris-portal', TWO), ('careers-portal', TWO), ('time-blocking', TWO), ('kelana', TWO), ('silabus', TWO), ('tuntun', TWO), ('rekanan-studio', TWO)]),
    ('keputusan', 'Analisis dan keputusan', [('flowos-radial', TWO), ('risk-register', TWO), ('akar-map', TWO), ('simpul', TWO), ('tuntas', TWO), ('cakrawala', TWO), ('usut', TWO), ('selisik', TWO), ('nalar-studio', TWO), ('tayang', TWO)]),
]
UTAMA = {'hris-portal', 'eproc-portal', 'order-portal', 'armada', 'tepati', 'flowos-radial', 'vendor-portal', 'simpul', 'risk-register', 'sales-crm', 'akar-map'}  # P1 and P2: the main page. The rest is on lainnya.html
def bagi(utama):
    """the sections of one page, without empty ones"""
    return [(k, t, l) for k, t, L in GROUPS if (l := [x for x in L if (x[0] in UTAMA) == utama])]

def two(a, b=None, esc=html.escape):
    """both languages; the page shows one. Stops the build when a text has no English"""
    if b is None and a not in ENG: raise SystemExit(f'en.json has no English for: {a}')
    return f'<span lang="id">{esc(a)}</span><span lang="en">{esc(b or ENG[a])}</span>'

def eng(page, text):
    """the English the introduction itself uses for a text, else en.json"""
    m = re.search(re.escape(json.dumps(text, ensure_ascii=False)) + r'\s*[:,]\s*("(?:[^"\\]|\\.)*")', page)
    if not m and text not in ENG: raise SystemExit(f'no English for: {text}')
    return json.loads(m[1]) if m else ENG[text]

def read(repo):
    s = (HERE / repo / 'index.html').read_text()
    def one(p):
        m = re.search(p, s, re.S)
        if not m: raise SystemExit(f'{repo}: nothing found for {p}')
        return html.unescape(re.sub('<.*?>', '', m[1])).strip()
    pic = one(r'og:image" content="([^"]+)"').replace(SITE, '')
    for t in ('dark', 'light'):
        for l in ('', '-en'):
            i = Image.open(HERE / pic.replace('-dark.', f'-{t}{l}.')).convert('RGB')
            i.crop((0, 0, i.width, min(i.height, i.width * 10 // 16))).resize((800, 500), Image.LANCZOS).save(HERE / 'img' / f'{repo}-{t}{l}.webp', quality=80)
    first = lambda x: x.split('. ')[0].rstrip('.') + '.'
    h, lead = one(r'<h1[^>]*>(.*?)</h1>'), one(r'class="lead">(.*?)</p>')
    return {'name': one(r'<title>(.*?)</title>').split(' · ')[0], 'h': two(h, eng(s, h)), 'who': two(first(lead), first(eng(s, lead)))}

# bento sizes by position, 4 columns: b = 2x2, d = 2x1, x = full row, s = 1x1. Every length here fills its rows.
SIZES = {1: ['d x'], 2: 'dd', 3: 'bdd', 4: 'bssd', 5: 'bssss', 6: 'bssbss'}

def card(repo, lang, d, size):
    e = html.escape
    return f'''<li class="{size}"><a class="card" href="/{repo}/"><picture><source srcset="img/{repo}-light.webp" media="(prefers-color-scheme:light)"><img src="img/{repo}-dark.webp" width="800" height="500" loading="lazy" alt=""></picture>
<span class="n">{e(d['name'])}</span><h3>{d['h']}</h3><p>{d['who']}</p><span class="l">{two(lang)}</span></a></li>'''

if __name__ == '__main__':
    repos = [r for g in GROUPS for r, _ in g[2]]
    with ThreadPoolExecutor(6) as ex:
        data = dict(zip(repos, ex.map(read, repos)))
    n = len(UTAMA); more = len(repos) - n
    PAGES = {
        'index.html': (True, 'Demo', f'{n} demo untuk masalah kerja sehari-hari', 'Masalah mana yang mirip dengan di tempat Anda?', f'Ada {n} demo yang bisa langsung dicoba di browser, tanpa mendaftar. Pilih satu untuk membaca ringkasannya dulu, lalu buka demonya.', f'{n} demos you can try right in your browser, without signing up. Pick one to read a short summary first, then open the demo.', '', f'<a class="go" href="lainnya.html">{two(f"Lihat {more} demo lainnya →", f"See {more} more demos →")}</a>'),
        'lainnya.html': (False, 'Demo lainnya', f'{more} demo lainnya', 'Demo lainnya', f'Ada {more} demo lagi untuk kebutuhan yang lebih khusus. Semuanya juga bisa langsung dicoba di browser, tanpa mendaftar.', f'{more} more demos for more specific needs. They also run right in your browser, without signing up.', f'<a class="go" href="./">{two("← Demo utama")}</a>', f'<a class="go" href="./">{two("← Kembali ke demo utama")}</a>'),
    }
    for f, (utama, title, og, h1, lead, lead_en, up, down) in PAGES.items():
        G = bagi(utama)
        nav = ''.join(f'<a href="#{k}">{two(t)}</a>' for k, t, _ in G)
        body = '\n'.join(f'<section class="w" id="{k}"><h2>{two(t)}</h2><ul>\n' + '\n'.join(card(r, l, data[r], z) for (r, l), z in zip(L, SIZES.get(len(L), 's' * len(L)))) + '\n</ul></section>' for k, t, L in G)
        page = (HERE / 'page.html').read_text()
        for a, b in (('/* @@FONTS@@ */', (HERE / 'fonts.css').read_text()), ('@@TITLE@@', title), ('@@TITLE_EN@@', ENG[title]), ('@@OG@@', og), ('@@H1@@', two(h1)), ('@@LEAD@@', two(lead, lead_en)), ('@@UP@@', up), ('@@DOWN@@', down), ('@@NAV@@', nav), ('@@BODY@@', body)):
            page = page.replace(a, b)
        (HERE / f).write_text(page)
    print(n, '+', more, 'demos')
