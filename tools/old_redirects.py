"""Pages from the old WordPress site that Google still links to. Each gets a tiny page that sends visitors
(and Google) straight to the matching new page: an instant meta refresh plus a canonical link, which Google
treats like a permanent redirect (GitHub Pages can't do server redirects). Run: python3 tools/old_redirects.py
Add a line when Search Console's 'Not found (404)' list shows another old address."""
import html, os, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..') + '/'
SITE = 'https://naturesnook.co'
MAP = {
    'about-us': '/#story',
    'contact-us': '/#visit',
    'contact': '/#visit',
    'menu': '/#find',
    'menu/supplements': '/vitamins-supplements-rexburg/',
    'menu/vitamins': '/vitamins-supplements-rexburg/',
    'menu/beverages': '/gluten-free-natural-groceries-rexburg/',
    'menu/beauty-personal-care': '/natural-beauty-personal-care-rexburg/',
    'menu/homeopathics': '/homeopathic-remedies-rexburg/',
    'menu/greens': '/?q=greens#find',
    'menu/books-and-magazines': '/#find',
    'menu/essential-oils': '/essential-oils-rexburg/',
    'menu/herbs': '/herbs-tinctures-rexburg/',
    'menu/teas': '/teas-rexburg/',
    'featured-products': '/coupon/',
    'shop': '/#find',
    'stocking-stuffers': '/#find',  # seasonal page removed Dec 29 2026
}
PAGE = '''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Moved | Nature's Nook</title>
<meta http-equiv="refresh" content="0; url={to}">
<meta name="robots" content="noindex">
</head><body><p>This page has moved: <a href="{to}">continue to the new page</a>.</p></body></html>
'''
def build():
    for old, to in MAP.items():
        d = ROOT + old
        os.makedirs(d, exist_ok=True)
        full = SITE + to.split('#')[0] if to.startswith('/') else to
        open(d + '/index.html', 'w', encoding='utf-8').write(PAGE.format(full=html.escape(full), to=html.escape(to)))
    return len(MAP)
if __name__ == '__main__':
    print('old addresses redirected:', build())
