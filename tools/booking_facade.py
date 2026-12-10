"""Makes the booking engine load on demand instead of with the page.

The GoodJourney iframe pulls about 2.5 MB of scripts (plus tag manager, chat
and pixel) the moment a page opens, which makes phones slow. This replaces each
<iframe class="bp-frame"> with a light booking card:

  - on phones and tablets the real engine loads when the visitor taps the card;
  - on desktops it loads by itself shortly after the page has finished loading.

Idempotent: run again any time. From the repo root:  python3 tools/booking_facade.py
"""
import glob, html, re

TXT = {
    'en': dict(h='See your price', sub='Pickup, destination, date and vehicle. One fixed price for the whole vehicle.',
               f=['Pickup', 'Drop-off', 'Date and time', 'Passengers'], go='See prices and book', wait='Loading booking…'),
    'es': dict(h='Ve tu precio', sub='Recogida, destino, fecha y vehículo. Un precio fijo por todo el vehículo.',
               f=['Recogida', 'Destino', 'Fecha y hora', 'Pasajeros'], go='Ver precios y reservar', wait='Cargando reservas…'),
}

CSS = '''<style id="bp-lazy-css">
.bp-lazy{display:grid;gap:10px;align-content:start;height:auto!important;min-height:0;padding:18px 16px;background:#fff;border-radius:2px;color:#00272B;cursor:pointer;text-align:left;border:0;width:100%;font:inherit}
.bp-lazy .bp-h{font-family:'Cormorant Garamond',serif;font-size:26px;font-weight:600;line-height:1.1;color:#00272B}
.bp-lazy .bp-sub{font-size:14.5px;line-height:1.45;color:#3d5558}
.bp-lazy .bp-f{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.bp-lazy .bp-f span{display:block;border:1px solid #d6e2e0;border-radius:6px;padding:10px 11px;font-size:14px;color:#5b7174;background:#f7faf9}
.bp-lazy .bp-go{display:flex;align-items:center;justify-content:center;gap:8px;min-height:48px;border-radius:2px;background:#00272B;color:#fff;font-size:14px;letter-spacing:1.2px;text-transform:uppercase;font-weight:500}
.bp-lazy:hover .bp-go,.bp-lazy:focus-visible .bp-go{background:#046567}
.bp-lazy:focus-visible{outline:3px solid #9FE1CB;outline-offset:3px}
.bp-lazy.bp-loading .bp-go{background:#046567}
@media(min-width:981px){.bp-lazy{min-height:clamp(500px,calc(100vh - 240px),660px)}}
</style>'''

JS = '''<script id="bp-lazy-js">
(function(){
  function load(el){
    if(el.getAttribute('data-done'))return;el.setAttribute('data-done','1');
    el.classList.add('bp-loading');var g=el.querySelector('.bp-go');if(g)g.textContent=el.getAttribute('data-wait');
    var f=document.createElement('iframe');f.className='bp-frame';f.src=el.getAttribute('data-src');f.title=el.getAttribute('data-title');f.setAttribute('allow','geolocation');
    f.style.position='absolute';f.style.left='-9999px';f.style.visibility='hidden';
    var swap=function(){if(!f.parentNode)return;f.style.position='';f.style.left='';f.style.visibility='';if(el.parentNode)el.parentNode.removeChild(el)};
    f.addEventListener('load',swap);setTimeout(swap,6000);el.parentNode.insertBefore(f,el.nextSibling);
  }
  var cards=document.querySelectorAll('.bp-lazy');
  cards.forEach(function(el){el.addEventListener('click',function(){load(el)})});
  if(window.matchMedia&&window.matchMedia('(min-width:981px) and (hover:hover)').matches){
    var go=function(){setTimeout(function(){cards.forEach(load)},1200)};
    if(document.readyState==='complete')go();else window.addEventListener('load',go);
  }
})();
</script>'''

IFRAME = re.compile(r'<iframe class="bp-frame" src="([^"]+)" title="([^"]*)" allow="geolocation" loading="lazy"></iframe>')


def card(m):
    src, title = m.group(1), m.group(2)
    lang = 'es' if 'language=es' in src else 'en'
    t = TXT[lang]
    fields = ''.join('<span>%s</span>' % html.escape(x) for x in t['f'])
    return ('<button type="button" class="bp-frame bp-lazy" data-src="%s" data-title="%s" data-wait="%s" aria-label="%s">'
            '<span class="bp-h">%s</span><span class="bp-sub">%s</span><span class="bp-f">%s</span>'
            '<span class="bp-go">%s &rarr;</span></button>') % (
        src, title, html.escape(t['wait']), html.escape(t['go']), html.escape(t['h']), html.escape(t['sub']), fields, html.escape(t['go']))


def process(f):
    t = open(f, encoding='utf8').read()
    n = len(IFRAME.findall(t))
    if not n and 'bp-lazy' not in t:
        return 0
    t = IFRAME.sub(card, t)
    t = re.sub(r'\n?<style id="bp-lazy-css">.*?</style>', '', t, flags=re.S)
    t = re.sub(r'\n?<script id="bp-lazy-js">.*?</script>', '', t, flags=re.S)
    t = t.replace('</head>', CSS + '\n</head>', 1)
    i = t.rindex('</body>')
    t = t[:i] + JS + '\n' + t[i:]
    open(f, 'w', encoding='utf8').write(t)
    return n


if __name__ == '__main__':
    total = 0
    for f in sorted(glob.glob('*.html') + glob.glob('es/*.html')):
        n = process(f)
        if n:
            print(f, n)
        total += n
    print('booking widgets converted:', total)
