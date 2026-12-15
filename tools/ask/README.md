# Ask a question (AI)

Customers type a question ("What is ashwagandha used for?", "Can I take this while pregnant?").
The page finds the matching products in the catalog and sends the question plus their typed label tables
to a Google Apps Script, which asks Claude (Anthropic API, model `claude-haiku-5-5`) for a short answer grounded in those labels.
The feature is **dormant** (nothing shows on the site) until go-live.

## Files
- `ask.css`, `ask.js` - the front end that is already inside `index.html` (kept here as the readable source)
- `Code.gs` - the Apps Script that holds the API key, enforces the spending caps and calls the API
- `golive.py` - sets the endpoint and updates the privacy, cookie and terms pages in one step

## Safety and liability
- First use shows a "not doctors / not medical advice" notice the customer must check before asking; every answer repeats a short version.
- The model's instructions (`SYSTEM` in `Code.gs`) say: label facts only; for pregnancy, nursing, children, medications and conditions it quotes what the label says and sends them to their doctor or pharmacist, never "safe"; no treat/cure/prevent claims; label doses only; only recommend products we carry; 911 / Poison Control for emergencies.
- Questions and answers are not stored anywhere.

## Spending caps (Script Properties, all optional)
| Property | Default | Meaning |
|---|---|---|
| `VISITOR_DAY_USD` | 0.02 | max spend per visitor (browser) per day |
| `VISITOR_DAY_Q` | 15 | max questions per visitor per day |
| `SITE_DAY_USD` | 2 | max spend for the whole site per day |
| `SITE_MONTH_USD` | 30 | max spend for the whole site per month |
| `PRICE_IN` / `PRICE_OUT` | 0.10 / 0.50 | $ per million tokens (Claude Haiku 5.5) |

A question costs about $0.0005-0.001, so the per-visitor cap is really the 15-question limit. Each request reserves its worst-case cost before calling the API, so caps can't be overshot by parallel requests.
Burst limits: 4 questions a minute per visitor, 40 a minute for the site. The visitor code lives in the browser, so someone could clear it to get a new daily allowance; the site-wide day and month caps are the hard backstop.
Also set a monthly spend limit on the Anthropic account itself (console.anthropic.com > Settings > Limits) as a final safety net.

## Go-live checklist (owner steps 1-4, then Claude)
1. Create an account at console.anthropic.com, add billing, set a monthly spend limit (e.g. $30), and create an API key. Don't paste the key into chat or email.
2. script.google.com > New project, name it "NN Ask", paste all of `Code.gs`, save.
3. Project Settings > Script Properties > add `ANTHROPIC_API_KEY` = the key (and any caps you want different from the defaults).
4. Run `testSetup` once from the editor (authorize when asked; it should log an answer). Then Deploy > New deployment > Web app: Execute as **Me**, Who has access **Anyone**. Copy the URL (ends in `/exec`) and send it to Claude. Triggers > add `purgeOld`, time-driven, daily.
5. Claude runs `python3 tools/ask/golive.py <URL>`, tests a few questions on the site, then commits and pushes.

## Better answers
Answers are only as good as the typed label tables (`data/facts.json`). Products with no table are sent as "label not typed in yet", and the AI says to ask the store.
