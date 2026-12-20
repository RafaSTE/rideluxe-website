"""Downloads the official flyer of every party whose flyer is new or has changed.

Run from the repo root after import_biosite.py:
    python3 tools/events/fetch_flyers.py /tmp/flyers        # downloads into /tmp/flyers
    python3 tools/events/build.py --flyers /tmp/flyers      # makes the squares and rebuilds the page

The flyer comes from each ticket page (its og:image), Bagatelle's date banners, or Zamna's
featured image. _events/flyers.json remembers the source of every flyer, so only new or
changed ones are downloaded. Parties with only an Instagram link, and ticket sites that block
automated visits, keep their date tile; drop a file named <slug>.jpg in the folder by hand.
"""
import hashlib, html, importlib.util, json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
spec = importlib.util.spec_from_file_location('ev', os.path.join(ROOT, 'tools', 'events', 'build.py'))
ev = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ev)

SEEN = os.path.join(ROOT, '_events', 'flyers.json')
UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'
BAGATELLE = 'mandalatickets.com/es/tulum/disco/bagatelle'
BANNERS = 'https://mandalatickets.com/assets/uploads/eventos_slider/'
MON = {'dec': '2026-12', 'jan': '2027-01', 'feb': '2027-02', 'mar': '2027-03'}
# Bagatelle banners without a date in the file name
BAG_EXTRA = {'2026-12-28': 'BGT_Somma_4000x1200.jpg', '2027-01-08': 'Marco-carola-bagatelle1-web.jpg',
             '2027-01-10': 'BGT_Echonomist_Jenia_4000x1200.jpg'}
_pages = {}


def get(url):
    if url not in _pages:
        r = subprocess.run(['curl', '-sSL', '--max-time', '40', '-A', UA, url], capture_output=True)
        _pages[url] = r.stdout.decode('utf8', 'replace') if r.returncode == 0 else ''
    return _pages[url]


def og_image(page):
    m = (re.search(r'<meta[^>]+(?:property|name)=["\'](?:og:image|twitter:image)(?::src)?["\'][^>]*content=["\']([^"\']+)', page)
         or re.search(r'<meta[^>]+content=["\']([^"\']+)["\'][^>]*(?:property|name)=["\'](?:og:image|twitter:image)', page))
    return html.unescape(m.group(1)) if m else None


def bagatelle_banner(e):
    page = get(e['tickets'])
    by_date = {}
    for b in sorted(set(re.findall(r'eventos_slider/([^"\')]*?\.(?:jpg|jpeg|png|webp))', page))):
        m = re.search(r'_(dec|jan|feb|mar)(\d\d)', b.lower())
        if m and 'nyedinner' not in b.lower():
            by_date.setdefault('%s-%s' % (MON[m.group(1)], m.group(2)), b)
        m = re.search(r'(\d\d)\.(\d\d)\.(\d\d)', b)
        if m:
            by_date.setdefault('20%s-%s-%s' % (m.group(3), m.group(2), m.group(1)), b)
    b = by_date.get(e['date']) or BAG_EXTRA.get(e['date'])
    return BANNERS + b if b else None


def flyer_url(e):
    u = e['tickets']
    if e.get('info_only'):
        return None
    if BAGATELLE in u:
        return bagatelle_banner(e)
    if 'zamnafestival.com' in u:
        m = re.search(r'/storage/events/featured/[A-Za-z0-9]+\.(?:jpg|jpeg|png|webp|JPG|JPEG|PNG|WEBP)', get(u))
        return 'https://zamnafestival.com' + m.group(0) if m else None
    return og_image(get(u))


def main(out):
    os.makedirs(out, exist_ok=True)
    data = json.load(open(os.path.join(ROOT, ev.DATA), encoding='utf8'))
    seen = json.load(open(SEEN, encoding='utf8')) if os.path.exists(SEEN) else {}
    new, same, missing = [], 0, []
    for e in data['events']:
        s = ev.slug(e)
        src = flyer_url(e)
        have = os.path.exists(os.path.join(ROOT, ev.FLYERS, s + '.jpg'))
        if not src:
            if not have:
                missing.append(s)
            continue
        if have and seen.get(s) == src:
            same += 1
            continue
        ext = (re.search(r'\.(jpe?g|png|webp)', src.lower()) or re.search('(jpg)', 'jpg')).group(1)
        f = os.path.join(out, '%s.%s' % (s, ext))
        r = subprocess.run(['curl', '-sSL', '--max-time', '60', '-A', UA, '-o', f, '-w', '%{http_code}', src.replace(' ', '%20')],
                           capture_output=True, text=True)
        if r.stdout == '200' and os.path.getsize(f) > 2000:
            seen[s] = src
            new.append(s)
        else:
            if os.path.exists(f):
                os.remove(f)
            missing.append(s)
    json.dump(seen, open(SEEN, 'w', encoding='utf8'), indent=1, sort_keys=True)
    print('downloaded %d new or changed flyers, %d unchanged' % (len(new), same))
    for s in new:
        print('  +', s)
    if missing:
        print('no flyer (date tile):', len(missing))
        for s in missing:
            print('  -', s)


if __name__ == '__main__':
    main(sys.argv[1])
