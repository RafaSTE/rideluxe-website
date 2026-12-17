"""Builds the Tulum festival season page (tulum-festival-season.html) from _events/tulum-season.json.

Update the JSON (add, remove or change events, bump "updated"), then run from the
repo root:  python3 tools/events/build.py
Past events also hide themselves in the browser, so the page never shows a party
that already happened, even between updates.

Flyers: save each official flyer as <slug>.jpg/.png/.webp in any folder (slug = date +
event name, printed by --slugs) and run  python3 tools/events/build.py --flyers FOLDER
to make the 240px squares in images/events/. Events without a flyer get a date tile.
"""
import datetime, glob, importlib.util, json, os, re, subprocess, sys, unicodedata, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
spec = importlib.util.spec_from_file_location('blog', os.path.join(ROOT, 'tools', 'blog', 'build.py'))
blog = importlib.util.module_from_spec(spec)
spec.loader.exec_module(blog)
esc, jd, SITE = blog.esc, blog.jd, blog.SITE

DATA = '_events/tulum-season.json'
OUT = 'tulum-festival-season.html'
URL = SITE + '/tulum-festival-season'
WA_RL = '529841814911'
ASHLEY = '14022123205'
HERO_IMG = 'events/cover-collage.jpg'
HERO_ALT = 'Collage of official flyers for Tulum festival season 2027 parties'
FLYERS = 'images/events'

TYPE = {'beach': 'Beach club', 'jungle': 'Jungle', 'cenote': 'Cenote', 'club': 'Nightclub', 'festival': 'Festival'}
FILTERS = [('all', 'All'), ('week', 'Next 7 days'), ('nye', "New Year's Eve"), ('zamna', 'Zamna'),
           ('beach', 'Beach clubs'), ('jungle', 'Jungle & cenotes'), ('club', 'Nightclubs')]
DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
MONTHS = blog.MONTHS['en']


def d(iso):
    return datetime.date.fromisoformat(iso)


def long_date(iso):
    x = d(iso)
    return '%s, %s %d' % (DAYS[x.weekday()], MONTHS[x.month - 1], x.day)


def short_date(iso):
    x = d(iso)
    return '%s %d' % (MONTHS[x.month - 1][:3], x.day)


def wa(number, text):
    return 'https://wa.me/%s?text=%s' % (number, urllib.parse.quote(text))


def slug(e):
    n = unicodedata.normalize('NFKD', e['name']).encode('ascii', 'ignore').decode().lower()
    return e['date'] + '-' + re.sub(r'[^a-z0-9]+', '-', n).strip('-')[:40]


def flyer(e, size=120, cls='fl'):
    f = '%s/%s.jpg' % (FLYERS, slug(e))
    if os.path.exists(os.path.join(ROOT, f)):
        return '<img class="%s" src="/%s" alt="%s" width="%d" height="%d" loading="lazy" decoding="async">' % (
            cls, f, esc('%s%s, Tulum, %s %d flyer' % (e['name'], ' at ' + e['venue'] if e['venue'] else '', MONTHS[d(e['date']).month - 1], d(e['date']).day)), size, size)
    x = d(e['date'])
    return '<span class="%s ph" aria-hidden="true"><b>%d</b>%s</span>' % (cls, x.day, MONTHS[x.month - 1][:3])


def make_flyers(folder):
    os.makedirs(os.path.join(ROOT, FLYERS), exist_ok=True)
    n = 0
    for src in sorted(glob.glob(os.path.join(folder, '*'))):
        name, ext = os.path.splitext(os.path.basename(src))
        if ext.lower() not in ('.jpg', '.jpeg', '.png', '.webp'):
            continue
        out = os.path.join(ROOT, FLYERS, name + '.jpg')
        subprocess.run(['convert', src + '[0]', '-auto-orient', '-thumbnail', '240x240^', '-gravity', 'center', '-extent', '240x240',
                        '-strip', '-interlace', 'Plane', '-quality', '74', out], check=True)
        n += 1
    print('flyers processed:', n)


def venue_label(e):
    v = e['venue'] or 'Jungle venue near Tulum, location sent to ticket holders'
    if e.get('end'):
        a, b = d(e['date']), d(e['end'])
        v += ' \u00b7 %s %d and %d' % (MONTHS[a.month - 1], a.day, b.day)
    return v


