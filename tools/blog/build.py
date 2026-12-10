"""Builds the Ride Luxe blog from _blog/posts/*.json.

Outputs:
  blog/<slug>.html        English articles   -> rideluxe.mx/blog/<slug>
  es/blog/<slug>.html     Spanish articles   -> rideluxe.mx/es/blog/<slug>
  blog.html, es/blog.html Blog home pages    -> rideluxe.mx/blog, rideluxe.mx/es/blog
  sitemap.xml             blog URLs replaced

The menu, footer, fonts and site styles are copied from a live page at build
time (cancun-airport-to-tulum.html for English, es/transporte-aeropuerto-cancun.html
for Spanish), so the blog always matches the rest of the site.

Run from the repo root:  python3 tools/blog/build.py
"""
import datetime, glob, html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SITE = 'https://rideluxe.mx'
TODAY = datetime.date.today().isoformat()
BOOK = {'en': 'https://book.serendipityexperiencesmx.com/?f=f7lmzlai&amp;language=en',
        'es': 'https://book.serendipityexperiencesmx.com/?f=f7lmzlai&amp;language=es'}
WA = 'https://wa.me/529841814911'
TA = 'https://www.tripadvisor.com/Attraction_Review-g150813-d24043854-Reviews-Serendipity_Travel_Experiences-Tulum_Yucatan_Peninsula.html'
AUTHOR = 'Rafael Linares'

DEST = {
    'cun': {'en': 'Cancun & Riviera Maya', 'es': 'Cancún y Riviera Maya',
            'route': {'en': '/cancun-airport-transfers', 'es': '/es/transporte-aeropuerto-cancun'}},
    'tqo': {'en': 'Tulum', 'es': 'Tulum',
            'route': {'en': '/tulum-airport-transfers', 'es': '/es/transporte-aeropuerto-tulum'}},
    'sjd': {'en': 'Los Cabos', 'es': 'Los Cabos',
            'route': {'en': '/los-cabos-transfers', 'es': '/es/transporte-aeropuerto-los-cabos'}},
    'mty': {'en': 'Monterrey', 'es': 'Monterrey',
            'route': {'en': '/monterrey-airport-transfers', 'es': '/es/transporte-aeropuerto-monterrey'}},
    'ibz': {'en': 'Ibiza', 'es': 'Ibiza',
            'route': {'en': '/ibiza-airport-transfers', 'es': '/es/traslados-aeropuerto-ibiza'}},
    'all': {'en': 'Mexico', 'es': 'México',
            'route': {'en': '/rates', 'es': '/es'}},
}
DEST_ORDER = ['cun', 'tqo', 'sjd', 'mty', 'ibz', 'all']

