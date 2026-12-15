"""Turn "Ask a question" on.  Usage:  python3 tools/ask/golive.py https://script.google.com/macros/s/.../exec
Sets the endpoint in index.html and updates the privacy, cookie and terms pages to match.
Run it only after the Apps Script web app is deployed and testSetup() logged a real answer.
Then test on the site, commit and push (policy pages and the feature go out together)."""
import sys, re, datetime, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + '/'
url = sys.argv[1] if len(sys.argv) > 1 else ''
assert re.match(r'^https://script\.google\.com/macros/s/[\w-]+/exec$', url), 'pass the full Apps Script web app URL (ends in /exec)'
today = datetime.date.today().strftime('%B %-d, %Y')

def edit(path, pairs):
    s = open(ROOT + path, encoding='utf-8').read()
    for old, new in pairs:
        assert old in s, f'{path}: text not found: {old[:60]}'
        s = s.replace(old, new, 1)
    s = re.sub(r'Last updated [A-Z][a-z]+ \d+, \d{4}', 'Last updated ' + today, s, count=1)
    open(ROOT + path, 'w', encoding='utf-8').write(s)

edit('index.html', [('window.NN_ASK={endpoint:""', f'window.NN_ASK={{endpoint:"{url}"')])

edit('privacy/index.html', [
 ("<li>We do not use analytics, advertising trackers or cookies.</li>",
  "<li>If you use &ldquo;Ask a question&rdquo;, your question is sent to an AI service to write the answer. We don&rsquo;t save questions or answers.</li>\n<li>We do not use analytics, advertising trackers or cookies.</li>"),
 ("<p>The search box filters the product list",
  """<h3>Ask a question</h3>
<p>If you use &ldquo;Ask a question&rdquo;, your browser sends what you type, together with the product names and label details shown on this site, to a Google Apps Script that belongs to Nature's Nook. It passes them to Anthropic, the company that makes the Claude AI, which writes the answer. Anthropic processes them under its own <a href="https://www.anthropic.com/legal/privacy">privacy policy</a> and commercial terms, and does not use them to train its AI. We do not save your questions or the answers. We only keep a count of how many questions a browser has asked today (tied to a random code, not to you), to keep the service fair and affordable, and we delete those counts the next day. Please don't type names, phone numbers or other personal details into a question.</p>
<p>The search box filters the product list"""),
])

edit('cookies/index.html', [
 ("<p>One thing. If you close the announcement banner",
  "<p>Two small things, neither of which tracks you.</p>\n<p>If you close the announcement banner"),
 ("<p>The pickup order form does not use cookies or browser storage.",
  """<p>If you use &ldquo;Ask a question&rdquo;, the site saves a note named <code>nnAsk</code> in local storage. It holds a random code and the fact that you read the &ldquo;not medical advice&rdquo; notice. The code lets us limit how many questions one browser can ask each day; it is not linked to your name or anything else about you. Clearing this site's data removes it.</p>
<p>The pickup order form does not use cookies or browser storage."""),
 ("<p>If you click a link to Google Maps",
  "<p>When you ask a question, your browser sends it to Google (Google Apps Script), which passes it to Anthropic to write the answer. Nothing is saved. See the <a href=\"/privacy/\">privacy policy</a>.</p>\n<p>If you click a link to Google Maps"),
])

edit('terms/index.html', [
 ("<li>Statements about dietary supplements on this site have not been evaluated",
  "<li><strong>Ask a question</strong> gives answers written by an AI (Claude, by Anthropic) from the product labels on this site. They are general information, not medical advice, and can be wrong or out of date. Don't use them in place of advice from your doctor or pharmacist, and always follow the label on the product itself. In an emergency, call 911 or Poison Control at 1-800-222-1222.</li>\n<li>Statements about dietary supplements on this site have not been evaluated"),
])
print('Ask a question is ON. Next: test on the site, commit, push.')
