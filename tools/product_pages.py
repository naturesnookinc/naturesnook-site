"""Build one crawlable page per photographed product (/p/<slug>/), plus sitemap-products.xml.
Called by tools/seo.py. Only products with a front photo get a page (no thin pages).
Pages state what is on the label: name, brand, size, ingredients/facts, our shelf price. No health claims,
no stock claims, no rating/review markup. Homeopathics and disease-implying names are skipped."""
import re as _re
def _strip(t): return _re.sub(r'<[^>]+>', '', t)
import json, os, re, html, shutil, datetime

e = html.escape


def slug(x):
    s = re.sub(r'[^a-z0-9]+', '-', (x['brand'] + ' ' + x['name'] + ' ' + x['variant'] + ' ' + x['form']).lower().replace("'", '').replace('’', '')).strip('-')
    return (s[:70].rstrip('-') + '-' + x['upc'])


def build_all(root, site, P, CSS, FOOT, FDA, SKIP):
    facts = json.load(open(root + 'data/facts.json'))
    ver = json.load(open(root + 'data/photo_ver.json'))
    out_root = root + 'p/'
    shutil.rmtree(out_root, ignore_errors=True)
    os.makedirs(out_root)
    today = datetime.date.today().isoformat()
    urls = []
    try: together = json.load(open(root + 'data/together.json'))  # {UPC: {"t": heading, "u": [UPCs]}}
    except Exception: together = {}
    byu = {y['upc']: y for y in P}
    for x in P:
        u = x['upc']
        if not os.path.exists(f'{root}photo_lib/w/{u}-front.webp'):
            continue
        txt = ' '.join([x['name'], x['variant']])
        if x['dept'] == 'Homeopathic' or SKIP.search(txt):
            continue
        s = slug(x)
        url = f'{site}/p/{s}/'
        v = f'?v={ver[u]}' if u in ver else ''
        imgs = [k for k in ('front', 'facts', 'back', 'alt2', 'alt3', 'alt4', 'alt5') if os.path.exists(f'{root}photo_lib/w/{u}-{k}.webp')]
        size = x['form'].strip()
        title_core = ' '.join(t for t in (x['brand'], x['name'], x['variant']) if t)
        title = f"{title_core}{' ' + size if size else ''} in Rexburg, Idaho | Nature's Nook"
        price = x.get('shelf_price') or x.get('price')
        desc = f"{title_core}{', ' + size if size else ''}. Carried at Nature's Nook, 160 E Valley River Dr #2, Rexburg, Idaho."
        if price:
            desc += f" Shelf price ${price}."
        ph = ''.join(f'<img src="/photo_lib/w/{u}-{k}.webp{v}" alt="{e(title_core)} {"front" if k=="front" else ("label" if k in ("facts","back") and u!="50045" else "color view")} picture" loading="{"eager" if k=="front" else "lazy"}">' for k in imgs[:6])
        f = facts.get(u)
        ft = ''
        if f:
            rows = ''.join(f'<tr><td>{e(_strip(r[0]))}</td><td>{e(_strip(r[1]))}</td><td>{e(r[2])}</td></tr>' for r in f.get('rows', []))
            ft = f'<h2>{e(f.get("title","Label details"))}</h2>'
            if f.get('serving'):
                ft += f'<p>Serving size: {e(f["serving"])}{(" &middot; Servings per container: " + e(f["servings"])) if f.get("servings") else ""}</p>'
            ft += f'<table class="facts"><tbody>{rows}</tbody></table>'
            if f.get('foot'):
                ft += f'<p>{e(f["foot"])}</p>'
            if f.get('other'):
                ft += f'<p>{e(f["other"])}</p>'
            if f.get('notes'):
                ft += f'<p>{e(f["notes"])}</p>'
            if f.get('by'):
                ft += f'<p class="by">Made by {e(f["by"])}</p>'
        pr = ''
        if price:
            pr = f'<p class="price">Shelf price ${e(price)}'
            if x.get('msrp') and x['msrp'] != price:
                pr += f' <s>${e(x["msrp"])}</s>'
            pr += '</p>'
        ld = {"@context": "https://schema.org", "@graph": [
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Nature's Nook", "item": site + "/"},
                {"@type": "ListItem", "position": 2, "name": title_core, "item": url}]},
            {"@type": "Product", "@id": url + "#product", "name": f"{title_core}{' ' + size if size else ''}",
             "brand": {"@type": "Brand", "name": x['brand']}, "image": f"{site}/photo_lib/w/{u}-front.webp{v}",
             **({"gtin12": u} if len(u) == 12 else {}), "url": url,
             # Shelf price (Tylan, Dec 30 2026). No availability until in-store stock is live.
             "offers": {"@type": "Offer", "price": str(price).replace('$', '').replace(',', ''), "priceCurrency": "USD",
                        "itemCondition": "https://schema.org/NewCondition", "url": url,
                        "seller": {"@type": "HealthFoodStore", "name": "Nature's Nook", "url": site + "/"}}}]}
        if not price:  # no price: no Product markup (Google requires offers/review/rating)
            ld["@graph"] = ld["@graph"][:1]
        from urllib.parse import quote
        q = quote(title_core)
        tg = ''
        if u in together:
            li = ''
            for r in together[u]['u']:
                y = byu.get(r)
                if not y: continue
                nm = ' '.join(t for t in (y['name'], y['variant']) if t) + (' ' + y['form'].strip() if y['form'].strip() else '')
                ok = os.path.exists(f'{root}photo_lib/w/{r}-front.webp') and y['dept'] != 'Homeopathic' and not SKIP.search(y['name'] + ' ' + y['variant'])
                href = f'/p/{slug(y)}/' if ok else '/?q=' + quote(' '.join(t for t in (y['brand'], y['name'], y['variant']) if t))
                pz = y.get('shelf_price') or y.get('price')
                li += f'<li><a href="{href}">{e(y["brand"])} {e(nm)}</a>{" &middot; $" + e(pz) if pz else ""}</li>'
            if li:
                tg = f'<h2>{e(together[u]["t"])}</h2><ul>{li}</ul>'
        page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Nature's Nook">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{site}/photo_lib/w/{u}-front.webp{v}">
