#!/usr/bin/env python3
"""Reads the title, lead and picture of every live introduction page and writes index.html + img/.
Run after an introduction changes: python3 build.py   (needs Pillow)"""
import html, io, re, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image

HERE = Path(__file__).parent
SITE = 'https://yonaa.github.io/'
ID, EN, TWO = 'Bahasa Indonesia', 'Bahasa Inggris', 'Indonesia dan Inggris'
# The one list for the main page, lainnya.html, the README and the offline package. Priorities: "Portfolio Assesment" sheet.
GROUPS = [
    ('operasi', 'Operasi dan lapangan', [('armada', ID), ('tepati', TWO), ('dapur-raya', TWO), ('alur-kerja', TWO), ('pit-flow', TWO), ('sld-review', TWO)]),
    ('penjualan', 'Penjualan dan pengadaan', [('sales-crm', EN), ('order-portal', TWO), ('eproc-portal', TWO), ('vendor-portal', TWO), ('promo-lens', TWO), ('gaid', TWO), ('jamuan', TWO)]),
    ('karyawan', 'Karyawan dan pelatihan', [('hris-portal', TWO), ('careers-portal', TWO), ('time-blocking', TWO), ('kelana', TWO), ('silabus', TWO), ('rekanan-studio', TWO)]),
    ('keputusan', 'Analisis dan keputusan', [('flowos-radial', EN), ('risk-register', TWO), ('akar-map', EN), ('simpul', TWO), ('tuntas', TWO), ('cakrawala', TWO), ('usut', TWO), ('selisik', TWO), ('nalar-studio', TWO), ('tayang', TWO)]),
]
UTAMA = {'hris-portal', 'eproc-portal', 'order-portal', 'armada', 'tepati', 'flowos-radial', 'vendor-portal', 'simpul', 'risk-register', 'sales-crm', 'akar-map'}  # P1 and P2: the main page. The rest is on lainnya.html
def bagi(utama):
    """the sections of one page, without empty ones"""
    return [(k, t, l) for k, t, L in GROUPS if (l := [x for x in L if (x[0] in UTAMA) == utama])]

def get(url):
    with urllib.request.urlopen(url, timeout=30) as r:
        return r.read()

def read(repo):
    s = get(SITE + repo + '/').decode()
    def one(p):
        m = re.search(p, s, re.S)
        if not m: raise SystemExit(f'{repo}: nothing found for {p}')
        return html.unescape(re.sub('<.*?>', '', m[1])).strip()
    pic = one(r'og:image" content="([^"]+)"')
    for t in ('dark', 'light'):
        i = Image.open(io.BytesIO(get(pic.replace('-dark.', f'-{t}.')))).convert('RGB')
        i.crop((0, 0, i.width, min(i.height, i.width * 10 // 16))).resize((800, 500), Image.LANCZOS).save(HERE / 'img' / f'{repo}-{t}.webp', quality=80)
    return {'name': one(r'<title>(.*?)</title>').split(' · ')[0], 'h': one(r'<h1[^>]*>(.*?)</h1>'), 'who': one(r'class="lead">(.*?)</p>').split('. ')[0].rstrip('.')}

# bento sizes by position, 4 columns: b = 2x2, d = 2x1, x = full row, s = 1x1. Every length here fills its rows.
SIZES = {1: ['d x'], 2: 'dd', 3: 'bdd', 4: 'bssd', 5: 'bssss', 6: 'bssbss'}

def card(repo, lang, d, size):
    e = html.escape
    return f'''<li class="{size}"><a class="card" href="/{repo}/"><picture><source srcset="img/{repo}-light.webp" media="(prefers-color-scheme:light)"><img src="img/{repo}-dark.webp" width="800" height="500" loading="lazy" alt=""></picture>
<span class="n">{e(d['name'])}</span><h3>{e(d['h'])}</h3><p>{e(d['who'])}.</p><span class="l">{lang}</span></a></li>'''

if __name__ == '__main__':
    repos = [r for g in GROUPS for r, _ in g[2]]
    with ThreadPoolExecutor(6) as ex:
        data = dict(zip(repos, ex.map(read, repos)))
    n = len(UTAMA); more = len(repos) - n
    PAGES = {
        'index.html': (True, 'Demo', f'{n} demo untuk masalah kerja sehari-hari', 'Masalah mana yang mirip dengan di tempat Anda?', f'Ada {n} demo yang bisa langsung dicoba di browser, tanpa mendaftar. Pilih satu untuk membaca ringkasannya dulu, lalu buka demonya.', '', f'<a class="go" href="lainnya.html">Lihat {more} demo lainnya →</a>'),
        'lainnya.html': (False, 'Demo lainnya', f'{more} demo lainnya', 'Demo lainnya', f'Ada {more} demo lagi untuk kebutuhan yang lebih khusus. Semuanya juga bisa langsung dicoba di browser, tanpa mendaftar.', '<a class="go" href="./">← Demo utama</a>', '<a class="go" href="./">← Kembali ke demo utama</a>'),
    }
    for f, (utama, title, og, h1, lead, up, down) in PAGES.items():
        G = bagi(utama)
        nav = ''.join(f'<a href="#{k}">{t}</a>' for k, t, _ in G)
        body = '\n'.join(f'<section class="w" id="{k}"><h2>{t}</h2><ul>\n' + '\n'.join(card(r, l, data[r], z) for (r, l), z in zip(L, SIZES.get(len(L), 's' * len(L)))) + '\n</ul></section>' for k, t, L in G)
        page = (HERE / 'page.html').read_text()
        for a, b in (('/* @@FONTS@@ */', (HERE / 'fonts.css').read_text()), ('@@TITLE@@', title), ('@@OG@@', og), ('@@H1@@', h1), ('@@LEAD@@', lead), ('@@UP@@', up), ('@@DOWN@@', down), ('@@NAV@@', nav), ('@@BODY@@', body)):
            page = page.replace(a, b)
        (HERE / f).write_text(page)
    print(n, '+', more, 'demos')
