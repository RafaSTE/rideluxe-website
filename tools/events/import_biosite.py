"""Imports Ashley's party list (bio.site/tulumpartyamigos) into _events/tulum-season.json.

Download the page first, then run from the repo root:
    curl -sSL -o /tmp/bio.html https://bio.site/tulumpartyamigos
    python3 tools/events/import_biosite.py /tmp/bio.html

It rebuilds the event list from the page, keeps the VIP/groups settings, sets "updated" to
today and prints what changed (new, removed, renamed, new ticket links). Venues it does not
know are reported as type "other": add them to TYPE below and run it again.
"""
import datetime, html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA = os.path.join(ROOT, '_events', 'tulum-season.json')

MONTHS = {'Dec': (2026, 12), 'Jan': (2027, 1), 'Feb': (2027, 2), 'Mar': (2027, 3), 'Apr': (2027, 4)}
TYPE = {'Gitano Jungle': 'jungle', 'Gitano Beach': 'beach', 'Papaya Playa Project': 'beach', 'Bagatelle Beach': 'beach',
        'Bonbonniere Nightclub': 'club', 'Ahau Beach': 'beach', 'KŌOKAY Beach': 'beach', 'Vesica Cenote': 'cenote',
        'Mia Beach': 'beach', 'Nômade Beach': 'beach', 'Zamna Jungle Festival': 'festival', 'Ikal Arena Beach': 'beach',
        'Kuul Beach': 'beach', 'Tulumania Beach': 'beach', 'Tehmplo Jungle': 'jungle', 'Odea Beach': 'beach',
        'UMi Beach': 'beach', 'Be Tulum': 'beach', 'Nômade (Macondo)': 'beach'}
VENUE_FIX = {'Nômade (Macond)': 'Nômade (Macondo)'}
NAME_FIX = {'AMNESIA 50 YEARS WORLD TOUR': 'Amnesia 50 Years World Tour', 'ANYMA presents ÆDEN Tulum': 'Anyma presents ÆDEN Tulum',
            'Defiinition LA ... DIA 1': 'Definition LA: Día 1',
            'Clapton': 'Claptone'}


def parse(page):
    events = []
    for m in re.finditer(r'<a\b[^>]*href="([^"]+)"[^>]*>(.*?)</a>', page, re.S):
        url = html.unescape(m.group(1))
        label = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', m.group(2)))).strip()
        end = None
        if label.startswith('NYE'):
            date, rest = '2026-12-31', label.split('✨', 1)[-1].strip()
        else:
            mm = re.match(r'(Dec|Jan|Feb|Mar|Apr) (\d+)(?:-(\d+))? ?- ?(.*)', label)
            if not mm:
                continue
            y, mo = MONTHS[mm.group(1)]
            date, rest = datetime.date(y, mo, int(mm.group(2))).isoformat(), mm.group(4).strip()
            if mm.group(3):
                end = datetime.date(y, mo, int(mm.group(3))).isoformat()
        name, venue = ([x.strip() for x in rest.rsplit(' @', 1)] if ' @' in rest else (rest, ''))
        if not venue and name in TYPE:
            venue, name = name, "New Year's Eve at " + name
        name = re.sub(r'\s+', ' ', name)
        venue, name = VENUE_FIX.get(venue, venue), NAME_FIX.get(name, name)
        e = {'date': date, 'name': name, 'venue': venue,
             'type': TYPE.get(venue, 'jungle' if 'Day Zero' in name else 'other'), 'tickets': url}
        if end:
            e['end'] = end
        if date == '2026-12-31':
            e['nye'] = True
        if venue == 'Zamna Jungle Festival':
            e['zamna'] = e['zamna_main'] = True
        elif 'zamna' in name.lower():
            e['zamna'] = True
        if 'instagram.com' in url:
            e['info_only'] = True
        events.append(e)
    return events


def key(e):
    return (e['date'], e['venue'], e['name'].lower())


def main(path):
    page = open(path, encoding='utf8', errors='replace').read()
    data = json.load(open(DATA, encoding='utf8'))
    old, new = data['events'], parse(page)
    if len(new) < 10:
        sys.exit('Only %d events found: the page layout may have changed, nothing written.' % len(new))
    today = datetime.date.today().isoformat()
    oldk = {key(e): e for e in old}
    newk = {key(e): e for e in new}
    old_by_url = {e['tickets']: e for e in old}
    added = [e for k, e in newk.items() if k not in oldk]
    gone = [e for k, e in oldk.items() if k not in newk and (e.get('end') or e['date']) >= today]
    relinked = [e for k, e in newk.items() if k in oldk and oldk[k]['tickets'] != e['tickets']]
    renamed = [(old_by_url[e['tickets']], e) for e in added if e['tickets'] in old_by_url and 'instagram.com' not in e['tickets']]
    data['events'], data['updated'] = new, today
    json.dump(data, open(DATA, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    print('%d events now (%d before); updated %s' % (len(new), len(old), today))
    for title, rows in (('NEW', added), ('NO LONGER LISTED', gone), ('NEW TICKET LINK', relinked)):
        print('\n%s (%d)' % (title, len(rows)))
        for e in rows:
            print('  %s  %s @ %s' % (e['date'], e['name'], e['venue'] or '-'))
    if renamed:
        print('\nLIKELY RENAMED (same ticket link)')
        for o, n in renamed:
            print('  %s -> %s' % (o['name'], n['name']))
    unknown = sorted({e['venue'] for e in new if e['type'] == 'other'})
    if unknown:
        print('\nUNKNOWN VENUES (add to TYPE):', ', '.join(unknown))


if __name__ == '__main__':
    main(sys.argv[1])
