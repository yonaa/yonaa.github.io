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
GROUPS = [
    ('operasi', 'Operasi dan lapangan', [('armada', ID), ('dapur-raya', TWO), ('alur-kerja', TWO), ('roll-plan', EN), ('pit-flow', TWO), ('sld-review', EN)]),
    ('penjualan', 'Penjualan dan pengadaan', [('sales-crm', EN), ('order-portal', TWO), ('promo-lens', EN), ('gaid', ID), ('eproc-portal', EN), ('vendor-portal', TWO)]),
    ('karyawan', 'Karyawan dan pelatihan', [('hris-portal', EN), ('careers-portal', TWO), ('time-blocking', EN), ('kelana', ID), ('silabus', ID)]),
    ('keputusan', 'Analisis dan keputusan', [('flowos-radial', EN), ('risk-register', TWO), ('akar-map', EN), ('tuntas', TWO), ('cakrawala', TWO), ('usut', TWO), ('selisik', TWO), ('simpul', TWO), ('nalar-studio', EN), ('tayang', EN)]),
]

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

# bento sizes by position, 4 columns: b = 2x2, d = 2x1, s = 1x1. Fills 2 full rows for 5 demos, 3 for 6 and 4 for 8 to 10.
SIZES = {5: 'bssss', 6: 'bssbss', 8: 'bssbssdd', 9: 'bssbssdss', 10: 'bssbssssss'}

def card(repo, lang, d, size):
    e = html.escape
    return f'''<li class="{size}"><a class="card" href="/{repo}/"><picture><source srcset="img/{repo}-light.webp" media="(prefers-color-scheme:light)"><img src="img/{repo}-dark.webp" width="800" height="500" loading="lazy" alt=""></picture>
<span class="n">{e(d['name'])}</span><h3>{e(d['h'])}</h3><p>{e(d['who'])}.</p><span class="l">{lang}</span></a></li>'''

if __name__ == '__main__':
    repos = [r for g in GROUPS for r, _ in g[2]]
    with ThreadPoolExecutor(6) as ex:
        data = dict(zip(repos, ex.map(read, repos)))
    nav = ''.join(f'<a href="#{k}">{t}</a>' for k, t, _ in GROUPS)
    body = '\n'.join(f'<section class="w" id="{k}"><h2>{t}</h2><ul>\n' + '\n'.join(card(r, l, data[r], z) for (r, l), z in zip(L, SIZES.get(len(L), 's' * len(L)))) + '\n</ul></section>' for k, t, L in GROUPS)
    page = (HERE / 'page.html').read_text()
    for a, b in (('/* @@FONTS@@ */', (HERE / 'fonts.css').read_text()), ('@@NAV@@', nav), ('@@BODY@@', body), ('@@N@@', str(len(repos)))):
        page = page.replace(a, b)
    (HERE / 'index.html').write_text(page)
    print(len(repos), 'demos')