IMG = {
    'tulum-suburban.jpg': {'en': 'Black Chevrolet Suburban ready for a private transfer in Tulum',
                           'es': 'Chevrolet Suburban negra lista para un traslado privado en Tulum'},
    'chauffeur-vclass.jpg': {'en': 'Ride Luxe chauffeur opening the door of a Mercedes V-Class',
                             'es': 'Chofer de Ride Luxe abriendo la puerta de una Mercedes V-Class'},
    'hero.jpg': {'en': 'Traveler stepping out of a Ride Luxe Mercedes V-Class',
                 'es': 'Viajera bajando de una Mercedes V-Class de Ride Luxe'},
    'private-hiace.jpg': {'en': 'Ride Luxe driver next to a Toyota Hiace van',
                          'es': 'Chofer de Ride Luxe junto a una camioneta Toyota Hiace'},
    'arrival-cta.jpg': {'en': 'Travelers arriving at their destination with Ride Luxe',
                        'es': 'Viajeros llegando a su destino con Ride Luxe'},
    'luxury-vclass.jpg': {'en': 'Passengers relaxing inside a Mercedes V-Class',
                          'es': 'Pasajeros dentro de una Mercedes V-Class'},
    'monterrey-city.jpg': {'en': 'Aerial view of Monterrey', 'es': 'Vista aérea de Monterrey'},
    'chauffeur.jpg': {'en': 'Ride Luxe chauffeur at the wheel', 'es': 'Chofer de Ride Luxe al volante'},
    'premium-sprinter.jpg': {'en': 'Interior of a Mercedes Sprinter at night',
                             'es': 'Interior de una Mercedes Sprinter de noche'},
    'ondemand-experience.jpg': {'en': 'Friends riding in a private chauffeured van',
                                'es': 'Amigos viajando en una camioneta privada con chofer'},
    'suburban-interior.jpg': {'en': 'Leather seats inside a Chevrolet Suburban',
                              'es': 'Asientos de piel dentro de una Chevrolet Suburban'},
    'suburban-third-row.jpg': {'en': 'Third row seats inside a Chevrolet Suburban',
                               'es': 'Tercera fila de asientos de una Chevrolet Suburban'},
    'economy-avanza.jpg': {'en': 'Toyota Avanza used for Economy transfers',
                           'es': 'Toyota Avanza para traslados Economy'},
    'monterrey-sunset.jpg': {'en': 'Sunset over the mountains of Monterrey',
                             'es': 'Atardecer sobre las montañas de Monterrey'},
    'riviera-jungle-road.jpg': {'en': 'Private van on a jungle road in the Riviera Maya',
                                'es': 'Camioneta privada en un camino de selva de la Riviera Maya'},
    'chauffeur-driving.jpg': {'en': 'Chauffeur driving a private transfer',
                              'es': 'Chofer manejando un traslado privado'},
    'caribbean-hammock.jpg': {'en': 'Hammock over the turquoise Caribbean Sea',
                              'es': 'Hamaca sobre el mar Caribe turquesa'},
    'sea-sunset.jpg': {'en': 'Waves at sunset on the Pacific coast',
                       'es': 'Olas al atardecer en la costa del Pacífico'},
    'cenote-light.jpg': {'en': 'Sunlight falling into a cenote near Tulum',
                         'es': 'Rayo de sol dentro de un cenote cerca de Tulum'},
    'yacht-caribbean.jpg': {'en': 'Boat crossing deep blue water',
                            'es': 'Barco cruzando el mar azul'},
}
# Photo credits for images that are not Ride Luxe's own (free licenses, credit given anyway)
CREDIT = {
    'caribbean-hammock.jpg': 'Photo: emiliano-lg / Pexels',
    'sea-sunset.jpg': 'Photo: dantemunozphoto / Pexels',
    'cenote-light.jpg': 'Photo: Jared Rice / Unsplash',
    'yacht-caribbean.jpg': 'Photo: Alina Kacharho / Unsplash',
}
HERO = {
    'cancun-airport-to-tulum-how-to-get-there': 'riviera-jungle-road.jpg',
    'cancun-airport-arrival-guide': 'chauffeur-vclass.jpg',
    'tulum-airport-vs-cancun-airport': 'tulum-suburban.jpg',
    'aeropuerto-cancun-a-tulum-y-playa-del-carmen': 'private-hiace.jpg',
    'los-cabos-airport-arrival-guide': 'arrival-cta.jpg',
    'cabo-san-lucas-vs-san-jose-del-cabo': 'sea-sunset.jpg',
    'aeropuerto-monterrey-a-san-pedro': 'monterrey-city.jpg',
    'ibiza-airport-to-san-antonio-playa-den-bossa': 'chauffeur.jpg',
    'ibiza-clubs-how-to-get-there': 'premium-sprinter.jpg',
    'uber-cancun-tulum-los-cabos': 'ondemand-experience.jpg',
    'tulum-airport-guide': 'chauffeur-driving.jpg',
    'aeropuerto-tulum-taxi-precio': 'economy-avanza.jpg',
    'cancun-to-playa-del-carmen': 'luxury-vclass.jpg',
    'cancun-vs-playa-del-carmen-vs-tulum': 'caribbean-hammock.jpg',
    'how-early-to-leave-for-cancun-airport': 'suburban-interior.jpg',
    'getting-around-tulum': 'cenote-light.jpg',
    'cabo-airport-sjd-vs-csl': 'suburban-third-row.jpg',
    'uber-aeropuerto-monterrey': 'monterrey-sunset.jpg',
    'monterrey-business-trip-guide': 'hero.jpg',
    'ibiza-a-formentera': 'yacht-caribbean.jpg',
}
INDEX_IMG = 'riviera-jungle-road.jpg'

