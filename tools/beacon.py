"""Add the cookie-free visit counter (Cloudflare Web Analytics) to every page of the site.

It sets no cookies and stores nothing in the browser; the privacy and cookie pages describe it.
Run by seo.py, faq_page.py, coupon_page.py and stocking_stuffers.py after they write pages, and safe to run any time:
    python3 tools/beacon.py
The counter's dashboard is in the Cloudflare account (Web Analytics > naturesnook.co).
"""
import os, sys

TOKEN = '7f56415f44e54451a5ecf466939a1519'
SNIP = ("<!-- Cloudflare Web Analytics (cookie-free visit counter) --><script defer src='https://static.cloudflareinsights.com/beacon.min.js' "
        "data-cf-beacon='{\"token\": \"" + TOKEN + "\"}'></script><!-- End Cloudflare Web Analytics -->")
SKIP_DIRS = {'tools', 'photo_lib', 'img', 'data', 'fonts', '.git', '.github', 'node_modules'}


def add(path):
    s = open(path, encoding='utf-8').read()
    if 'cloudflareinsights.com/beacon' in s:
        return False
    i = s.rfind('</body>')
    if i < 0:  # index.html ends without </body> (allowed in HTML): add at the very end
        i = len(s.rstrip('\n')); s = s[:i] + '\n'
    open(path, 'w', encoding='utf-8').write(s[:i] + SNIP + '\n' + s[i:])
    return True


def inject_all(root):
    root = os.path.abspath(root)
    n = 0
    for d, dirs, files in os.walk(root):
        rel = os.path.relpath(d, root)
        if rel != '.' and rel.split(os.sep)[0] in SKIP_DIRS:
            dirs[:] = []
            continue
        for f in files:
            if f.endswith('.html') and add(os.path.join(d, f)):
                n += 1
    return n


if __name__ == '__main__':
    root = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
    print('visit counter added to', inject_all(root), 'pages')