def ride_link(e):
    where = e['venue'] or 'the venue'
    return wa(WA_RL, "Hi Ride Luxe! I need a ride to %s at %s on %s. Pickup at: " % (e['name'], where, long_date(e['date'])))


def table_link(e):
    where = ' at %s' % e['venue'] if e['venue'] else ''
    return wa(ASHLEY, 'Hi Ashley! I want to book a table for %s%s on %s.' % (e['name'], where, long_date(e['date'])))


def tix(e, cls='tix'):
    if e.get('info_only'):
        return '<a class="%s info" href="%s" target="_blank" rel="nofollow noopener">Details</a>' % (cls, esc(e['tickets']))
    return '<a class="%s" href="%s" target="_blank" rel="sponsored noopener">Tickets</a>' % (cls, esc(e['tickets']))


def event_li(e):
    tags = []
    if e.get('nye'):
        tags.append('NYE')
    tags.append('Zamna' if e.get('zamna') else TYPE.get(e['type'], 'Party'))
    return ('<li class="ev" data-d="%s" data-t="%s"%s%s>' + flyer(e) + '<div class="ev-m"><h4>%s</h4><p class="vn">%s %s</p></div>'
            '<div class="bt">%s<a class="tbl" href="%s" target="_blank" rel="noopener">Table</a><a class="ride" href="%s" target="_blank" rel="noopener">Ride</a></div></li>') % (
        e['date'], e['type'], ' data-nye="1"' if e.get('nye') else '', ' data-z="1"' if e.get('zamna') else '',
        esc(e['name']), esc(venue_label(e)), ''.join('<span class="tg">%s</span>' % esc(t) for t in tags), tix(e), esc(table_link(e)), esc(ride_link(e)))


TYPE_CSS = """<link href="https://fonts.googleapis.com/css2?family=Big+Shoulders+Display:wght@700;800;900&family=Schibsted+Grotesk:wght@400;500;600;700&display=swap" rel="stylesheet">
<style id="fest-type">
:root{--fd:'Big Shoulders Display',Impact,'Arial Narrow',sans-serif;--ft:'Schibsted Grotesk',system-ui,sans-serif}
.post-hero .hero-content,.ev-sec,.other{font-family:var(--ft)}
.post-hero .sub,.post-hero .byline,.post-hero .eyebrow,.post-hero .crumbs,.ev-jump a,.ev-sec p,.ev-sec li,.ev-sec .bf,.ev-sec .btn,.bt a,.zl a,.zl b,.tips p,.faq summary,.faq p,.other li a,.other li span,.tg,.vn,.day h3,.zh,.fcard .k,.bookbox .k,.ev-note,.ph{font-family:var(--ft)!important}
.post-hero h1.serif{font-family:var(--fd)!important;font-weight:800!important;text-transform:uppercase!important;letter-spacing:.5px!important;line-height:.9!important;font-size:clamp(60px,9vw,132px)!important}
.post-hero h1 i,.post-hero h1 em{font-style:normal!important}
.post-hero h1 em{color:var(--mint)}
.ev-sec h2.serif,.other h2.serif{font-family:var(--fd)!important;font-weight:800!important;text-transform:uppercase!important;letter-spacing:.4px!important;line-height:.95!important;font-size:clamp(38px,4.6vw,60px)!important}
.fcard h2.serif{font-size:clamp(34px,3.6vw,46px)!important}
.ev h4,.tips h3,.bookbox .bb-h{font-family:var(--fd)!important;font-weight:700!important;text-transform:uppercase!important;letter-spacing:.5px;line-height:1!important}
.ev h4{font-size:28px}
.tips h3{font-size:28px}
.bookbox .bb-h{font-size:34px!important}
.ph b{font-family:var(--fd)!important;font-weight:800}
.zl span{font-weight:600;font-size:15.5px}
.faq summary{font-weight:600!important}
.ev-sec .lead2,.ev-sec p{letter-spacing:0}
@media(max-width:760px){.ev h4{font-size:25px}.post-hero h1.serif{font-size:clamp(54px,16vw,80px)!important}}
</style>"""