T = {
    'en': dict(
        blog='Blog', home='Ride Luxe', answer='Quick answer', by='By', updated='Updated',
        published='Published', minread='min read', faq='Frequently asked questions', sources='Sources',
        sources_note='Facts checked against these sources in', more='More guides', all='All',
        book_k='Private transfer', book_btn='See your price', book_more='Route details',
        book_p='Fixed price for the whole vehicle, your driver tracking your flight, 60 minutes of free waiting and a live tracking link with the driver’s photo and plate.',
        ibz_k='Ibiza private transfers', ibz_chat='Chat on WhatsApp', ibz_btn='Get a quote on WhatsApp', ibz_more='Ibiza transfers',
        ibz_p='Tell us your dates, flight or plan for the night, where you are staying and how many you are. We reply on WhatsApp with a fixed price in euros before you travel.',
        final_e='Ready when you land', final_p='Confirmation in minutes. Book online, on WhatsApp or in the app.',
        final_ibz_p='Send your flight and hotel on WhatsApp and get a fixed quote before you travel.',
        author_p='Rafael Linares writes for Ride Luxe and Serendipity Travel Experiences. Our team drives these airports and roads every day, and every guide is checked against official sources before it goes live.',
        ta='<b>4.9</b> on Tripadvisor · 232 reviews',
        idx_title='Mexico Airport Transportation Guides | Ride Luxe Blog',
        idx_meta='Mexico airport transportation guides for Cancun, Tulum, Los Cabos and Monterrey, plus Ibiza: taxis, Uber, shuttles, private transfers and current prices.',
        idx_eyebrow='Ride Luxe travel guides', idx_h1a='Mexico airport', idx_h1b='transportation guides.',
        idx_sub='How to get from the airport to your hotel in Cancun, Tulum, Los Cabos and Monterrey (and Ibiza), what each option costs and how to book a safe, licensed ride. Written by the people who drive these roads every day.',
        idx_other='Guías en español', idx_other_href='/es/blog', idx_other_p='Also read in Spanish:',
        filter='Filter by destination', read='Read the guide', lang_label='ES', lang_href='/es/blog',
        crumbs_blog='Blog', locale='en_US'),
    'es': dict(
        blog='Blog', home='Ride Luxe', answer='Respuesta rápida', by='Por', updated='Actualizado',
        published='Publicado', minread='min de lectura', faq='Preguntas frecuentes', sources='Fuentes',
        sources_note='Datos verificados con estas fuentes en', more='Más guías', all='Todos',
        book_k='Traslado privado', book_btn='Ver tu precio', book_more='Ver la ruta',
        book_p='Precio fijo por todo el vehículo, tu chofer sigue tu vuelo, 60 minutos de espera gratis y un enlace de seguimiento con la foto del chofer y las placas.',
        ibz_k='Traslados privados en Ibiza', ibz_chat='Escríbenos por WhatsApp', ibz_btn='Pide presupuesto por WhatsApp', ibz_more='Traslados en Ibiza',
        ibz_p='Dinos tus fechas, tu vuelo o tu plan para la noche, dónde te alojas y cuántos sois. Te respondemos por WhatsApp con un precio cerrado en euros antes de viajar.',
        final_e='Listos cuando aterrices', final_p='Confirmación en minutos. Reserva en línea, por WhatsApp o en la app.',
        final_ibz_p='Mándanos tu vuelo y tu hotel por WhatsApp y recibe un precio cerrado antes de viajar.',
        author_p='Rafael Linares escribe para Ride Luxe y Serendipity Travel Experiences. Nuestro equipo recorre estos aeropuertos y carreteras todos los días, y cada guía se revisa con fuentes oficiales antes de publicarse.',
        ta='<b>4.9</b> en Tripadvisor · 232 opiniones',
        idx_title='Transporte del aeropuerto en México: guías | Ride Luxe',
        idx_meta='Guías de transporte del aeropuerto en México: Cancún, Tulum, Los Cabos y Monterrey, más Ibiza. Taxis, Uber, ADO y traslados privados, con precios actuales.',
        idx_eyebrow='Guías de viaje Ride Luxe', idx_h1a='Guías de aeropuertos', idx_h1b='y transporte.',
        idx_sub='Cómo llegar del aeropuerto, cuánto cuesta y cómo moverte, escrito por quienes recorren estas carreteras todos los días.',
        idx_other='Guides in English', idx_other_href='/blog', idx_other_p='Más guías, en inglés:',
        filter='Filtrar por destino', read='Leer la guía', lang_label='EN', lang_href='/blog',
        crumbs_blog='Blog', locale='es_MX'),
}
MONTHS = {'en': ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'],
          'es': ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']}

BLOG_CSS = '''<style id="blog-css">
.post-hero{min-height:56vh}
.post-hero .credit{position:absolute;right:16px;bottom:10px;z-index:6;font-size:11.5px;letter-spacing:.3px;color:rgba(255,255,255,.7)}
.post-hero .hero-grid{grid-template-columns:minmax(0,1fr)!important}
.post-hero .hero-content{max-width:940px}
.post-hero h1.serif{font-size:clamp(34px,5vw,66px);line-height:1.06;text-transform:none}
.post-hero .sub{max-width:720px}
.byline{display:flex;flex-wrap:wrap;gap:6px 18px;margin-top:22px;font-size:14.5px;color:rgba(255,255,255,.88)}
.byline b{font-weight:500;color:#fff}
.post .wrap{max-width:900px}
.post .factbox{background:transparent;border:0;gap:0;grid-template-columns:repeat(auto-fit,minmax(170px,1fr))}
.post .factbox:has(>div:nth-child(4)){grid-template-columns:repeat(2,1fr)}
.post .factbox div{border:1px solid var(--line);margin:0 -1px -1px 0}
.answer{border:1px solid var(--line-strong);background:rgba(159,225,203,.07);padding:24px 28px;margin:0 0 46px}
.answer .k,.bookbox .k,.srcs summary,.author .k{display:block;font-size:13px;letter-spacing:1.3px;text-transform:uppercase;color:var(--mint);font-weight:500;margin-bottom:10px}
.prose .answer p{margin:0;color:#fff!important}
.prose ol{margin:0 0 24px;padding-left:24px}
.prose ol li{color:rgba(255,255,255,.9);padding:6px 0 6px 6px}
.prose ol li::marker{color:var(--mint);font-weight:500}
.prose h2{scroll-margin-top:100px}
.tblwrap{overflow-x:auto;margin:28px 0 34px;border:1px solid var(--line-strong)}
.prose table.cmp{width:100%;border-collapse:collapse;min-width:560px;font-size:15.5px}
.prose table.cmp th,.prose table.cmp td{text-align:left;vertical-align:top;padding:13px 15px;border-bottom:1px solid var(--line);color:rgba(255,255,255,.92);line-height:1.5}
.prose table.cmp thead th{font-size:12.5px;letter-spacing:1.2px;text-transform:uppercase;color:var(--mint);font-weight:500;background:rgba(159,225,203,.06)}
.prose table.cmp tbody tr:last-child td{border-bottom:0}
.prose table.cmp td:first-child{color:#fff;font-weight:500}
.tip{border-left:3px solid var(--mint);background:rgba(159,225,203,.07);padding:18px 22px;margin:28px 0}
.prose .tip p{margin:0}
.bookbox{display:grid;grid-template-columns:1fr auto;gap:22px;align-items:center;border:1px solid var(--line-strong);background:linear-gradient(135deg,rgba(4,101,103,.55),rgba(0,39,43,.9));padding:26px 28px;margin:44px 0}
.bookbox .bb-h{font-family:'Cormorant Garamond',serif;font-size:28px;line-height:1.15;color:#fff!important;margin:0 0 8px!important}
.prose .bookbox p{font-size:16px!important;margin:0}
.bookbox .bb-btns{display:grid;gap:10px}
.bookbox .btn{justify-content:center;white-space:nowrap}
.prose .bookbox .bb-h{font-size:28px!important;line-height:1.15!important}
.prose .bookbox a.btn-solid{color:var(--dark-teal)!important;border-bottom:1px solid transparent}
.prose .bookbox a.btn-ghost{display:inline-flex!important;color:#fff!important;border-bottom:1px solid rgba(255,255,255,.28)}
@media(min-width:761px){.post-hero .crumbs{display:block}}
@media(max-width:980px){.post-hero .byline{justify-content:center}}
.faq{margin-top:60px}
.faq details{border-bottom:1px solid var(--line)}
.faq summary{cursor:pointer;list-style:none;padding:18px 34px 18px 0;position:relative;font-size:17px;color:#fff;font-weight:500}
.faq summary::-webkit-details-marker{display:none}
.faq summary:after{content:'+';position:absolute;right:4px;top:14px;font-size:24px;color:var(--mint);font-weight:300}
.faq details[open] summary:after{content:'–'}
.faq details p{padding:0 0 18px}
.author{display:grid;grid-template-columns:64px 1fr;gap:18px;align-items:start;border-top:1px solid var(--line);margin-top:56px;padding-top:30px}
.author img{width:64px;height:64px;border-radius:8px;border:1px solid var(--line-strong)}
.prose .author p{font-size:16px!important;margin:0 0 10px}
.author .ta{font-size:14px;color:var(--mint-bright);border-bottom:1px solid var(--line-strong)}
.srcs{margin-top:34px;border:1px solid var(--line);padding:16px 20px}
.srcs summary{cursor:pointer;margin:0}
.srcs ol{margin:14px 0 0;padding-left:22px}
.prose .srcs li{font-size:14.5px!important;line-height:1.5!important;padding:4px 0}
.prose .srcs a{word-break:break-word}
.srcs .note{font-size:14px!important;color:rgba(255,255,255,.7)!important;margin:12px 0 0}
.related{padding:20px 0 100px}
.related .wrap{max-width:1180px}
.related h2{font-size:clamp(28px,3vw,40px);color:#fff;margin-bottom:26px}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,320px),1fr));gap:22px}
.card{display:flex;flex-direction:column;background:rgba(159,225,203,.05);border:1px solid var(--line);transition:border-color .3s,transform .3s}
.card:hover{border-color:var(--mint);transform:translateY(-3px)}
.card img{width:100%;aspect-ratio:16/10;object-fit:cover;display:block}
.card .cb{padding:20px 22px 24px;display:grid;gap:10px;flex:1;align-content:start}
.card .meta{display:flex;flex-wrap:wrap;gap:6px 12px;font-size:12.5px;letter-spacing:1.1px;text-transform:uppercase;color:var(--mint)}
.card h3{font-family:'Cormorant Garamond',serif;font-size:25px;line-height:1.15;color:#fff;font-weight:500}
.card p{font-size:15.5px;line-height:1.55;color:rgba(255,255,255,.85)}
.card .go{margin-top:auto;font-size:13px;letter-spacing:1.3px;text-transform:uppercase;color:var(--mint-bright)}
.card[hidden]{display:none}
.bfilters{display:flex;flex-wrap:wrap;gap:10px;margin:0 0 30px}
.bf{font:500 13px 'Jost',sans-serif;letter-spacing:1.2px;text-transform:uppercase;color:#fff;background:transparent;border:1px solid var(--line-strong);padding:10px 16px;cursor:pointer}
.bf b{color:var(--mint);font-weight:500;margin-left:6px}
.bf.on{background:var(--mint);color:var(--dark-teal);border-color:var(--mint)}
.bf.on b{color:var(--dark-teal)}
.bf:focus-visible{outline:2px solid var(--mint);outline-offset:3px}
.blog-index{padding:80px 0 30px}
.blog-index .wrap{max-width:1180px}
.other{padding:10px 0 110px}
.other .wrap{max-width:1180px}
.other ul{list-style:none;margin:16px 0 0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,340px),1fr));gap:10px 28px}
.other li a{color:#fff;border-bottom:1px solid var(--line-strong);font-size:16px;line-height:1.6}
.other li span{display:block;font-size:12.5px;letter-spacing:1.1px;text-transform:uppercase;color:var(--mint)}
.other h2{font-size:clamp(26px,2.6vw,34px);color:#fff}
.other p{color:rgba(255,255,255,.8);margin-top:6px}
@media(max-width:760px){
  .post-hero{min-height:auto}
  .post-hero .eyebrow,.post-hero .sub{display:block!important}
  .bookbox{grid-template-columns:1fr;padding:22px}
  .answer{padding:20px}
  .byline{font-size:13.5px}
  .author{grid-template-columns:48px 1fr}
  .author img{width:48px;height:48px}
  .blog-index{padding:50px 0 20px}
}
</style>'''

FILTER_JS = '''<script>
(function(){var b=document.querySelectorAll('.bf'),c=document.querySelectorAll('.cards .card');
b.forEach(function(x){x.addEventListener('click',function(){var f=x.dataset.f;b.forEach(function(y){var on=y===x;y.classList.toggle('on',on);y.setAttribute('aria-pressed',on)});c.forEach(function(k){k.hidden=!(f==='all'||k.dataset.dest===f)})})});})();
</script>'''


def esc(s):
    return html.escape(s, quote=True)


def jd(o):
    return json.dumps(o, ensure_ascii=False, indent=1).replace('</', '<\\/')


def read(p):
    return open(os.path.join(ROOT, p), encoding='utf8').read()


def write(p, s):
    full = os.path.join(ROOT, p)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, 'w', encoding='utf8').write(s)


