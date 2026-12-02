# Ride Luxe blog: writing guide for article sources

Each article is one JSON file in `_blog/posts/<slug>.json`. The site generator (`tools/blog/build.py`) turns it into the page, adds the menu, hero, booking boxes, author box, FAQ markup, schema and sitemap entry. Writers only fill the JSON.

## JSON fields

```json
{
  "num": "01",
  "slug": "cancun-airport-to-tulum-how-to-get-there",
  "lang": "en",                      // "en" or "es"
  "dest": "cun",                     // cun | tqo | sjd | mty | ibz | all
  "category": "Airports",            // EN: Airports | Getting around | Destinations | Plan your trip | Groups & business
                                     // ES: Aeropuertos | Cómo moverte | Destinos | Planea tu viaje | Grupos y negocios
  "title": "...",                    // <title> tag, max 60 characters, main keyword near the start
  "h1": "...",                       // on-page headline (the approved title from the plan)
  "meta": "...",                     // meta description, 120 to 158 characters
  "dek": "...",                      // one or two sentences under the H1, max 200 characters
  "answer": "...",                   // "Quick answer" box at the top: 40 to 70 words, plain text, answers the search directly
  "keyword": "...",
  "secondary": ["..."],
  "body": "<h2>...</h2><p>...</p> ...", // article HTML, see allowed markup below
  "faq": [{"q": "...", "a": "..."}],  // 4 to 6 questions people actually search; answers 30 to 80 words, plain text
  "sources": [{"name": "...", "url": "https://..."}], // every external fact you used, official sources first
  "cta": {"route": "/cancun-airport-to-tulum", "label": "..."}, // booking target for the closing box (see brief)
  "words": 1450                      // approximate word count of body
}
```

## Allowed markup in `body`

- `<h2>`, `<h3>`, `<p>`, `<ul><li>`, `<ol><li>`, `<strong>`, `<em>`, `<a href>`.
- Comparison table: `<table class="cmp"><thead><tr><th>..</th></tr></thead><tbody><tr><td>..</td></tr></tbody></table>` (max 5 columns, short cells).
- Fact strip: `<div class="factbox"><div><span class="k">Distance</span><span class="v">119 km</span></div>...</div>` (2 to 4 items).
- Tip callout: `<div class="tip"><p><strong>Local tip:</strong> ...</p></div>` (use 1 to 3 times).
- Booking box placeholder: put `<!--BOOK-->` once, after the section where the reader is most ready to book. The generator replaces it with the right box (booking engine for Mexico, WhatsApp quote for Ibiza).
- No inline styles, no images, no scripts, no `<h1>`, no em dashes used as sentence connectors more than a couple of times.
- Internal links: root-relative (`/cancun-airport-to-tulum`, `/es/transporte-aeropuerto-cancun`). Link every page listed under "links" in the brief at least once, with natural anchor text that contains a keyword. External links: full URL; they get `rel="noopener"` automatically.

## Facts: the rules

1. **Ride Luxe facts come only from the site.** Prices, vehicles, waiting time, meeting point, inclusions, drive times: copy them from the existing pages in this repo (read the HTML). Never invent a Ride Luxe price, vehicle, policy or promise. If a page does not state something (for example a Los Cabos or Monterrey price), say "fixed price per vehicle, quoted when you book" or similar, without numbers.
2. **Everything else must be verified on the web** (airport rules, ADO bus fares and schedules, Tren Maya stations, taxi rates, Uber rules, ferry times, club locations). Prefer official sources: airport operators (ASUR, GAP, OMA, Aena), ADO, Tren Maya, government, operators' own sites; then recent reputable guides. Put each one in `sources`.
3. If you cannot verify a number, give a range with "about" or "roughly" and the source, or leave it out. Never present a guess as fact. Prices change: say "in 2026" or "at the time of writing (December 2026)".
4. Do not claim anything about competitors by name except publicly verifiable facts (for example "ADO runs buses from Terminal 2 and 4").
5. Ibiza: Ride Luxe has no online booking there and no published prices; the booking path is a WhatsApp quote. Prices for Ride Luxe Ibiza are never stated.

## Style

- Write for a traveler planning a trip: short sentences, concrete numbers, what to do step by step. Answer the question in the first paragraph.
- Second person ("you"). Warm and expert, like a local who drives these roads every day. No hype words (amazing, unforgettable, seamless, nestled, hidden gem), no "In conclusion", no filler intros.
- Be fair to other options (bus, taxi, Uber, shuttle). Say when they are the right choice. Then explain when a private transfer is worth it. This honesty is what makes the article rank and convert.
- Main keyword: in `title`, `h1`, the first 100 words, one H2 and `meta`. Secondary keywords: once each, naturally. Never stuff.
- Length: 1,200 to 1,800 words in `body`.
- Spanish articles: Mexican Spanish ("chofer", "camioneta", "boleto"), except Ibiza content which uses Spain Spanish ("chófer", "coche"). Prices in MXN for Mexican buses and taxis, USD for Ride Luxe Mexico (as on the site), EUR in Ibiza.
- Follow the approved H2 list from the brief. You may add an H3 under any H2 or one extra H2 if the reader clearly needs it. Always end with a short "FAQ" handled by the `faq` field, not in `body` (so do not write an FAQ H2 in body).

## Lessons from Phase 1 (follow these too)

- The page already shows a "Quick answer" / "Respuesta rápida" box from the `answer` field. Do not start the body with an H2 called "Quick answer", "The short answer" or "Respuesta rápida": open with a comparison or a real section instead.
- `h1` is the approved title from the brief. If it lacks the exact main keyword, put the keyword in `title`, `meta`, the first 100 words and one H2.
- `cta.label` is written in the article's language (the briefs' CTA notes are in Spanish for the owner).
- `dest` "all" is for articles that cover several Mexican destinations.
- Link to the other published guides when they help the reader (list below). Use root-relative URLs. Read the related guide first so you never contradict it; if you find a contradiction with a guide or a site page, keep the site page's Ride Luxe facts and report it.
- Published guides: /blog/cancun-airport-to-tulum-how-to-get-there, /blog/cancun-airport-arrival-guide, /blog/tulum-airport-vs-cancun-airport, /es/blog/aeropuerto-cancun-a-tulum-y-playa-del-carmen, /blog/los-cabos-airport-arrival-guide, /blog/cabo-san-lucas-vs-san-jose-del-cabo, /es/blog/aeropuerto-monterrey-a-san-pedro, /blog/ibiza-airport-to-san-antonio-playa-den-bossa, /blog/ibiza-clubs-how-to-get-there, /blog/uber-cancun-tulum-los-cabos (JSON sources in `_blog/posts/`).
- Web search is shared and limited: plan your searches (about 12 to 15 per article), prefer official sources, and do not try to open sites that refuse automated fetches more than once.