CSS = '''<style id="events-css">
.ev-jump{display:flex;gap:8px;flex-wrap:wrap;margin-top:26px}
.ev-jump a{font:500 12.5px 'Jost',sans-serif;letter-spacing:1.2px;text-transform:uppercase;color:#fff;border:1px solid rgba(255,255,255,.35);padding:9px 13px}
.ev-jump a:hover{border-color:var(--mint);color:var(--mint)}
.ev-sec{padding:70px 0 20px}
.ev-sec .wrap{max-width:1000px}
.ev-sec h2{font-size:clamp(30px,3.4vw,44px);line-height:1.1;color:#fff;margin-bottom:14px;scroll-margin-top:100px}
.ev-sec .lead2{font-size:17px;line-height:1.6;color:rgba(255,255,255,.86);max-width:760px;margin-bottom:26px}
.ev-sec .bfilters{position:sticky;top:64px;z-index:20;background:#00272B;padding:12px 0;margin:0 0 6px;flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none}
.ev-sec .bfilters::-webkit-scrollbar{display:none}
.ev-sec .bf{white-space:nowrap;flex:none}
.day{margin-top:30px}
.day[hidden],.ev[hidden]{display:none}
.day h3{font:500 13.5px 'Jost',sans-serif;letter-spacing:1.5px;text-transform:uppercase;color:var(--mint);padding-bottom:10px;border-bottom:1px solid var(--line-strong)}
.day h3 .now{background:var(--mint);color:#00272B;padding:2px 7px;margin-left:8px;font-size:11.5px}
.evl{list-style:none;margin:0;padding:0}
.ev{display:grid;grid-template-columns:112px minmax(0,1fr) auto;gap:10px 20px;align-items:center;padding:16px 0;border-bottom:1px solid var(--line)}
.fl{width:112px;height:112px;object-fit:cover;display:block;background:#06353a;border:1px solid var(--line)}
.ph{display:flex;flex-direction:column;align-items:center;justify-content:center;font:500 13px 'Jost',sans-serif;letter-spacing:1.4px;text-transform:uppercase;color:var(--mint);background:linear-gradient(135deg,#046567,#00272B)}
.ph b{font-family:'Cormorant Garamond',serif;font-size:40px;line-height:1;color:#fff;font-weight:500;letter-spacing:0}
.zf{width:48px;height:48px;object-fit:cover;display:block}
.zh{font:500 12.5px 'Jost',sans-serif;letter-spacing:1.3px;text-transform:uppercase;color:var(--mint);margin:22px 0 4px}
.bt .tbl{border:1px solid var(--mint);color:var(--mint)}
.bt .tbl:hover{background:rgba(159,225,203,.12)}
.zf.ph b{font-size:20px}
.ev h4{font-family:'Cormorant Garamond',serif;font-size:23px;line-height:1.15;color:#fff;font-weight:500}
.ev .vn{font-size:14.5px;line-height:1.45;color:rgba(255,255,255,.8);margin-top:4px}
.tg{display:inline-block;font-size:11px;letter-spacing:1px;text-transform:uppercase;color:var(--mint);border:1px solid var(--line-strong);padding:1px 7px;margin:2px 0 0 6px;white-space:nowrap}
.bt{display:flex;gap:8px}
.bt a,.zl a{display:inline-flex;align-items:center;justify-content:center;min-height:42px;padding:0 16px;font:500 12.5px 'Jost',sans-serif;letter-spacing:1.2px;text-transform:uppercase}
.bt .tix,.zl .tix{background:var(--mint);color:#00272B}
.bt .ride{border:1px solid var(--line-strong);color:#fff}
.bt a:hover{filter:brightness(1.08)}
.ev-empty{padding:26px 0;color:rgba(255,255,255,.8)}
.ev-note{font-size:14px;line-height:1.55;color:rgba(255,255,255,.7);margin-top:22px}
.feat{display:grid;grid-template-columns:1fr 1fr;gap:22px}
.fcard{border:1px solid var(--line-strong);background:rgba(159,225,203,.05);padding:28px 26px}
.fcard .k{display:block;font-size:12.5px;letter-spacing:1.3px;text-transform:uppercase;color:var(--mint);font-weight:500;margin-bottom:10px}
.fcard h2{font-size:clamp(28px,3vw,38px)}
.fcard p{font-size:16px;line-height:1.6;color:rgba(255,255,255,.86);margin-bottom:16px}
.zl{list-style:none;margin:0 0 20px;padding:0}
.zl li{display:grid;grid-template-columns:48px 52px minmax(0,1fr) auto;gap:12px;align-items:center;padding:8px 0;border-bottom:1px solid var(--line)}
.zl b{font-weight:500;color:var(--mint);font-size:14px;letter-spacing:.6px}
.zl span{color:#fff;font-size:16px;line-height:1.35}
.zl a{min-height:36px;padding:0 12px;font-size:11.5px}
.fbtns{display:flex;flex-wrap:wrap;gap:10px}
.fbtns .btn{justify-content:center}
.tips{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,280px),1fr));gap:18px;margin:8px 0 10px}
.tips div{border-top:2px solid var(--mint);padding-top:14px}
.tips h3{font-family:'Cormorant Garamond',serif;font-size:24px;color:#fff;font-weight:500;margin-bottom:6px}
.tips p{font-size:15.5px;line-height:1.6;color:rgba(255,255,255,.85)}
.tips a{color:var(--mint-bright);border-bottom:1px solid var(--line-strong)}
.ev-sec .bookbox{margin:34px 0 10px}
.ev-sec .bookbox p{font-size:16px;line-height:1.55;color:rgba(255,255,255,.88);margin:0}
.ev-sec .bookbox .bb-h{font-size:28px;line-height:1.15;color:#fff;margin:0 0 8px}
.ev-sec .faq p{font-size:16px;line-height:1.65;color:rgba(255,255,255,.86)}
@media(max-width:760px){
  .ev-sec{padding:48px 0 10px}
  .ev{grid-template-columns:88px minmax(0,1fr);gap:8px 14px;padding:14px 0;align-items:start}
  .fl{width:88px;height:88px;grid-row:span 2}
  .ph b{font-size:30px}
  .ev h4{font-size:21px}
  .bt{gap:8px}
  .bt a{min-height:38px;padding:0 6px;font-size:11px;letter-spacing:.8px;flex:1}
  .ev-jump{gap:6px;justify-content:center}
  .ev-jump a{font-size:11px;padding:7px 9px;letter-spacing:1px}
  .feat{grid-template-columns:1fr}
  .fcard{padding:22px 18px}
  .zl li{grid-template-columns:44px 46px minmax(0,1fr) auto;gap:10px}
  .zf{width:44px;height:44px}
  .ev-sec .bfilters{top:58px}
}
</style>'''