def nice_date(iso, lang):
    d = datetime.date.fromisoformat(iso)
    m = MONTHS[lang][d.month - 1]
    return '%s %d' % (m, d.year) if lang == 'en' else '%s de %d' % (m, d.year)


# ---------- pieces copied from live pages ----------
def chrome(lang):
    src = read('cancun-airport-to-tulum.html' if lang == 'en' else 'es/transporte-aeropuerto-cancun.html')
    head_links = re.search(r'<link rel="icon".*?display=swap" rel="stylesheet">', src, re.S).group(0)
    styles = '\n'.join(s for s in re.findall(r'<style(?: id="[^"]*")?>.*?</style>', src, re.S) if 'id="blog-css"' not in s and 'id="bp-lazy-css"' not in s)
    nav = re.search(r'<nav id="nav">.*?</nav>', src, re.S).group(0)
    nav = nav.replace(' aria-current="page"', '')
    blog_href = '/blog' if lang == 'en' else '/es/blog'
    nav = nav.replace('<a href="%s">Blog</a>' % blog_href, '<a href="%s" aria-current="page">Blog</a>' % blog_href)
    nav = re.sub(r'\n    <a href="[^"]*" hreflang="[^"]+" lang="[^"]+">[A-Z]{2}</a>', '', nav)
    t = T[lang]
    other = 'es' if lang == 'en' else 'en'
    nav = re.sub(r'(\n    <a href="[^"]*" class="nav-cta">)',
                 '\n    <a href="%s" lang="%s">%s</a>\\1' % (t['lang_href'], other, t['lang_label']), nav, count=1)
    footer = re.search(r'<footer>.*?</footer>', src, re.S).group(0)
    floats = re.search(r'<a href="[^"]*" class="book-float">.*?</a>\s*<a href="[^"]*" class="wa-float">[^<]*</a>', src, re.S).group(0)
    scripts = re.findall(r'<script>\s*const nav=.*?</script>', src, re.S)[0]
    dd_js = re.search(r'<script id="nav-dd-js">.*?</script>', src, re.S).group(0)
    return dict(head_links=head_links, styles=styles, nav=nav, footer=footer, floats=floats,
                scripts=scripts + '\n<script defer src="/_vercel/insights/script.js"></script>\n' + dd_js)


