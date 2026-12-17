"""Adds (or refreshes) a "Travel guides" block before the footer of each destination page,
linking to that destination's blog articles. Idempotent. Run after tools/blog/build.py:

    python3 tools/blog/link_guides.py
"""
import glob, html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# page -> slugs to show, in order (only slugs that exist are used)
GROUPS = {
    'cun': (['cancun-airport-transfers.html', 'cancun-airport-to-tulum.html', 'cancun-airport-to-playa-del-carmen.html',
             'cancun-airport-to-hotel-zone.html', 'cancun-airport-taxi-uber-shuttle.html', 'playa-del-carmen-transfers.html',
             'es/transporte-aeropuerto-cancun.html'],
            ['cancun-airport-to-tulum-how-to-get-there', 'aeropuerto-cancun-a-tulum-y-playa-del-carmen', 'cancun-airport-arrival-guide',
             'cancun-to-playa-del-carmen', 'cancun-vs-playa-del-carmen-vs-tulum', 'how-early-to-leave-for-cancun-airport',
             'tulum-airport-vs-cancun-airport', 'uber-cancun-tulum-los-cabos']),
    'tqo': (['tulum-airport-transfers.html', 'tulum-airport-to-tulum-hotel-zone.html', 'es/transporte-aeropuerto-tulum.html'],
            ['tulum-airport-guide', 'aeropuerto-tulum-taxi-precio', 'getting-around-tulum', 'tulum-airport-vs-cancun-airport',
             'cancun-airport-to-tulum-how-to-get-there', 'aeropuerto-cancun-a-tulum-y-playa-del-carmen']),
    'sjd': (['los-cabos-transfers.html', 'los-cabos-airport-taxi-uber-shuttle.html', 'es/transporte-aeropuerto-los-cabos.html'],
            ['los-cabos-airport-arrival-guide', 'cabo-san-lucas-vs-san-jose-del-cabo', 'cabo-airport-sjd-vs-csl', 'uber-cancun-tulum-los-cabos']),
    'mty': (['monterrey-airport-transfers.html', 'es/transporte-aeropuerto-monterrey.html'],
            ['aeropuerto-monterrey-a-san-pedro', 'uber-aeropuerto-monterrey', 'monterrey-business-trip-guide']),
    'ibz': (['ibiza-airport-transfers.html', 'es/traslados-aeropuerto-ibiza.html'],
            ['ibiza-airport-to-san-antonio-playa-den-bossa', 'ibiza-clubs-how-to-get-there', 'ibiza-a-formentera']),
}
# Non-blog pages to feature first in a group's guides block
FEATURE = {
    'en': ('/tulum-festival-season', '', 'Festival season', 'Tulum Festival Season 2027: every party, flyer and ticket in one calendar'),
    'es': ('/tulum-festival-season', ' hreflang="en"', 'Temporada de festivales', 'Tulum Festival Season 2027: todas las fiestas, flyers y boletos (en inglés)'),
}
FEATURED_GROUPS = ('cun', 'tqo')
TXT = {
    'en': dict(eyebrow='Travel guides', h2='Plan your <em>trip</em>', all='All travel guides', other=' (in Spanish)', blog='/blog'),
    'es': dict(eyebrow='Guías de viaje', h2='Planea tu <em>viaje</em>', all='Todas las guías', other=' (en inglés)', blog='/es/blog'),
}
CSS = '''<style id="guides-css">
.guides{padding:90px 0;background:var(--dark-teal,#00272B);border-top:1px solid rgba(159,225,203,.14)}
.guides .g-eyebrow{display:block;font-size:13px;letter-spacing:1.3px;text-transform:uppercase;color:#9FE1CB;font-weight:500;margin-bottom:14px}
.guides h2{font-family:'Cormorant Garamond',serif;font-size:clamp(32px,4vw,52px);font-weight:300;color:#fff;line-height:1.1;margin-bottom:30px}
.guides h2 em{color:#B8EDDB}
.guides ul{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,340px),1fr));gap:14px}
.guides li a{display:grid;gap:6px;height:100%;padding:20px 22px;border:1px solid rgba(159,225,203,.28);color:#fff;font-size:17px;line-height:1.45;transition:border-color .3s,background .3s}
.guides li a:hover{border-color:#9FE1CB;background:rgba(159,225,203,.06)}
.guides li span{font-size:12.5px;letter-spacing:1.1px;text-transform:uppercase;color:#9FE1CB}
.guides .g-all{display:inline-block;margin-top:26px;font-size:13px;letter-spacing:1.4px;text-transform:uppercase;color:#B8EDDB;border-bottom:1px solid rgba(159,225,203,.28);padding-bottom:3px}
@media(max-width:760px){.guides{padding:60px 0}}
</style>'''


def main():
    posts = {}
    for f in glob.glob(os.path.join(ROOT, '_blog/posts/*.json')):
        p = json.load(open(f, encoding='utf8'))
        posts[p['slug']] = p
    for dest, (pages, slugs) in GROUPS.items():
        for page in pages:
            path = os.path.join(ROOT, page)
            t = open(path, encoding='utf8').read()
            lang = 'es' if page.startswith('es/') else 'en'
            x = TXT[lang]
            items = [posts[s] for s in slugs if s in posts]
            items = [p for p in items if p['lang'] == lang] + [p for p in items if p['lang'] != lang]
            t = re.sub(r'\n*<section class="guides" id="guides">.*?</section>\n*', '\n\n', t, flags=re.S)
            t = re.sub(r'\n{2,}<footer>', '\n\n<footer>', t, count=1)
            t = re.sub(r'\n?<style id="guides-css">.*?</style>', '', t, flags=re.S)
            if items:
                lis = ''.join('<li><a href="%s"%s><span>%s</span>%s%s</a></li>' % (
                    ('/blog/' if p['lang'] == 'en' else '/es/blog/') + p['slug'],
                    '' if p['lang'] == lang else ' hreflang="%s"' % p['lang'],
                    html.escape(p['category']), html.escape(p['h1']), '' if p['lang'] == lang else x['other']) for p in items)
                if dest in FEATURED_GROUPS:
                    fh, fhl, fk, ft = FEATURE[lang]
                    lis = '<li><a href="%s"%s><span>%s</span>%s</a></li>' % (fh, fhl, html.escape(fk), html.escape(ft)) + lis
                sec = ('<section class="guides" id="guides"><div class="wrap"><span class="g-eyebrow">%s</span><h2>%s</h2>'
                       '<ul>%s</ul><a class="g-all" href="%s">%s &rarr;</a></div></section>\n') % (x['eyebrow'], x['h2'], lis, x['blog'], x['all'])
                t = t.replace('\n\n<footer>', '\n\n' + sec + '\n<footer>', 1)
                t = t.replace('</head>', CSS + '\n</head>', 1)
            open(path, 'w', encoding='utf8').write(t)
            print(page, len(items))


if __name__ == '__main__':
    main()
