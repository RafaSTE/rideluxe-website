"""Rewrites the top menu on every page: Destinations dropdown + Fleet, Rates, App, Blog.

Idempotent. Run from the repo root:  python3 tools/nav.py [files...]
With no arguments it processes every .html page in the root, es/, blog/ and es/blog/.
"""
import glob, re, sys

DEST = {
    'en': [('/cancun-airport-transfers', 'Cancun Airport'),
           ('/tulum-airport-transfers', 'Tulum Airport'),
           ('/los-cabos-transfers', 'Los Cabos Airport'),
           ('/monterrey-airport-transfers', 'Monterrey Airport'),
           ('/ibiza-airport-transfers', 'Ibiza Airport')],
    'es': [('/es/transporte-aeropuerto-cancun', 'Aeropuerto Cancún'),
           ('/es/transporte-aeropuerto-tulum', 'Aeropuerto Tulum'),
           ('/es/transporte-aeropuerto-los-cabos', 'Aeropuerto Los Cabos'),
           ('/es/transporte-aeropuerto-monterrey', 'Aeropuerto Monterrey'),
           ('/es/traslados-aeropuerto-ibiza', 'Aeropuerto Ibiza')],
}
MAIN = {
    'en': [('/fleet', 'Fleet'), ('/rates', 'Rates'), ('/app', 'App'), ('/blog', 'Blog')],
    'es': [('/fleet', 'Flota'), ('/rates', 'Tarifas'), ('/app', 'App'), ('/es/blog', 'Blog')],
}
LABEL = {'en': 'Destinations', 'es': 'Destinos'}
# Seasonal link shown right after Destinations (set to {} to hide it after the season)
SEASON = {'en': ('/tulum-festival-season', 'Festival Season', ''),
          'es': ('/tulum-festival-season', 'Festivales Tulum', ' hreflang="en"')}

CSS = '''<style id="nav-dd">
nav .dd{position:relative;display:flex;align-items:center}
nav .dd-btn{background:none;border:0;padding:0;margin:0;cursor:pointer;font-family:inherit;color:#fff;text-transform:uppercase;display:inline-flex;align-items:center;gap:8px;white-space:nowrap}
nav .dd-btn:after{content:'';width:6px;height:6px;border-right:1.5px solid currentColor;border-bottom:1.5px solid currentColor;transform:translateY(-2px) rotate(45deg);transition:transform .25s}
nav .dd.open .dd-btn:after{transform:translateY(1px) rotate(-135deg)}
nav .dd-btn:focus-visible,nav .dd-menu a:focus-visible{outline:2px solid var(--mint,#9FE1CB);outline-offset:4px}
nav .dd-menu{display:none}
nav .dd-menu a:after{display:none!important}
nav .links a.nav-season{color:var(--mint,#9FE1CB)!important}
@media(min-width:981px){
  nav .dd-btn{font-size:11.5px;letter-spacing:.9px;font-weight:500}
  nav .dd-menu{position:absolute;top:calc(100% + 18px);left:-22px;min-width:250px;background:rgba(0,39,43,.97);backdrop-filter:blur(14px);border:1px solid rgba(159,225,203,.28);padding:10px 0;box-shadow:0 18px 40px rgba(0,0,0,.35);z-index:5}
  nav .dd-menu:before{content:'';position:absolute;left:0;right:0;top:-20px;height:20px}
  nav .dd:hover .dd-menu,nav .dd:focus-within .dd-menu,nav .dd.open .dd-menu{display:block}
  nav .dd:hover .dd-btn:after,nav .dd:focus-within .dd-btn:after{transform:translateY(1px) rotate(-135deg)}
  nav .dd-menu a{display:block;padding:12px 22px;letter-spacing:1px!important}
  nav .dd-menu a:hover,nav .dd-menu a:focus-visible{background:rgba(159,225,203,.12)}
}
@media(min-width:1320px){nav .dd-btn{font-size:12.5px;letter-spacing:1.4px}}
@media(max-width:980px){
  nav .links{justify-content:flex-start!important;overflow-y:auto;padding:92px 0 44px;gap:20px!important}
  nav .links>:first-child{margin-top:auto}
  nav .links>:last-child{margin-bottom:auto}
  nav .dd{flex-direction:column;gap:0}
  nav .dd-btn{display:none}
  nav .dd-menu{display:flex!important;flex-direction:column;align-items:center;gap:15px;padding:0 28px 18px;border-bottom:1px solid rgba(159,225,203,.25)}
  nav .dd-menu a{font-size:14px!important;letter-spacing:1.6px!important;color:#9FE1CB!important}
}
</style>'''