def page(lang, c, head_meta, jsonld, body, extra_js=''):
    return '''<!DOCTYPE html>
<html lang="%s">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
%s
%s
%s
%s
%s
</head>
<body>
<div class="shell">
%s

%s

%s

%s

</div>
%s
%s
</body>
</html>
''' % (lang, head_meta, c['head_links'], jsonld, c['styles'], BLOG_CSS, c['nav'], body, c['footer'], c['floats'], c['scripts'], extra_js)


def head_meta(title, meta, url, image, lang, og_type, alternates=None):
    t = T[lang]
    h = ['<title>%s</title>' % esc(title),
         '<meta name="description" content="%s">' % esc(meta),
         '<meta name="author" content="%s">' % AUTHOR,
         '<meta name="robots" content="index, follow, max-image-preview:large">',
         '<link rel="canonical" href="%s">' % url]
    for hl, href in (alternates or []):
        h.append('<link rel="alternate" hreflang="%s" href="%s">' % (hl, href))
    h += ['<meta property="og:type" content="%s">' % og_type,
          '<meta property="og:title" content="%s">' % esc(title),
          '<meta property="og:description" content="%s">' % esc(meta),
          '<meta property="og:url" content="%s">' % url,
          '<meta property="og:locale" content="%s">' % t['locale'],
          '<meta property="og:image" content="%s">' % image,
          '<meta name="twitter:card" content="summary_large_image">']
    return '\n'.join(h)


def post_url(p):
    return ('/blog/' if p['lang'] == 'en' else '/es/blog/') + p['slug']


def read_min(p):
    words = len(re.sub(r'<[^>]+>', ' ', p['body']).split())
    return max(3, round(words / 220))


