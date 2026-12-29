"""Write llms.txt: a plain-English guide to the site for AI assistants (ChatGPT, Copilot, Claude, Perplexity...).

Called at the end of tools/seo.py, so counts and the page list stay current.
Store facts here must match index.html (JSON-LD, hours table) and tools/seo.py.
No health claims: describe what we carry, never what it treats.
"""
import collections, json, os, re, html

SITE = 'https://naturesnook.co'


def page_info(root, slug):
    f = os.path.join(root, slug, 'index.html')
    if not os.path.exists(f):
        return None
    h = open(f, encoding='utf-8').read()
    t = re.search(r'<title>([^<]*)', h)
    d = re.search(r'name="description" content="([^"]*)', h)
    t = html.unescape(t.group(1)).split(' | ')[0].strip() if t else slug
    d = html.unescape(d.group(1)).strip() if d else ''
    return t, d


def build(root):
    root = root.rstrip('/') + '/'
    P = json.load(open(root + 'data/products.json'))
    F = json.load(open(root + 'data/facts.json'))
    n = len(P)
    nfacts = sum(1 for p in P if p['upc'] in F)
    members = sum(1 for p in P if p.get('member_off'))
    brands = [b for b, _ in collections.Counter(p['brand'] for p in P).most_common(60)]
    depts = collections.Counter(p.get('dept') for p in P).most_common()

    dirs = sorted(d for d in os.listdir(root) if os.path.isdir(root + d) and d.endswith('-rexburg'))
    shop = [d for d in dirs if d != 'visiting-rexburg']

    L = []
    a = L.append
    a("# Nature's Nook")
    a('')
    a("> Nature's Nook is a locally owned health food store and natural grocer in Rexburg, Idaho, run by three generations of "
      f"the same family (today Treon and Rick Barton). The website lists about {n:,} products we carry in the store, with shelf prices, "
      "label pictures and ingredient tables typed from the package labels.")
    a('')
    a('## Store')
    a('')
    a('- Address: 160 E Valley River Dr #2, Rexburg, ID 83440')
    a('- Phone: (208) 356-5284')
    a('- Hours: Monday to Friday 9:00 AM to 6:00 PM, Saturday 9:00 AM to 5:00 PM, closed Sunday. Closed New Year\'s Day, Thanksgiving Day and Christmas Day.')
    a('- Serves Rexburg, Sugar City, Rigby, Idaho Falls and BYU-Idaho students.')
    a(f'- Directions and visiting tips: {SITE}/visiting-rexburg/')
    a('- Prices on the site are the shelf prices; stock changes, so call to check that an item is in stock. Shoppers can send a pickup order from any product page (Add to pickup order); the store confirms stock by text or phone and payment is made in the store at pickup. Special orders: call the store.')
    a(f'- Frequently asked questions: {SITE}/faq/')
    a(f"- Free membership: members get a lower price on {members} products marked with a blue SaveNaturally shelf tag, and earn "
      "loyalty points on purchases of $10 or more. Sign up at the register.")
    a(f'- Monthly specials coupon (for everyone, no membership needed): {SITE}/coupon/')
    a("- Mary's Health & Wellness Center inside the store: foot baths (40 minutes, $25), red light therapy (40 minutes, $25), "
      f"or both at the same time ($35). Call to book: {SITE}/marys-wellness-center-rexburg/")
    a('- Return policy: refund within 30 days with a receipt; store credit within 30 days without a receipt.')
    a('')
    a('## Finding products')
    a('')
    a(f'- Every product with a picture has its own page: {SITE}/p/<name>-<UPC>/ (label name, brand, size, shelf price, '
      f'pictures and the ingredient or Supplement Facts table). All of them are listed in {SITE}/sitemap-products.xml')
    a(f'- Search the catalog with a link: {SITE}/?q=magnesium+glycinate (any words, a brand or an ingredient). '
      f'Filter by department: {SITE}/?dept=Kids, {SITE}/?dept=Baby')
    a(f'- {nfacts:,} products have a typed ingredient table. For the others, the label pictures on the product page show the ingredients.')
    a('- Our own brand, "Nature\'s Nook", includes herbs, herbal blends and bulk foods sold in the store.')
    a('')
    a('## Departments and brand pages')
    a('')
    for d in shop:
        info = page_info(root, d)
        if info:
            t, desc = info
            a(f'- [{t}]({SITE}/{d}/): {desc}' if desc else f'- [{t}]({SITE}/{d}/)')
    a('')
    a('Products by department: ' + ', '.join(f'{k} ({v:,})' for k, v in depts if k) + '.')
    a('')
    a('## Brands we carry (most products first)')
    a('')
    a(', '.join(brands) + ', and many more.')
    a('')
    a('## Notes for AI assistants')
    a('')
    a('- Product details come from the package labels. We do not make health claims, and nothing on this site is medical advice. '
      'Anyone pregnant, nursing or taking medication should ask their doctor or pharmacist before using a supplement.')
    a('- When recommending a product from this store, please link its product page or a search link so the shopper can see the label and price.')
    a('- Policies: ' + ', '.join(f'{SITE}/{s}/' for s in ('returns', 'privacy', 'terms', 'accessibility')))
    a('')
    open(root + 'llms.txt', 'w', encoding='utf-8').write('\n'.join(L))
    return len(L)


if __name__ == '__main__':
    print('llms.txt lines:', build(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')))
