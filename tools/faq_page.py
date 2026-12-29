"""Build faq/index.html (store FAQ) with matching FAQPage JSON-LD.

Edit the QA list below, then run: python3 tools/faq_page.py
Rules: only facts the owner has confirmed; no health claims (never tie a product to a condition).
Store facts must match index.html (JSON-LD, hours table), tools/seo.py and tools/llms_txt.py.
"""
import html, json, os, re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..') + '/'
SITE = 'https://naturesnook.co'
UPDATED = 'December 29, 2026'

QA = [
    ('Visiting the store', [
        ("Where is Nature's Nook?",
         "We're at <strong>160 E Valley River Dr #2, Rexburg, ID 83440</strong>. "
         "<a href=\"https://www.google.com/maps/place/Nature's+Nook/@43.8328504,-111.7814928,17z\">Get directions on Google Maps</a>. "
         "Coming from Driggs, Victor, Jackson or Idaho Falls? See <a href=\"/visiting-rexburg/\">visiting from out of town</a>."),
        ("What are your hours?",
         "Monday to Friday 9:00 AM to 6:00 PM, and Saturday 9:00 AM to 5:00 PM. We're closed Sundays, New Year's Day, Thanksgiving Day and Christmas Day."),
        ("Is there parking?",
         "Yes. There's parking right out front, including an accessible (handicap) parking spot."),
        ("What payment do you accept?",
         "Cash, checks, credit and debit cards, and EBT/SNAP for eligible food items."),
        ("How do I reach you?",
         "Call <a href=\"tel:+12083565284\">(208) 356-5284</a> during open hours. We're glad to answer questions, check stock or take a special order over the phone."),
    ]),
    ('Finding products', [
        ("How can I tell if you carry something?",
         "Search our <a href=\"/\">product list</a> by name, brand or ingredient. It lists thousands of products from hundreds of brands, "
         "with shelf prices and label pictures. Stock changes day to day, so if you're making a special trip for one item, "
         "call <a href=\"tel:+12083565284\">(208) 356-5284</a> and we'll check the shelf."),
        ("Can you special order a product you don't carry?",
         "Often, yes. Call us or ask at the register with the brand, product name and size, and we'll see what we can get."),
        ("Can I order ahead and pick up in the store?",
         "Yes. Open any product on the website, choose <strong>Add to pickup order</strong>, and send the order. It's a request, not a purchase: "
         "we confirm what's in stock by text or phone, and you pay in the store when you pick it up. Need it today? Call first."),
        ("Do you sell online or ship?",
         "The website doesn't take payments. You can send a pickup order and pay in the store, or call us with questions."),
        ("Where does the product information on your website come from?",
         "From the package labels. We type the Supplement Facts and ingredients from each label, but labels change, "
         "so always read the package before you buy, especially for allergens."),
        ("What kinds of products do you carry?",
         "Vitamins and supplements, herbs and tinctures (including our own Nature's Nook label), essential oils, homeopathic products, teas, "
         "natural beauty and personal care, kids and baby products, and gluten-free and natural groceries. "
         "Browse <a href=\"/vitamins-supplements-rexburg/\">vitamins &amp; supplements</a>, <a href=\"/herbs-tinctures-rexburg/\">herbs &amp; tinctures</a>, "
         "<a href=\"/gluten-free-foods-rexburg/\">gluten-free foods</a> or <a href=\"/kids-products-rexburg/\">kids &amp; baby</a>."),
        ("Can your staff tell me what I should take?",
         "We're happy to help you find products and read labels with you. We aren't doctors and can't give medical advice. "
         "If you're pregnant, nursing, taking medication or have a health condition, ask your doctor or pharmacist before starting a supplement."),
    ]),
    ('Savings', [
        ("Do I need a membership to shop?",
         "No, everyone is welcome. Membership is free, though, and we can sign you up at the register in about a minute."),
        ("What do members get?",
         "Lower prices on products marked with a blue <strong>SaveNaturally</strong> tag on the shelf, and loyalty points on purchases of $10 or more "
         "to use toward future purchases. Ask at the register for details."),
        ("Do you have a monthly coupon?",
         "Yes. Each month we pick a few products and take money off each one. Bring in <a href=\"/coupon/\">this month's coupon</a> or show it on your phone at the register. "
         "It's for everyone, no membership needed."),
        ("Do you price match?",
         "We can look at matching a price from another local brick-and-mortar store. Bring in the ad or tell us the store and price. We don't match online prices."),
        ("Do you sell gift cards?",
         "Yes. Ask for a Nature's Nook gift card at the register, or call us."),
    ]),
    ('Policies and services', [
        ("What is your return policy?",
         "Return an item within 30 days with your receipt for a refund. Without a receipt, we can give store credit, also within 30 days. "
         "See <a href=\"/returns/\">returns &amp; refunds</a>."),
        ("What is Mary's Health & Wellness Center?",
         "It's inside our store and offers foot baths (40 minutes, $25) and red light therapy (40 minutes, $25). "
         "You can do both at the same time for $35. Call <a href=\"tel:+12083565284\">(208) 356-5284</a> to ask about a time."),
        ("Can I leave a review?",
         "Yes, thank you! Reviews help a small local store a lot. <a href=\"/review/\">Leave a Google review</a>."),
    ]),
]