def card(p, lang_of_page):
    t = T[p['lang']]
    img = HERO.get(p['slug'], INDEX_IMG)
    return ('<a class="card" href="%s" data-dest="%s"%s><img loading="lazy" src="/images/%s" alt="%s" width="640" height="400">'
            '<div class="cb"><span class="meta"><span>%s</span><span>%s</span><span>%d %s</span></span><h3>%s</h3><p>%s</p><span class="go">%s &rarr;</span></div></a>') % (
        post_url(p), p['dest'], '' if p['lang'] == lang_of_page else ' hreflang="%s"' % p['lang'],
        img, esc(IMG[img][p['lang']]), esc(DEST[p['dest']][p['lang']]), esc(p['category']),
        read_min(p), t['minread'], esc(p['h1']), esc(p['dek']), t['read'])


def bookbox(p):
    t = T[p['lang']]
    lang = p['lang']
    cta = p.get('cta') or {}
    if p['dest'] == 'ibz':
        route = DEST['ibz']['route'][lang]
        return ('<div class="bookbox"><div><span class="k">%s</span><p class="bb-h">%s</p><p>%s</p></div>'
                '<div class="bb-btns"><a class="btn btn-solid" href="%s#book">%s</a><a class="btn btn-ghost" href="%s" target="_blank" rel="noopener">%s</a></div></div>') % (
            t['ibz_k'], esc(cta.get('label') or t['ibz_k']), t['ibz_p'], route, t['ibz_btn'], WA, t['ibz_chat'])
    route = (cta.get('route') or DEST[p['dest']]['route'][lang]).split('#')[0]
    return ('<div class="bookbox"><div><span class="k">Ride Luxe · %s</span><p class="bb-h">%s</p><p>%s</p></div>'
            '<div class="bb-btns"><a class="btn btn-solid" href="%s">%s</a><a class="btn btn-ghost" href="%s">%s</a></div></div>') % (
        t['book_k'], esc(cta.get('label') or t['book_k']), t['book_p'], BOOK[lang], t['book_btn'], route, t['book_more'])


def clean_body(b):
    b = re.sub(r'<table class="cmp">', '<div class="tblwrap"><table class="cmp">', b)
    b = b.replace('</table>', '</table></div>')
    b = re.sub(r'<a href="(https?://[^"]+)"(?![^>]*rel=)', r'<a href="\1" target="_blank" rel="noopener"', b)
    return b


