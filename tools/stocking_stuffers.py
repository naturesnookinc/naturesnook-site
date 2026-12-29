"""Build /stocking-stuffers/ from data/products.json (prices stay in sync). Edit PICKS to change items."""
import json, html, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PICKS = ['792850907638','858699001255','858699001828','792850110991','792850023130','810074692496',
         '367703135003','22224203050','858699001873','18787781050','18787771082','818972022391',
         # items without a front photo show a text placeholder until one is added (photo_lib.py UPC front file)
         '830028001501','830028000863','830028000771','830028000856','830028000832','830028000887',
         '698189001385','890146001494','810165011953','810165019614','810165019454','855188003981']
P = {x['upc']: x for x in json.load(open(f'{R}/data/products.json'))}
e = html.escape
items = []
for u in PICKS:
    x = P.get(u)
    if not x: continue
    items.append(x)
items.sort(key=lambda x: float(x['price']))
def pic(x):
    if os.path.exists(f'{R}/photo_lib/w/{x["upc"]}-front.webp'):
        return f'<img src="/photo_lib/w/{x["upc"]}-front.webp" alt="" loading="lazy">'
    return f'<span class="ph">{e(x["brand"])}</span>'
cards = ''.join(
    f'<li><a href="/#p{x["upc"]}"><span class="pic">{pic(x)}</span>'
    f'<span class="nm">{e(x["name"])}{(": "+e(x["variant"].split(",")[0])) if x.get("variant") and len(x["variant"].split(",")[0])<=22 else ""}</span><span class="mt">{e(x["brand"])}</span>'
    f'<span class="pr"><b>${float(x["price"]):.2f}</b></span></a></li>\n' for x in items)
src = open(f'{R}/coupon/index.html').read()
head = src[:src.index('<title>')]
css = src[src.index('<style>'):src.index('</style>')]
extra = """
h1{font-size:clamp(2.1rem,6.5vw,3.6rem)}
.lead{text-align:center;font-size:1.05rem;margin:.7rem auto 1.4rem;max-width:40rem}
.ph{font:800 1.7rem Archivo,sans-serif;color:#1d7542;letter-spacing:.02em}
.gift{display:flex;gap:18px;align-items:center;background:#fff;border:2px solid var(--pine);padding:16px;margin:0 0 22px}
.gift img{width:min(260px,42%);height:auto;flex:none}
.gift h2{font:800 1.6rem Archivo,sans-serif;margin:0 0 .3rem}.gift p{margin:.2rem 0;line-height:1.45}
.gift .tag{display:inline-block;background:#e8a33d;font:800 .85rem Archivo,sans-serif;padding:.2rem .6rem;margin-bottom:.5rem;letter-spacing:.03em}
h2.sec{font:800 1.5rem Archivo,sans-serif;margin:0 0 12px}
.grid{grid-template-columns:repeat(2,minmax(0,1fr))}
@media(min-width:760px){.grid{grid-template-columns:repeat(4,minmax(0,1fr))}}
@media(max-width:520px){.gift{flex-direction:column;text-align:center}.gift img{width:70%}}
"""
css = css.replace('.grid{grid-template-columns:repeat(2,minmax(0,1fr))}\n@media(min-width:760px){.grid{grid-template-columns:repeat(auto-fit,minmax(125px,1fr))}}\n', '')
title = "Stocking Stuffers | Nature's Nook, Rexburg"
desc = "Gift cards and small stocking stuffers at Nature's Nook in Rexburg: lip balms, soap, licorice and more, most under $7."
head = head.replace('<meta charset="utf-8">', '<meta charset="utf-8">', 1)
page = head + f"""<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Nature's Nook">
<meta property="og:url" content="https://naturesnook.co/stocking-stuffers/">
<meta property="og:title" content="Stocking stuffers | Nature's Nook">
<meta property="og:description" content="{e(desc)}">
<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">
<link rel="icon" type="image/png" sizes="192x192" href="/img/icon-192.png">
<link rel="icon" href="/favicon.ico">
<link rel="canonical" href="https://naturesnook.co/stocking-stuffers/">
<meta name="color-scheme" content="light">
{css}{extra}</style>
</head>
<body>
<div class="wrap">
  <div class="top"><a href="/"><img src="/img/logo.svg" alt="Nature's Nook"></a><a class="home" href="/">naturesnook.co</a></div>
  <div class="coupon">
    <h1>Stocking stuffers</h1>
    <p class="lead">Easy gifts from Nature's Nook. Start with a gift card, then fill in with a few small things.</p>
    <div class="gift"><img src="/img/gift-card.webp" alt="Nature's Nook gift card" width="312" height="200">
      <div><span class="tag">GIFT CARD</span><h2>Nature's Nook gift card</h2><p>The easy gift for anyone on your list. Ask for one at the register, or call us.</p></div></div>
    <h2 class="sec">Small gifts, most under $7</h2>
    <ul class="grid">
{cards}    </ul>
    <p class="foot">Prices are shelf prices at Nature's Nook, 160 E Valley River Dr #2, Rexburg. Stock changes, so call to check a favorite.</p>
  </div>
  <div class="btns">
    <a class="btn main" id="dir" href="https://www.google.com/maps/dir/?api=1&destination=Nature%27s+Nook+160+E+Valley+River+Rd+%232+Rexburg+ID">Get directions</a>
    <a class="btn" href="tel:+12083565284">Call (208) 356-5284</a>
    <a class="btn" href="/coupon/">See this month's coupon</a>
  </div>
  <p class="note"><a href="/returns/">Returns</a> &middot; <a href="/privacy/">Privacy</a> &middot; <a href="/terms/">Terms</a> &middot; <a href="/accessibility/">Accessibility</a></p>
</div>
<script>
(function(){{var a=document.getElementById('dir');if(/iPhone|iPad|iPod|Macintosh/.test(navigator.userAgent)&&('ontouchend' in document||/iPhone|iPad|iPod/.test(navigator.userAgent))){{a.href='https://maps.apple.com/?daddr=160+E+Valley+River+Rd+%232,+Rexburg,+ID&q=Nature%27s+Nook';}}}})();
</script>
</body>
</html>
"""
os.makedirs(f'{R}/stocking-stuffers', exist_ok=True)
open(f'{R}/stocking-stuffers/index.html', 'w').write(page)
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__))); import beacon; beacon.add(f'{R}/stocking-stuffers/index.html')
print(len(items), 'items')