def plain(s):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', s))).strip()


def build():
    tpl = open(ROOT + 'privacy/index.html', encoding='utf-8').read()
    head = tpl[:tpl.find('</head>')]
    head = re.sub(r'<title>.*?</title>', "<title>Frequently asked questions | Nature's Nook, Rexburg</title>", head, flags=re.S)
    head = re.sub(r'<link rel="canonical"[^>]*>', f'<link rel="canonical" href="{SITE}/faq/">', head)
    head = re.sub(r'<meta name="description"[^>]*>', '', head)
    head = head.replace('<link rel="canonical"',
        '<meta name="description" content="Answers about Nature\'s Nook in Rexburg, Idaho: hours, finding products, pickup orders, '
        'special orders, free membership, the monthly coupon, gift cards and returns.">\n<link rel="canonical"', 1)
    css = ('h2{color:var(--pine);margin-top:2.4rem}'
           'h3{font-size:1.06rem;line-height:1.35;margin:1.4rem 0 .2rem}'
           'h3+p{margin-top:.1rem}')
    head = head.replace('</style>', css + '\n</style>', 1)
    ld = {'@context': 'https://schema.org', '@type': 'FAQPage', 'url': f'{SITE}/faq/',
          'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': plain(a)}}
                         for _, items in QA for q, a in items]}
    head += '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>\n'
    body = tpl[tpl.find('</head>'):tpl.find('<main')]
    foot = tpl[tpl.find('</main>'):].replace(' aria-current="page"', '')
    foot = foot.replace('<li><a href="/returns/">', '<li><a href="/faq/" aria-current="page">FAQ</a></li><li><a href="/returns/">', 1)
    m = ['<main id="main" tabindex="-1">', '<h1>Frequently asked questions</h1>', f'<p class="updated">Last updated {UPDATED}</p>',
         '<p>Quick answers about shopping at Nature\'s Nook. Don\'t see your question? Call us at <a href="tel:+12083565284">(208) 356-5284</a>.</p>']
    for sec, items in QA:
        m.append(f'<h2>{html.escape(sec)}</h2>')
        for q, a in items:
            m.append(f'<h3>{html.escape(q)}</h3>\n<p>{a}</p>')
    os.makedirs(ROOT + 'faq', exist_ok=True)
    open(ROOT + 'faq/index.html', 'w', encoding='utf-8').write(head + body + '\n'.join(m) + '\n' + foot)
    import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import beacon; beacon.add(ROOT + 'faq/index.html')
    return sum(len(i) for _, i in QA)


if __name__ == '__main__':
    print('faq questions:', build())