JS = '''<script id="events-js">
(function(){
  var now=new Date(),y=now.getFullYear(),m=('0'+(now.getMonth()+1)).slice(-2),dd=('0'+now.getDate()).slice(-2),today=y+'-'+m+'-'+dd;
  var wk=new Date(now.getTime()+7*864e5),week=wk.getFullYear()+'-'+('0'+(wk.getMonth()+1)).slice(-2)+'-'+('0'+wk.getDate()).slice(-2);
  var evs=[].slice.call(document.querySelectorAll('.ev')),days=[].slice.call(document.querySelectorAll('.day'));
  evs.forEach(function(e){if(e.dataset.d<today)e.remove()});
  days.forEach(function(g){if(g.dataset.d===today){var h=g.querySelector('h3');if(h)h.insertAdjacentHTML('beforeend',' <span class="now">Tonight</span>')}});
  evs=[].slice.call(document.querySelectorAll('.ev'));
  function show(f){
    var n=0;evs.forEach(function(e){var t=e.dataset.t,ok=f==='all'||(f==='week'&&e.dataset.d<=week)||(f==='nye'&&e.dataset.nye)||(f==='zamna'&&e.dataset.z)||(f==='beach'&&t==='beach')||(f==='jungle'&&(t==='jungle'||t==='cenote'))||(f==='club'&&t==='club');e.hidden=!ok;if(ok)n++});
    days.forEach(function(g){g.hidden=!g.querySelector('.ev:not([hidden])')});
    var em=document.querySelector('.ev-empty');if(em)em.hidden=n>0;
  }
  var bs=[].slice.call(document.querySelectorAll('.bf'));
  function pick(f){bs.forEach(function(b){var on=b.dataset.f===f;b.classList.toggle('on',on);b.setAttribute('aria-pressed',on)});show(f)}
  bs.forEach(function(b){b.addEventListener('click',function(){pick(b.dataset.f)})});
  [].slice.call(document.querySelectorAll('[data-show]')).forEach(function(a){a.addEventListener('click',function(){pick(a.dataset.show)})});
  show('all');
})();
</script>'''