<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">
<link rel="icon" href="/favicon.ico" sizes="any">
<style>{CSS}
.pics{{display:flex;flex-wrap:wrap;gap:12px;margin:1rem 0}}.pics img{{max-width:100%;height:auto;max-height:420px;background:#fff;border:1px solid var(--line);border-radius:12px}}
.facts{{border-collapse:collapse;width:100%;background:#fff}}.facts td{{border:1px solid var(--line);padding:.35rem .6rem;vertical-align:top}}.facts td:nth-child(n+2){{text-align:right;white-space:nowrap}}
.price{{font-size:1.2rem;font-weight:700}}.by{{color:var(--muted);font-size:.9rem}}</style>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
<a class="skip" href="#main">Skip to main content</a>
<header><div class="in"><a class="logo" href="/"><img src="/img/logo.svg" alt="Nature's Nook home" width="72" height="44"></a><a href="/">&larr; Back to naturesnook.co</a></div></header>
<main id="main" tabindex="-1">
<h1>{e(title_core)}</h1>
<p>{e(x['brand'])}{' &middot; ' + e(size) if size else ''}</p>
{pr}
<div class="pics">{ph}</div>
{tg}
<p>Carried at Nature's Nook, a local health food store in Rexburg, Idaho. Stock changes, so call ahead and the price in store applies.</p>
<p><a class="btn" href="/?q={q}">See this on our product search</a><a class="btn ghost" href="tel:+12083565284">Call (208) 356-5284</a></p>
{ft}
<div class="box visit">
<h2 style="margin-top:0">Visit Nature's Nook</h2>
<p><strong>160 E Valley River Dr #2, Rexburg, ID 83440</strong><br>Monday&ndash;Friday 9:00 AM&ndash;6:00 PM &middot; Saturday 9:00 AM&ndash;5:00 PM &middot; Sunday closed<br><a href="tel:+12083565284">(208) 356-5284</a></p>
</div>
{FDA}
</main>
{FOOT}
</body>
</html>
"""
        os.makedirs(out_root + s, exist_ok=True)
        open(out_root + s + '/index.html', 'w').write(page)
        urls.append(f'/p/{s}/')
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    for u in urls:
        sm += f'  <url><loc>{site}{u}</loc><lastmod>{today}</lastmod><changefreq>monthly</changefreq><priority>0.5</priority></url>\n'
    open(root + 'sitemap-products.xml', 'w').write(sm + '</urlset>\n')
    return urls
