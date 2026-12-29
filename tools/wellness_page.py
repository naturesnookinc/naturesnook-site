"""Build marys-wellness-center-rexburg/index.html: the page for Mary's Health & Wellness Center inside the store.

Run: python3 tools/wellness_page.py   (seo.py lists the page in sitemap.xml and llms.txt)
Rules: services, times and prices only as the owner gave them. No health claims: never say what a foot bath
or red light therapy treats, helps or improves. Prices must match the Wellness section in index.html.
"""
import html, json, os, re, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..') + '/'
SITE = 'https://naturesnook.co'
SLUG = 'marys-wellness-center-rexburg'
UPDATED = 'December 29, 2026'
SERVICES = [  # name, minutes, price, note
    ('Foot bath', 40, 25, ''),
    ('Red light therapy', 40, 25, ''),
    ('Foot bath and red light therapy at the same time', 40, 35, 'Foot bath $25 plus red light therapy $10'),
]
QA = [
    ("Where is Mary's Health & Wellness Center?",
     "Inside Nature's Nook at <strong>160 E Valley River Dr #2, Rexburg, ID 83440</strong>. Come in the front door and ask at the register."),
    ("How do I book a time?",
     "Call <a href=\"tel:+12083565284\">(208) 356-5284</a> during store hours and we'll find a time that works. You can also ask at the register."),
    ("How long is a session?",
     "Each session is 40 minutes. When you do a foot bath and red light therapy together, both happen at the same time, so it's still 40 minutes."),
    ("How much does it cost?",
     "A foot bath is $25 and red light therapy is $25. Doing both at the same time is $35."),
    ("Is this medical treatment?",
     "No. Our sessions are not medical care and aren't meant to diagnose or treat any condition. If you're pregnant, have a medical device "
     "or a health condition, or take medication, ask your doctor before booking."),
]


def plain(s):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', s))).strip()


def build():
    tpl = open(ROOT + 'privacy/index.html', encoding='utf-8').read()
    head = tpl[:tpl.find('</head>')]
    title = "Mary's Health & Wellness Center: Foot Baths & Red Light Therapy in Rexburg | Nature's Nook"
    head = re.sub(r'<title>.*?</title>', f'<title>{html.escape(title)}</title>', head, flags=re.S)
    head = re.sub(r'<link rel="canonical"[^>]*>', f'<link rel="canonical" href="{SITE}/{SLUG}/">', head)
    head = re.sub(r'<meta name="description"[^>]*>', '', head)
    desc = ("Foot baths and red light therapy inside Nature's Nook in Rexburg, Idaho. 40-minute sessions: $25 each, or both at the same time for $35. "
            "Call (208) 356-5284 to book.")
    head = head.replace('<link rel="canonical"', f'<meta name="description" content="{html.escape(desc)}">\n'
                        f'<meta property="og:title" content="{html.escape(title)}">\n<meta property="og:description" content="{html.escape(desc)}">\n'
                        f'<meta property="og:image" content="{SITE}/img/wellness.webp">\n<link rel="canonical"', 1)
    css = ('h2{color:var(--pine);margin-top:2.2rem}h3{font-size:1.06rem;line-height:1.35;margin:1.3rem 0 .2rem}h3+p{margin-top:.1rem}'
           '.wc-photo{width:100%;height:auto;border-radius:6px;margin:1rem 0 .4rem}'
           '.prices{width:100%;border-collapse:collapse;margin:.6rem 0 1rem}.prices th,.prices td{text-align:left;padding:.65rem .2rem;border-bottom:1px solid var(--line);vertical-align:top}'
           '.prices td.p{text-align:right;white-space:nowrap;font-weight:650}.prices small{display:block;color:var(--muted,#555);font-weight:400}'
           '.call{display:inline-block;background:var(--pine);color:#fff;text-decoration:none;font-weight:650;padding:.7rem 1.1rem;border-radius:6px;margin:.4rem 0}'
           '.call:focus-visible{outline:3px solid #8a4a1f;outline-offset:2px}')
    head = head.replace('</style>', css + '\n</style>', 1)
    ld = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'HealthAndBeautyBusiness', '@id': f'{SITE}/{SLUG}/#center', 'name': "Mary's Health & Wellness Center",
         'url': f'{SITE}/{SLUG}/', 'image': f'{SITE}/img/wellness.webp', 'telephone': '+1-208-356-5284',
         'containedInPlace': {'@type': 'HealthFoodStore', 'name': "Nature's Nook", 'url': f'{SITE}/'},
         'address': {'@type': 'PostalAddress', 'streetAddress': '160 E Valley River Dr #2', 'addressLocality': 'Rexburg',
                     'addressRegion': 'ID', 'postalCode': '83440', 'addressCountry': 'US'},
         'openingHoursSpecification': [
             {'@type': 'OpeningHoursSpecification', 'dayOfWeek': ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'], 'opens': '09:00', 'closes': '18:00'},
             {'@type': 'OpeningHoursSpecification', 'dayOfWeek': 'Saturday', 'opens': '09:00', 'closes': '17:00'}],
         'makesOffer': [{'@type': 'Offer', 'price': f'{p}.00', 'priceCurrency': 'USD',
                         'itemOffered': {'@type': 'Service', 'name': n, 'description': f'{m}-minute session'}} for n, m, p, _ in SERVICES]},
        {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': plain(a)}} for q, a in QA]}]}
    head += '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>\n'
    body = tpl[tpl.find('</head>'):tpl.find('<main')]
    foot = tpl[tpl.find('</main>'):].replace(' aria-current="page"', '')
    rows = ''.join(f'<tr><th scope="row">{html.escape(n)}<small>{m} minutes{(" · " + html.escape(note)) if note else ""}</small></th>'
                   f'<td class="p">${p}</td></tr>' for n, m, p, note in SERVICES)
    m = ['<main id="main" tabindex="-1">',
         "<h1>Mary's Health &amp; Wellness Center</h1>",
         "<p>Foot baths and red light therapy, right here inside Nature's Nook in Rexburg. Sessions are 40 minutes. Call to ask about a time.</p>",
         '<p><a class="call" href="tel:+12083565284">Call (208) 356-5284</a></p>',
         '<img class="wc-photo" src="/img/wellness-640.webp" srcset="/img/wellness-640.webp 640w, /img/wellness.webp 1200w" sizes="(max-width:760px) 92vw, 720px" '
         'width="1200" height="900" alt="The sitting area at Mary\'s Health and Wellness Center: two red upholstered chairs with leaf-pattern pillows on either side '
         'of a cream console table with a salt lamp, plant and wellness equipment">',
         '<h2>Services and prices</h2>',
         f'<table class="prices"><tbody>{rows}</tbody></table>',
         '<h2>Questions</h2>']
    for q, a in QA:
        m.append(f'<h3>{html.escape(q)}</h3>\n<p>{a}</p>')
    m.append('<p>While you\'re here, browse the store: <a href="/">search our products</a>, see <a href="/coupon/">this month\'s specials</a> '
             'or read the <a href="/faq/">store FAQ</a>.</p>')
    os.makedirs(ROOT + SLUG, exist_ok=True)
    out = ROOT + SLUG + '/index.html'
    open(out, 'w', encoding='utf-8').write(head + body + '\n'.join(m) + '\n' + foot)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import beacon; beacon.add(out)
    return out


if __name__ == '__main__':
    print('wrote', build())