JS = '''<script id="nav-dd-js">
(function(){
  function close(d){d.classList.remove('open');var b=d.querySelector('.dd-btn');if(b)b.setAttribute('aria-expanded','false')}
  document.querySelectorAll('nav .dd-btn').forEach(function(b){
    b.addEventListener('click',function(e){e.stopPropagation();var d=b.parentNode,o=!d.classList.contains('open');d.classList.toggle('open',o);b.setAttribute('aria-expanded',o?'true':'false')});
  });
  document.addEventListener('click',function(e){document.querySelectorAll('nav .dd.open').forEach(function(d){if(!d.contains(e.target))close(d)})});
  document.addEventListener('keydown',function(e){if(e.key==='Escape')document.querySelectorAll('nav .dd.open').forEach(function(d){close(d);d.querySelector('.dd-btn').focus()})});
})();
</script>'''


def page_path(f):
    p = '/' + f[:-5]
    if p.endswith('/index'):
        p = p[:-6] or '/'
    return p


def build_links(lang, here, lang_link, cta):
    cur = lambda href: ' aria-current="page"' if href == here else ''
    blog_here = here.startswith('/blog') or here.startswith('/es/blog')
    out = ['  <div class="links">',
           '    <div class="dd">',
           '      <button class="dd-btn" type="button" aria-expanded="false" aria-haspopup="true">%s</button>' % LABEL[lang],
           '      <div class="dd-menu">']
    for href, label in DEST[lang]:
        out.append('        <a href="%s"%s>%s</a>' % (href, cur(href), label))
    out += ['      </div>', '    </div>']
    if lang in SEASON:
        href, label, hl = SEASON[lang]
        out.append('    <a href="%s" class="nav-season"%s%s>%s</a>' % (href, hl, cur(href), label))
    for href, label in MAIN[lang]:
        c = cur(href) or (' aria-current="page"' if label == 'Blog' and blog_here else '')
        out.append('    <a href="%s"%s>%s</a>' % (href, c, label))
    if lang_link:
        out.append('    ' + lang_link)
    out.append('    ' + cta)
    out.append('  </div>')
    return '\n'.join(out)


def process(f):
    t = open(f, encoding='utf8').read()
    m = re.search(r'  <div class="links">\n.*?\n  </div>(?=\n  <button class="burger")', t, re.S)
    if not m:
        print('SKIP (no nav):', f)
        return
    block = m.group(0)
    lang = 'es' if re.search(r'<html[^>]*lang="es"', t) else 'en'
    lang_link = re.search(r'<a href="[^"]*"(?: hreflang="[^"]+")? lang="[^"]+">[A-Z]{2}</a>', block)
    cta = re.search(r'<a href="[^"]*" class="nav-cta">[^<]*</a>', block)
    assert cta, f
    new = build_links(lang, page_path(f), lang_link.group(0) if lang_link else None, cta.group(0))
    t = t.replace(block, new)
    t = re.sub(r'\n?<style id="nav-dd">.*?</style>', '', t, flags=re.S)
    t = re.sub(r'\n?<script id="nav-dd-js">.*?</script>', '', t, flags=re.S)
    t = t.replace('</head>', CSS + '\n</head>', 1)
    i = t.rindex('</body>')
    t = t[:i] + JS + '\n' + t[i:]
    open(f, 'w', encoding='utf8').write(t)
    print('ok', lang, f)


if __name__ == '__main__':
    files = sys.argv[1:] or sorted(glob.glob('*.html') + glob.glob('es/*.html') + glob.glob('blog/*.html') + glob.glob('es/blog/*.html'))
    for f in files:
        process(f)