def build_post(p, posts, chromes):
    lang = p['lang']
    t = T[lang]
    c = chromes[lang]
    url = SITE + post_url(p)
    img = HERO.get(p['slug'], INDEX_IMG)
    img_url = SITE + '/images/' + img
    body = clean_body(p['body'])
    box = bookbox(p)
    body = body.replace('<!--BOOK-->', box, 1) if '<!--BOOK-->' in body else body + box
    faq_html = ''.join('<details><summary>%s</summary><p>%s</p></details>' % (esc(q['q']), esc(q['a'])) for q in p['faq'])
    src_html = ''.join('<li><a href="%s" target="_blank" rel="noopener">%s</a></li>' % (esc(s['url']), esc(s['name'])) for s in p.get('sources', []))
    upd = nice_date(p['updated'], lang)
    dest = DEST[p['dest']]
    crumbs = '<nav class="crumbs" aria-label="Breadcrumb"><a href="%s">%s</a> &rsaquo; <a href="%s">%s</a> &rsaquo; %s</nav>' % (
        '/' if lang == 'en' else '/es', t['home'], '/blog' if lang == 'en' else '/es/blog', t['crumbs_blog'], esc(dest[lang]))
    final_ibz = p['dest'] == 'ibz'
    final = '''<section class="final">
  <div class="bg"><img loading="lazy" src="/images/arrival-cta.jpg" alt="%s"></div>
  <div class="ov"></div>
  <div class="inner">
    <span class="eyebrow-s">%s</span>
    <h2 class="serif">%s</h2>
    <p>%s</p>
    <a href="%s" class="btn btn-mint">%s</a>
  </div>
</section>''' % (esc(IMG['arrival-cta.jpg'][lang]), t['final_e'], esc((p.get('cta') or {}).get('label') or t['book_k']),
                 t['final_ibz_p'] if final_ibz else t['final_p'],
                 (DEST['ibz']['route'][lang] + '#book') if final_ibz else BOOK[lang],
                 t['ibz_btn'] if final_ibz else t['book_btn'])
    rel = [q for q in posts if q is not p and q['lang'] == lang and q['dest'] == p['dest']]
    rel += [q for q in posts if q is not p and q['lang'] == lang and q not in rel]
    rel += [q for q in posts if q is not p and q not in rel and q['dest'] == p['dest']]
    rel = rel[:3]
    related = ('<section class="related"><div class="wrap"><h2 class="serif">%s</h2><div class="cards">%s</div></div></section>' % (
        t['more'], ''.join(card(q, lang) for q in rel))) if rel else ''
    body_html = '''<header class="hero sub post-hero">
  <div class="hero-bg"><img fetchpriority="high" src="/images/%s" alt="%s"></div>
  <div class="hero-veil"></div>
  <div class="hero-veil2"></div>
  %s%s
  <div class="hero-grid">
    <div class="hero-content">
      <span class="eyebrow">%s &middot; %s &middot; %d %s</span>
      <h1 class="serif">%s</h1>
      <p class="sub">%s</p>
      <div class="byline"><span>%s <b>%s</b></span><span>%s: <time datetime="%s">%s</time></span></div>
    </div>
  </div>
</header>

<article class="prose post">
  <div class="wrap">
    <div class="answer"><span class="k">%s</span><p>%s</p></div>
%s
    <section class="faq" id="faq"><h2>%s</h2>%s</section>
    <div class="author"><img loading="lazy" src="/images/logo.png" alt="Ride Luxe"><div><span class="k">%s %s</span><p>%s</p><a class="ta" href="%s" target="_blank" rel="noopener">%s</a></div></div>
    <details class="srcs"><summary>%s (%d)</summary><ol>%s</ol><p class="note">%s %s.</p></details>
  </div>
</article>

%s

%s''' % (img, esc(IMG[img][lang]), crumbs, ('<span class="credit">%s</span>' % esc(CREDIT[img] if lang == 'en' else CREDIT[img].replace('Photo:', 'Foto:'))) if img in CREDIT else '', esc(dest[lang]), esc(p['category']), read_min(p), t['minread'],
         esc(p['h1']), esc(p['dek']), t['by'], AUTHOR, t['updated'], p['updated'], upd,
         t['answer'], esc(p['answer']), body, t['faq'], faq_html,
         t['by'], AUTHOR, t['author_p'], TA, t['ta'],
         t['sources'], len(p.get('sources', [])), src_html, t['sources_note'], upd,
         final, related)
    ld = [
        {'@context': 'https://schema.org', '@type': 'BlogPosting', 'headline': p['h1'], 'description': p['meta'],
         'image': img_url, 'datePublished': p['published'], 'dateModified': p['updated'], 'inLanguage': lang,
         'mainEntityOfPage': url, 'keywords': ', '.join([p['keyword']] + p.get('secondary', [])),
         'author': {'@type': 'Person', 'name': AUTHOR, 'worksFor': {'@type': 'Organization', 'name': 'Ride Luxe', 'url': SITE}},
         'publisher': {'@type': 'Organization', 'name': 'Ride Luxe', 'url': SITE,
                       'logo': {'@type': 'ImageObject', 'url': SITE + '/images/logo.png'}}},
        {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'Ride Luxe', 'item': SITE + ('/' if lang == 'en' else '/es')},
            {'@type': 'ListItem', 'position': 2, 'name': 'Blog', 'item': SITE + ('/blog' if lang == 'en' else '/es/blog')},
            {'@type': 'ListItem', 'position': 3, 'name': p['h1'], 'item': url}]},
        {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
            {'@type': 'Question', 'name': q['q'], 'acceptedAnswer': {'@type': 'Answer', 'text': q['a']}} for q in p['faq']]},
    ]
    jsonld = '\n'.join('<script type="application/ld+json">\n%s\n</script>' % jd(x) for x in ld)
    hm = head_meta(p['title'], p['meta'], url, img_url, lang, 'article')
    hm += '\n<meta property="article:published_time" content="%s">\n<meta property="article:modified_time" content="%s">' % (p['published'], p['updated'])
    return page(lang, c, hm, jsonld, body_html)


def build_index(lang, posts, chromes):
    t = T[lang]
    c = chromes[lang]
    mine = [p for p in posts if p['lang'] == lang]
    others = [p for p in posts if p['lang'] != lang]
    url = SITE + ('/blog' if lang == 'en' else '/es/blog')
    counts = {d: sum(1 for p in mine if p['dest'] == d) for d in DEST_ORDER}
    filters = '<div class="bfilters" role="group" aria-label="%s"><button class="bf on" data-f="all" aria-pressed="true">%s <b>%d</b></button>%s</div>' % (
        t['filter'], t['all'], len(mine),
        ''.join('<button class="bf" data-f="%s" aria-pressed="false">%s <b>%d</b></button>' % (d, esc(DEST[d][lang]), counts[d]) for d in DEST_ORDER if counts[d]))
    crumbs = '<nav class="crumbs" aria-label="Breadcrumb"><a href="%s">%s</a> &rsaquo; Blog</nav>' % ('/' if lang == 'en' else '/es', t['home'])
    other_html = ''
    if others:
        other_html = '<section class="other"><div class="wrap"><h2 class="serif">%s</h2><p>%s</p><ul>%s</ul></div></section>' % (
            t['idx_other'], t['idx_other_p'],
            ''.join('<li><span>%s</span><a href="%s" hreflang="%s">%s</a></li>' % (esc(DEST[p['dest']][p['lang']]), post_url(p), p['lang'], esc(p['h1'])) for p in others))
    body = '''<header class="hero sub post-hero">
  <div class="hero-bg"><img fetchpriority="high" src="/images/%s" alt="%s"></div>
  <div class="hero-veil"></div>
  <div class="hero-veil2"></div>
  %s
  <div class="hero-grid">
    <div class="hero-content">
      <span class="eyebrow">%s</span>
      <h1 class="serif"><span class="ln"><i>%s</i></span> <span class="ln"><i><em>%s</em></i></span></h1>
      <p class="sub">%s</p>
    </div>
  </div>
</header>

<section class="blog-index">
  <div class="wrap">
    %s
    <div class="cards">%s</div>
  </div>
</section>

%s''' % (INDEX_IMG, esc(IMG[INDEX_IMG][lang]), crumbs, t['idx_eyebrow'], t['idx_h1a'], t['idx_h1b'], t['idx_sub'],
         filters, ''.join(card(p, lang) for p in mine), other_html)
    ld = [
        {'@context': 'https://schema.org', '@type': 'Blog', 'name': t['idx_title'], 'description': t['idx_meta'], 'url': url,
         'inLanguage': lang, 'publisher': {'@type': 'Organization', 'name': 'Ride Luxe', 'url': SITE},
         'blogPost': [{'@type': 'BlogPosting', 'headline': p['h1'], 'url': SITE + post_url(p), 'datePublished': p['published'],
                       'dateModified': p['updated'], 'author': {'@type': 'Person', 'name': AUTHOR}} for p in mine]},
        {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'Ride Luxe', 'item': SITE + ('/' if lang == 'en' else '/es')},
            {'@type': 'ListItem', 'position': 2, 'name': 'Blog', 'item': url}]},
    ]
    jsonld = '\n'.join('<script type="application/ld+json">\n%s\n</script>' % jd(x) for x in ld)
    alts = [('en', SITE + '/blog'), ('es', SITE + '/es/blog'), ('x-default', SITE + '/blog')]
    hm = head_meta(t['idx_title'], t['idx_meta'], url, SITE + '/images/' + INDEX_IMG, lang, 'website', alts)
    return page(lang, c, hm, jsonld, body, FILTER_JS)