def update_sitemap(updated, zam):
    """Adds or refreshes this page's <url> in sitemap.xml, with the cover and the Zamna flyers as images."""
    sm = blog.read('sitemap.xml')
    sm = re.sub(r'\n  <url>\n    <loc>%s</loc>.*?</url>' % re.escape(URL), '', sm, flags=re.S)
    imgs = [(SITE + '/images/' + HERO_IMG, 'Tulum festival season 2027 party flyers')]
    for e in zam:
        f = '%s/%s.jpg' % (FLYERS, slug(e))
        if os.path.exists(os.path.join(ROOT, f)):
            imgs.append((SITE + '/' + f, '%s, Zamna Tulum %s' % (e['name'], short_date(e['date']))))
    img_xml = ''.join('\n    <image:image>\n      <image:loc>%s</image:loc>\n      <image:title>%s</image:title>\n    </image:image>' % (u, esc(t)) for u, t in imgs)
    entry = '  <url>\n    <loc>%s</loc>\n    <lastmod>%s</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>%s\n  </url>' % (URL, updated, img_xml)
    sm = sm.replace('</urlset>', entry + '\n</urlset>')
    blog.write('sitemap.xml', sm)


def main():
    data = json.load(open(os.path.join(ROOT, DATA), encoding='utf8'))
    today = datetime.date.today().isoformat()
    evs = sorted([e for e in data['events'] if (e.get('end') or e['date']) >= today], key=lambda e: e['date'])
    first, last = d(evs[0]['date']), d(max(e.get('end') or e['date'] for e in evs))
    season = '%s %d, %d to %s %d, %d' % (MONTHS[first.month - 1][:3], first.day, first.year, MONTHS[last.month - 1][:3], last.day, last.year)
    venues = len({e['venue'] for e in evs if e['venue']})
    upd = d(data['updated'])
    upd_txt = '%s %d, %d' % (MONTHS[upd.month - 1], upd.day, upd.year)
    nye = [e for e in evs if e.get('nye')]
    zam = [e for e in evs if e.get('zamna_main')]
    zbeach = [e for e in evs if e.get('zamna') and not e.get('zamna_main')]
    dz = next((e for e in evs if e['name'].startswith('Day Zero')), None)
    vip = data['vip']
    c = blog.chrome('en')
    nav = c['nav'].replace(' aria-current="page"', '')
    nav = nav.replace('<a href="/es/blog" lang="es">', '<a href="/es" lang="es">')
    nav = nav.replace('class="nav-season"', 'class="nav-season" aria-current="page"')
    c = dict(c, nav=nav)

    days_html = []
    for day in sorted({e['date'] for e in evs}):
        items = [e for e in evs if e['date'] == day]
        days_html.append('<div class="day" data-d="%s"><h3>%s</h3><ul class="evl">%s</ul></div>' % (
            day, long_date(day), ''.join(event_li(e) for e in items)))
    filters = '<div class="bfilters" role="group" aria-label="Filter parties">%s</div>' % ''.join(
        '<button class="bf%s" data-f="%s" aria-pressed="%s">%s</button>' % (' on' if k == 'all' else '', k, 'true' if k == 'all' else 'false', esc(v))
        for k, v in FILTERS)

    zam_li = ''.join('<li>%s<b>%s</b><span>%s</span>%s</li>' % (flyer(e, 48, 'zf'), short_date(e['date']), esc(e['name']), tix(e)) for e in zam)
    zb_li = ''.join('<li>%s<b>%s</b><span>%s</span>%s</li>' % (flyer(e, 48, 'zf'), short_date(e['date']), esc(re.sub(r'\s*x Zamna (on|at) the Beach', '', e['name'])), tix(e)) for e in zbeach)
    zam_ride = wa(WA_RL, 'Hi Ride Luxe! I need a round trip to Zamna (UX Arena) on ____. Pickup at: ')
    dz_html = ''
    if dz:
        dz_html = '''<div class="fcard" id="day-zero">
      <span class="k">Saturday, January 9</span>
      <h2 class="serif">Day Zero Tulum 2027</h2>
      <p>Damian Lazarus brings Day Zero back to the jungle for one night, from sunset to his closing set at sunrise. The exact venue is shared with ticket holders before the event. Tickets are sold through Ingresse, the official partner.</p>
      <p>Send us the pin as soon as you get it and we plan your drop-off and the ride back.</p>
      <div class="fbtns"><a class="btn btn-solid" href="%s" target="_blank" rel="sponsored noopener">Day Zero tickets</a><a class="btn btn-ghost" href="%s" target="_blank" rel="noopener">Ride to Day Zero</a></div>
    </div>''' % (esc(dz['tickets']), esc(ride_link(dz)))

    faq = [
        ("What's on during Tulum festival season 2027?",
         "%d parties at %d venues between %s: beach club and jungle parties almost every night, %d New Year's Eve parties, Zamna's tenth season from December 31 to January 10, Zamna on the Beach at Odea, Day Zero on January 9, Solomun at Tehmplo on January 7 and Giegling at Nômade on January 11. The calendar on this page lists every one by date, with its official flyer and ticket link." % (len(evs), venues, season.replace(' to ', ' and '), len(nye))),
        ('What are the biggest parties in Tulum in January 2027?',
         'The six Zamna nights (Amnesia 50 Years, Anyma presents ÆDEN, Black Coffee, Adriatique presents X and Adam Port\'s closing night, after Renaissance on New Year\'s Eve), Day Zero on January 9, Solomun at Tehmplo, Monolink and Marco Carola at Bagatelle, and Jimi Jules & Âme at KŌOKAY.'),
        ('When is Zamna Tulum 2027?',
         'Six nights: Renaissance on New Year\'s Eve, then January 2 (Amnesia 50 Years), January 4 (Anyma presents ÆDEN), January 6 (Black Coffee), January 8 (Adriatique presents X) and January 10 (Adam Port).'),
        ('What is Zamna on the Beach?',
         'A series of Zamna beach parties at Odea Beach, separate from the main nights: %s.' % ', '.join('%s (%s)' % (re.sub(r'\s*x Zamna (on|at) the Beach', '', e['name']), short_date(e['date'])) for e in zbeach)),
        ('Is there transportation to Zamna?',
         'Zamna\'s main nights are at UX Arena on Highway 307, north of Tulum, so plan the ride before you go. We do private round trips: we drop you off and pick you up at the time you choose, at one fixed price for the whole vehicle. Send us your hotel and the night on WhatsApp.'),
        ('Where is Zamna this year?',
         'The main nights move to UX Arena, on Highway 307 near Chemuyil, north of Tulum. Use the map pin on your ticket rather than directions to the old jungle site, and agree a pickup time with your driver for the way back.'),
        ('When is Day Zero Tulum 2027?',
         'Saturday, January 9, 2027, in the jungle near Tulum. The location is sent to ticket holders before the event, and tickets are sold through Ingresse, the official ticketing partner.'),
        ('How do I get to parties in Tulum and back?',
         'Taxis work without meters, so agree the fare before you get in. Uber arrived in October 2026, but there are few cars late at night. For a group, a private driver who drops you off and comes back at the time you choose is the easiest way, especially for Zamna and Day Zero, which are outside town.'),
        ('Can I book a VIP table?',
         'Yes. Ashley books VIP tables at every venue on this page, plus beach club and dinner reservations, on WhatsApp at %s.' % vip['display']),
    ]
    faq_html = ''.join('<details><summary>%s</summary><p>%s</p></details>' % (esc(q), esc(a)) for q, a in faq)

    guides = [('/blog/getting-around-tulum', 'Getting around Tulum: taxis, Uber, bikes and private drivers'),
              ('/blog/uber-cancun-tulum-los-cabos', 'Is there Uber in Tulum? What works and where'),
              ('/blog/tulum-airport-vs-cancun-airport', 'Tulum airport or Cancun airport? How to choose'),
              ('/blog/cancun-airport-to-tulum-how-to-get-there', 'How to get from Cancun airport to Tulum'),
              ('/blog/tulum-airport-guide', 'Tulum airport arrival guide')]
    guides_html = ''.join('<li><span>Guide</span><a href="%s">%s</a></li>' % (u, esc(t)) for u, t in guides)

    body = '''<header class="hero sub post-hero">
  <div class="hero-bg"><img fetchpriority="high" src="/images/%(img)s" alt="%(alt)s"></div>
  <div class="hero-veil"></div>
  <div class="hero-veil2"></div>
  <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> &rsaquo; Tulum festival season</nav>
  <div class="hero-grid">
    <div class="hero-content">
      <span class="eyebrow">Party calendar &middot; %(season_short)s</span>
      <h1 class="serif"><span class="ln"><i>Tulum</i></span> <span class="ln"><i><em>festival season 2027</em></i></span></h1>
      <p class="sub">Every ticketed party of the season in one calendar: Zamna, New Year's Eve, Day Zero, beach clubs and jungle parties, with official flyers. Tickets, VIP tables and a private driver there and back.</p>
      <div class="byline"><span>Updated <b>%(upd)s</b></span><span><b>%(n)d</b> parties listed</span></div>
      <div class="ev-jump"><a href="#calendar">Calendar</a><a href="#nye">New Year's Eve</a><a href="#zamna">Zamna</a><a href="#day-zero">Day Zero</a><a href="#vip">VIP tables</a><a href="#getting-there">Getting there</a></div>
    </div>
  </div>
</header>

<section class="ev-sec" id="calendar">
  <div class="wrap">
    <h2 class="serif">Tulum party calendar: December 2026 and January 2027</h2>
    <p class="lead2">Tap <b>Tickets</b> to buy on the official ticket page, <b>Table</b> to book a VIP table with Ashley on WhatsApp, or <b>Ride</b> to get a price for your ride there and back.</p>
    %(filters)s
    %(days)s
    <p class="ev-empty" hidden>No parties in this filter right now. New dates are added every week.</p>
    <p class="ev-note">Lineups, dates and prices are set by each venue and can change, so check the ticket page before you go. Ticket links are partner links. Event flyers belong to each organizer.</p>
  </div>
</section>

<section class="ev-sec" id="nye">
  <div class="wrap">
    <h2 class="serif">Tulum New Year's Eve 2026: %(nnye)d parties for NYE 2027</h2>
    <p class="lead2">From dinner and dancing on the beach to a cenote party at Vesica and Zamna's opening night with Renaissance. It is the busiest night of the season, so book your ride before the 31st and agree a pickup time for the way back.</p>
    <div class="fbtns"><a class="btn btn-solid" href="#calendar" data-show="nye">See the NYE parties</a><a class="btn btn-ghost" href="%(nyeride)s" target="_blank" rel="noopener">Book a NYE ride</a></div>
  </div>
</section>

<section class="ev-sec">
  <div class="wrap feat">
    <div class="fcard" id="zamna">
      <span class="k">December 31 to January 10</span>
      <h2 class="serif">Zamna Tulum 2027: ten years, six nights</h2>
      <p>This season Zamna moves its main nights to UX Arena, on Highway 307 near Chemuyil, north of Tulum. Use the map pin on your ticket, not directions to the old jungle site.</p>
      <ul class="zl">%(zam)s</ul>
      <h3 class="zh">Zamna on the Beach at Odea</h3>
      <ul class="zl">%(zb)s</ul>
      <h3 class="zh">Zamna transportation</h3>
      <p>We drop you off and pick you up at the time you choose, so you are not looking for a taxi on the highway when the night ends.</p>
      <div class="fbtns"><a class="btn btn-solid" href="%(zride)s" target="_blank" rel="noopener">Round trip to Zamna</a><a class="btn btn-ghost" href="%(book)s">Book online</a></div>
    </div>
    %(dz)s
  </div>
</section>

<section class="ev-sec" id="vip">
  <div class="wrap">
    <div class="bookbox"><div><span class="k">VIP tables</span><p class="bb-h">Tables at every venue, plus beach club and dinner reservations</p><p>Book with Ashley on WhatsApp: %(vipd)s. For daily lineups and party announcements, join the WhatsApp groups.</p></div>
    <div class="bb-btns"><a class="btn btn-solid" href="%(vipwa)s" target="_blank" rel="noopener">WhatsApp Ashley</a>%(groups)s</div></div>
  </div>
</section>

<section class="ev-sec" id="getting-there">
  <div class="wrap">
    <h2 class="serif">Getting to Tulum parties and back: taxis, Uber and private drivers</h2>
    <p class="lead2">Tulum's party map is spread out: most beach clubs are on the beach road in the hotel zone, jungle venues such as Gitano Jungle, Tehmplo and Vesica are inland, and Zamna is north of town on Highway 307.</p>
    <div class="tips">
      <div><h3>Taxis</h3><p>They work without meters, so agree the fare before you get in. Uber arrived in October 2026, but there are few cars late at night. <a href="/blog/getting-around-tulum">How to get around Tulum</a></p></div>
      <div><h3>Your own driver</h3><p>For a group night out, a private driver drops you off and comes back at the time you set. <a href="/private-driver">Private driver by the hour</a></p></div>
      <div><h3>Flying in</h3><p>Cancun airport to Tulum from $125 per vehicle, Tulum airport to town from $70. <a href="/cancun-airport-to-tulum">Cancun to Tulum</a> &middot; <a href="/tulum-airport-transfers">Tulum airport</a></p></div>
    </div>
    <div class="bookbox"><div><span class="k">Ride Luxe</span><p class="bb-h">Your ride for the night</p><p>One fixed price for the whole vehicle, from economy sedans to a Mercedes V-Class. Send us the party and your pickup on WhatsApp, or book online.</p></div>
    <div class="bb-btns"><a class="btn btn-solid" href="%(book)s">Book online</a><a class="btn btn-ghost" href="%(rlwa)s" target="_blank" rel="noopener">WhatsApp us</a></div></div>
  </div>
</section>

<section class="ev-sec">
  <div class="wrap faq">
    <h2 class="serif">Tulum festival season 2027: FAQ</h2>
    %(faq)s
  </div>
</section>

<section class="other">
  <div class="wrap">
    <h2 class="serif">Plan the rest of your trip</h2>
    <ul>%(guides)s</ul>
  </div>
</section>''' % dict(
        img=HERO_IMG, alt=esc(HERO_ALT), season=esc(season), season_short='%s %d to %s %d' % (MONTHS[first.month - 1][:3], first.day, MONTHS[last.month - 1][:3], last.day), upd=upd_txt, n=len(evs), filters=filters, zb=zb_li,
        days='\n    '.join(days_html), nnye=len(nye), nyeride=esc(wa(WA_RL, "Hi Ride Luxe! I need a ride for New Year's Eve to ____. Pickup at: ")),
        zam=zam_li, zride=esc(zam_ride), book=blog.BOOK['en'], dz=dz_html, vipd=esc(vip['display']),
        vipwa=esc(wa(vip['whatsapp'], 'Hi Ashley! I found you on Ride Luxe. I would like a VIP table for ')),
        groups=''.join('<a class="btn btn-ghost" href="%s" target="_blank" rel="noopener">%s</a>' % (esc(g['url']), esc(g['label'])) for g in data['groups']),
        rlwa=esc(wa(WA_RL, 'Hi Ride Luxe! I need a ride in Tulum on ____ to ____. Pickup at: ')), faq=faq_html, guides=guides_html)

    title = 'Tulum Festival Season 2027: Zamna, NYE and Party Calendar'
    meta = ('All %d Tulum festival season parties, %s %d to %s %d: Zamna 2027, NYE, Day Zero and beach clubs. '
            'Official flyers, tickets, VIP tables and rides.') % (len(evs), MONTHS[first.month - 1][:3], first.day, MONTHS[last.month - 1][:3], last.day)
    ld = [
        {'@context': 'https://schema.org', '@type': 'WebPage', 'name': title, 'description': meta, 'url': URL,
         'dateModified': data['updated'], 'inLanguage': 'en', 'publisher': {'@type': 'Organization', 'name': 'Ride Luxe', 'url': SITE}},
        {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'Ride Luxe', 'item': SITE + '/'},
            {'@type': 'ListItem', 'position': 2, 'name': 'Tulum festival season', 'item': URL}]},
        {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
            {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]},
    ]
    jsonld = '\n'.join('<script type="application/ld+json">\n%s\n</script>' % jd(x) for x in ld) + '\n' + CSS + '\n' + TYPE_CSS
    hm = blog.head_meta(title, meta, URL, SITE + '/images/' + HERO_IMG, 'en', 'website')
    blog.write(OUT, blog.page('en', c, hm, jsonld, body, JS))
    update_sitemap(data['updated'], zam)
    print(OUT, len(evs), 'events,', len(nye), 'NYE,', len(zam), 'Zamna; meta', len(meta), 'chars; title', len(title))


if __name__ == '__main__':
    if '--flyers' in sys.argv:
        make_flyers(sys.argv[sys.argv.index('--flyers') + 1])
    if '--slugs' in sys.argv:
        for e in json.load(open(os.path.join(ROOT, DATA), encoding='utf8'))['events']:
            print(slug(e), '|', e['name'])
    main()