def update_sitemap(posts):
    sm = read('sitemap.xml')
    sm = re.sub(r'\n  <url>\n    <loc>https://rideluxe\.mx/(?:es/)?blog(?:/[^<]*)?</loc>.*?</url>', '', sm, flags=re.S)
    last = max(p['updated'] for p in posts) if posts else TODAY
    entries = []
    for u in ('/blog', '/es/blog'):
        entries.append('  <url>\n    <loc>%s%s</loc>\n    <lastmod>%s</lastmod>\n    <changefreq>weekly</changefreq>\n    <priority>0.6</priority>\n  </url>' % (SITE, u, last))
    for p in posts:
        img = HERO.get(p['slug'], INDEX_IMG)
        entries.append('  <url>\n    <loc>%s%s</loc>\n    <lastmod>%s</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>0.6</priority>\n'
                       '    <image:image>\n      <image:loc>%s/images/%s</image:loc>\n      <image:title>%s</image:title>\n    </image:image>\n  </url>' % (
                           SITE, post_url(p), p['updated'], SITE, img, esc(IMG[img][p['lang']])))
    sm = sm.replace('</urlset>', '\n'.join(entries) + '\n</urlset>')
    sm = refresh_site_lastmod(sm)
    write('sitemap.xml', sm)


def refresh_site_lastmod(sm):
    """Set <lastmod> of every non-blog page to the date its file last changed in git."""
    import subprocess
    def file_for(loc):
        path = loc[len(SITE):].strip('/')
        for cand in ((path or 'index') + '.html', path + '/index.html'):
            if os.path.exists(os.path.join(ROOT, cand)):
                return cand
        return None
    def fix(m):
        loc, block = m.group(1), m.group(0)
        if '/blog' in loc[len(SITE):]:
            return block
        f = file_for(loc)
        if not f:
            return block
        try:
            d = subprocess.run(['git', 'log', '-1', '--format=%cs', '--', f], cwd=ROOT, capture_output=True, text=True).stdout.strip()
        except Exception:
            d = ''
        return re.sub(r'<lastmod>[^<]*</lastmod>', '<lastmod>%s</lastmod>' % d, block, count=1) if d else block
    return re.sub(r'<url>\s*<loc>([^<]+)</loc>.*?</url>', fix, sm, flags=re.S)


def main():
    posts = []
    for f in sorted(glob.glob(os.path.join(ROOT, '_blog/posts/*.json'))):
        p = json.load(open(f, encoding='utf8'))
        changed = False
        for k in ('published', 'updated'):
            if not p.get(k):
                p[k] = TODAY
                changed = True
        if changed:
            open(f, 'w', encoding='utf8').write(json.dumps(p, ensure_ascii=False, indent=1) + '\n')
        assert p['dest'] in DEST, (f, p['dest'])
        assert len(p['title']) <= 60, (f, len(p['title']))
        assert len(p['meta']) <= 160, (f, len(p['meta']))
        posts.append(p)
    posts.sort(key=lambda p: p.get('num', '99'))
    chromes = {l: chrome(l) for l in ('en', 'es')}
    for p in posts:
        out = ('blog/' if p['lang'] == 'en' else 'es/blog/') + p['slug'] + '.html'
        write(out, build_post(p, posts, chromes))
        print('post', out)
    write('blog.html', build_index('en', posts, chromes))
    write('es/blog.html', build_index('es', posts, chromes))
    update_sitemap(posts)
    print('index blog.html, es/blog.html; sitemap updated;', len(posts), 'posts')


if __name__ == '__main__':
    main()
