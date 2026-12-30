# Nature's Nook website

Live at **naturesnook.co** via GitHub Pages (this repo's `main` branch, root folder).

## What's here
- `index.html` – the whole site (catalog data is embedded; rebuilt by `tools/rebuild.py`)
- `img/` – storefront and in-store photos
- `photo_lib/` – product photos, WebP only (no JPG masters, to stay under GitHub Pages' 1 GB limit): `w/` full-size (`UPC-front.webp`, `UPC-back.webp`, `UPC-facts.webp`), `t/` small copies for cards, `s/` tiny copies for the thumbnail strip. Add photos with `python3 tools/photo_lib.py UPC kind file` (it makes all three copies); `rebuild.py` attaches them and refreshes any missing small copies
- `data/products.json` – the product catalog (source of truth for prices, names, member deals, staff picks)
- `data/thumb_focus.json` – optional per-UPC card-thumbnail position for tall box pictures whose name sits high up (`{UPC: 0-1}`). Listed products get a wide 16:9 card crop starting that fraction down the picture, so the product name and subtitle show on the search card; everything else keeps the bottle default (square at .55). Delete the product's `t/UPC-front.webp` and run `rebuild.py` after changing it
- `data/photo_ver.json` – `{UPC: n}`; when a product's picture is REPLACED (same file name), set or bump its number so browsers fetch the new picture instead of the cached old one (adds `?v=n` to that product's photo links)
- `data/facts.json` – clean Supplement Facts / essential-oil Label Details tables, keyed by UPC. `rebuild.py` copies the on-site ones to `data/facts-site.json` (Dec 29 2026: no longer inside index.html, which halved the page); the page fetches it right after it loads (`window.nnFacts`, version in the `facts-src` tag) and re-runs the search / product view when it arrives. Code that needs facts must read `nnPhotos()._factsData` at call time, or wait with `nnFacts.then(fn)`. `window.nnPhotos()` is the single shared copy of photo-data: never JSON.parse photo-data again
- `tools/` – `rebuild.py` (rebuild index.html from data + photos), `photo_lib.py` (add product photos),
  `apply.py` (apply a batch of shelf-tag rows), `look.py` (look a UPC/name up on the site and in the register export)

## Catalog rules
- Use the package label name; price always from the shelf tag.
- Never double-add (dedupe by UPC); every variant is its own product.
- Everyday Savings: show the regular price crossed out (`msrp`). Member deals: only blue SaveNaturally tags.
- Monthly coupon specials (bring in / show at the register, not SaveNaturally): run `python3 tools/specials.py YYYY-MM-DD UPC[:dollars_off] ...` (clears last month's, sets the new ones, default $2 off, runs rebuild). Standard card: gold badge, front photo (`photo_lib/w/UPC-front.webp`, already on the site, so coupons never need new pictures), name, brand and size, was/now price. 4 to 8 items looks best. They show on the member coupon only, never on product cards.

**Coupon layout standard (Nov 2026):** the coupon is for everyone, member or not, so no "member" wording inside it (headline, footer, print, share text). Big "Specials this month" headline on top, one line under it ("$X off each item below. Bring this in or show us at the register. No membership needed."), then the product cards (photo, name, brand and size, was/now price) in one row on desktop and two across on phones. The "More savings for members" block (SaveNaturally deals, free signup, loyalty points, brands, See all member deals) sits below the coupon box, never inside it, and does not print. The standalone `coupon/` page must match this standard.

**Coupon photos always show the full bottle or box** (the full-size front picture in `photo_lib/w/`, never the cropped card thumbnail from `photo_lib/t/`), on the site coupon, the `coupon/` page and the share/post images.

**Updating the coupon updates everything that goes with it.** `tools/specials.py` now also runs `tools/coupon_page.py`, which rebuilds `coupon/index.html` (the shareable page, with its title, description, link-preview tags and expiry date), `img/coupon-share.jpg` (link preview) and `img/coupon-post.jpg` (social post image). It also makes `photo_lib/b/UPC.webp` (transparent bottle cutouts via `tools/banner_cutouts.py`). Since Dec 2026 the "This month" banner is hand-written (the stocking-stuffers page was removed Dec 29 2026 and now redirects home) and is no longer filled from the specials list; edit it directly in `index.html` when the message changes. Then check by hand: the "This month" banner in `index.html`, and the Search Console / Bing request to re-fetch /coupon/ if it changed a lot. Run `python3 tools/seo.py` only if the catalog itself changed.
- When Tylan says "remove" a product, delete it from `data/products.json` entirely (no notice, no hiding); the `notice` line below is only for when he says it is being discontinued but still on the shelf.
- Discontinued brands: set `notice` on the product in `data/products.json` (shown as a plain line under the price in the product view). Biochem has it (Nov 2026). Remove the product when it sells out.
- Cold items: `cold` in `data/products.json` (`fridge` or `freezer`) shows "Kept cold: you'll find this in the refrigerator" (or freezer) in the product view. Set it on new refrigerated/frozen products.
- Shelf tags that say "Western" / "Western Botanicals" are the same products as Best Botanicals bags (same company). Match them to the Best Botanicals listing and use the tag price.
- Never add manufacturer/brand coupons. Yellow staff-pick tags go in `fav`.
- The register (Catapult) inventory export is private and is **not** stored in this public repo.

## Open items
`PENDING.md` lists products waiting for shelf-tag prices, open questions and the backlog. Read it at the start of a session and update it with every push.

## Update workflow
Edit `data/*.json` or add photos, run `python3 tools/rebuild.py`, commit, push. Pages redeploys in ~1 minute.

## Important
index.html must keep its first lines (`<!doctype html>`, `<meta charset="utf-8">`, `<meta name="viewport" ...>`). Without them phones show the desktop layout zoomed out.

The site is light-only: keep `<html lang="en" data-theme="light">` and `<meta name="color-scheme" content="light">`. Removing them lets phones in dark mode turn the text light on the light background (unreadable).

- "Goes with this" lists: `data/together.json` (`{UPC: {t: heading, u: [UPCs]}}`, hand-maintained) shows on the product view (left column under the pictures) and on `/p/` pages. Rebuild and run `seo.py` after changing it.

## Policies, claims and accessibility (added November 2026)
- Policy pages live in `returns/`, `privacy/`, `cookies/`, `terms/`, `accessibility/` (plain HTML, linked from the footer). Update the "Last updated" date when one changes.
- The privacy and cookie pages say the site has **no forms, no analytics, no cookies and no trackers**. Before adding any of those (pickup ordering, sign-up form, analytics, embeds), update those pages first and add consent wording to the form. Pickup ordering is built but dormant: see `tools/pickup/README.md`; `tools/pickup/golive.py <Apps Script URL>` switches it on and updates the privacy, cookie and terms pages together.
- Return policy: 30 days with receipt for a refund; store credit without a receipt, within 30 days.
- No health claims in our own words: never tie a product to a disease or to replacing a medicine (search notes, section labels, banners). Label wording copied from the package is fine. Keep the FDA disclaimer in the footer and product view.
- Reviews must be real Google reviews quoted as written, labeled as a selection.
- Accessibility: keep text contrast at 4.5:1 or better (`--pine` is `#1d7542` for this reason), keep alt text, visible focus outlines, the skip link, the dialog focus trap and the slideshow Pause buttons.

## Product photo standard (added November 2026)
- Each product has two photos: **front** = the full-body product picture, and **facts** = the full-body side/back picture with the clean Supplement Facts panel (never crop the facts picture down to just the panel).
- **Every product with photos also gets its clean Supplement Facts table in `data/facts.json`** (typed from the label, easy to read), never just the facts photo. All the photos (front, back, side panels) stay in the picture gallery. Where print is too small or smudged to read with confidence (e.g. probiotic strain codes), leave that detail out and say "printed on the label photos" rather than guess.
- Only use the good product pictures the owner uploads for this. **Never crop pictures out of shelf/tag photos** used to add or update products; add the product data from the tag and leave the photo empty until good pictures arrive.
- Each picture is its own product on its own: no edges of neighboring containers.
- **Never cut products out of the background** (no flood-fill/GrabCut/transparent cutouts): it took bites out of glass, clear bottles, white caps and label edges (Dec 11 2026). Clean every uploaded photo with `tools/clean_photo.py` (`panels(src, prefix)`; `single=True` for one item, `halves='v'/'h'` for two touching panels, `rows=True` for stacked panels). It only brightens the backdrop to white and crops, so the product is always whole. A gray backdrop (darker than 235) is NOT brightened (that washed white sprayers, caps and labels into the background, Dec 11 2026): it is cropped, then only the backdrop is turned white by `gray_to_white` (a strict fill from the picture edge that only takes pixels within 10 of the gray and cannot cross any visible edge in the photo, so it stops at the product outline and never reaches white caps, sprayers, clear bottles or shaded labels). A second fill follows gradual backdrop shading but is dropped automatically if it reaches anything brighter than the backdrop (label paper). `clear_shadow` then whitens only colourless gray below the lowest sharp edge in each column (the shadow under the container). Use `strict=True` for containers almost the colour of the backdrop (translucent gallon jugs such as Sal Suds). Products whose contents are close to the backdrop colour (e.g. cream Alfredo jars) can get cut too narrow by the panel split: check each panel shows the whole container and split by the gaps between items by hand if not. Still check the contact sheet. Look at a contact sheet of the results before pushing.

## SEO (added November 2026)
- `tools/seo.py` builds the Rexburg department pages (six departments plus protein-powder and electrolytes pages, which are product-filtered by regex in PAGES), `sitemap.xml` and `robots.txt`. Run it after `rebuild.py` whenever the catalog changes, then commit the generated folders.
- `index.html` carries HealthFoodStore JSON-LD (address, phone, hours, map). If hours, phone or address change, update the JSON-LD, the hours table, and `tools/seo.py` together.
- Never add aggregateRating/review markup unless it comes from real Google reviews.
- Department pages describe what we carry only (brands, product names). No health claims; `seo.py` skips disease-implying product names in sample lists.
- `?dept=` and `?q=` links open the product search pre-filtered.
- Kids: the **Kids** chip (`?dept=Kids`) and the search words "kids"/"children" use `KIDRX`/`KIDEX` in `index.html`; `tools/seo.py` mirrors them in `is_kid()` and builds `kids-products-rexburg`, `kids-vitamins-rexburg`, `kids-herbs-homeopathics-rexburg`, `kids-toothpaste-baby-care-rexburg`. Keep the two regexes in step. Baby: the **Baby** chip (`?dept=Baby`) and the search words "baby"/"babies"/"infant"/"newborn" use `BABYRX` in `index.html`, mirrored by `BABYRX`/`is_baby()` in `tools/seo.py`, which builds `baby-products-rexburg`. New kids products are picked up automatically; rerun `seo.py` after catalog changes.
- Product pages (Nov 30 2026): `tools/product_pages.py` (called by `seo.py`) builds `/p/<slug>-<upc>/` for every product with a front photo, except Homeopathic and names matching `SKIP`; 19 MB. It writes `sitemap-products.xml` (listed in robots.txt next to `sitemap.xml`). Pages show label name, brand, size, shelf price, photos, the clean facts table and the store info; Product JSON-LD has offers with the shelf price in USD (Dec 30 2026, Tylan's choice, to clear the Search Console "either offers, review, or aggregateRating" error), but no availability and no rating. Prices must stay current: run `seo.py` after every price change so the /p/ pages match the shelf tags. Submit both sitemaps in Search Console.

## Product groups (Dec 2026)
- Search cards combine products with the same brand + same name into one card (price range, "8 scents · 4 sizes"); the product view shows option buttons that switch picture, price, barcode and facts. Logic is the `window.nnGroup` helper script right after the catalog-data block in `index.html` (not rebuilt by `rebuild.py`, so it stays).
- Soaps with several scents and several sizes get one card per scent (Tylan's choice). Keep product names identical across sizes/scents so they group; give a product a different name if it should stay separate.
- Hand-set fixes live at the top of that helper: `ALIAS` (an older label name grouped with the current one, e.g. Dr. Bronner's "18-in-1 Hemp Pure-Castile Soap" = "18-in-1 Pure-Castile Magic Soap"; the card shows the current name) and `BYKIND` (split one name into separate cards by the first part of the variant, e.g. Cobram Estate olive oil Classic vs Select). `BYFORM` splits by package type (the part of the form before " · "), e.g. Superieur Electrolytes packet boxes vs tubs (Dec 30 2026). Add to these when Tylan says two things should or shouldn't be together.

## Store questions: search deeply (Dec 14 2026)
When Tylan asks "do we have X" or "is X in anything", never answer from product names and `data/facts.json` alone: about 3,100 of ~5,400 products have no typed label. Also list every likely product without a facts table (by category: gut, stomach, brain, eye, anti-aging, etc.), look up each one's real label online, and only then answer. Say which ones could not be confirmed. Missed products lose customers (a carnosine search missed Solaray GutShield and Barlean's Intestinal Repair).

## Ask a question (AI, Dec 15 2026)
- Built and **dormant** until go-live: `tools/ask/` (README has the owner steps). Front end is inside `index.html` (`window.NN_ASK`, `nnAskHook`, `#pd-ask`, `.ak-*` CSS); `window.nnCat` exposes the catalog to it. Backend `tools/ask/Code.gs` (Apps Script) holds the Anthropic key in Script Properties, never in the repo.
- `python3 tools/ask/golive.py <Apps Script /exec URL>` sets the endpoint and updates privacy, cookie and terms pages together.
- Caps: per visitor 15 questions / $0.02 a day, site $2 a day / $30 a month (Script Properties). Questions are not stored.
- The model's rules (`SYSTEM` in Code.gs) follow the no-health-claims rule: label facts only, pregnancy/meds questions get the label's own warning plus "ask your doctor or pharmacist", never "safe".


## Brand searches (Dec 16 2026)
Searching a brand name (e.g. "solaray", "dr bronners", "garden of life") shows only that brand's products, plus other products whose own name contains that brand phrase. A brand's first word ("now", "nordic") does the same when no other product name uses that word; otherwise those brands just come first. Code: the "Brand searches" block in `render()` in `index.html` (not touched by `rebuild.py`).

## Bottles with tops that fit (Dec 17 2026)
`data/fits.json` `{bottleUPC: [attachmentUPC]}` lists the lids, droppers, pumps and sprayers to show on each bottle. `python3 tools/fit_views.py [UPC]` puts each attachment on the bottle (from the owner's transparent renders in `photo_lib/layers/UPC.webp`, nothing cut out) and writes `photo_lib/w|t|s/BOTTLE-fit-ATT.webp`; `rebuild.py` adds them to the picture row under the main picture with a "Shown with: <attachment> $price" line. New bottle or attachment: save its transparent render to `photo_lib/layers/`, add it to `fits.json`, run `fit_views.py`, rebuild, and check the pictures.


## AI search visibility (Dec 28 2026)
- `llms.txt` (site root) is a plain-English guide for AI assistants (store facts, how to find products, departments, brands). It is rebuilt by `tools/llms_txt.py`, which `tools/seo.py` runs at the end. Store facts in it must match the JSON-LD and hours table; no health claims.
- `robots.txt` (written by `seo.py`) allows everyone and also names the AI search crawlers (OAI-SearchBot, ChatGPT-User, Claude-SearchBot, PerplexityBot, bingbot...) so it is explicit they are welcome.
- IndexNow: `.github/workflows/indexnow.yml` runs on GitHub after every push to main, waits for Pages to publish, and sends the changed pages to Bing/IndexNow (ChatGPT search and Copilot use Bing's index). The key file `2e60fa2eede6bc871eed102b36e3459c.txt` at the root must stay. To resubmit every page: Actions tab > IndexNow > Run workflow > "Submit every page". IndexNow can't be reached from the Claude workspace, which is why it runs on GitHub.
- Bing Webmaster Tools: the AI Performance report there shows citations in Copilot/Bing AI answers (not ChatGPT). Google Search Console has no ChatGPT data. The site has no analytics, so ChatGPT visits (utm_source=chatgpt.com) are not counted unless cookie-free analytics is added (update privacy/cookie pages first).
- FAQ page `/faq/` is built by `tools/faq_page.py` (edit the QA list there, run it; FAQPage JSON-LD is generated from the same text). Only owner-confirmed facts, no health claims. Linked from the index footer, the `seo.py` page footers, `sitemap.xml` and `llms.txt`.
- Review sign: `img/review-qr.svg` is a QR code for https://naturesnook.co/review/ (the review page links to the Google review form). Never offer anything in exchange for a review (Google policy).
- Visit counter (Dec 29 2026): Cloudflare Web Analytics, cookie-free, in Tylan's Cloudflare account (tylan@uppervalleypm.com) > Web analytics > naturesnook.co. `tools/beacon.py` adds the snippet to every HTML page (before `</body>`, or at the end of index.html, which has no `</body>`); `seo.py`, `faq_page.py`, `wellness_page.py` and `coupon_page.py` call it after writing pages. New page generators must call `beacon.add(path)` too. The privacy and cookie pages describe it; keep them in step if anything else is added.
- Wellness page `/marys-wellness-center-rexburg/` is built by `tools/wellness_page.py` (services, prices, FAQ, HealthAndBeautyBusiness + FAQPage JSON-LD). Prices must match the Wellness section in `index.html` (which links to the page). No health claims about foot baths or red light therapy.
- Brand pages added Dec 29 2026: `nordic-naturals-rexburg`, `dr-bronners-rexburg` (PAGES in `seo.py`).
- Old WordPress addresses (`/about-us/`, `/contact-us/`, `/menu/...`, `/featured-products/`) still linked by Google: `tools/old_redirects.py` writes tiny instant-redirect pages for them (noindex). Add new ones when Search Console lists more 404s. Search Console lives under the Google account tylan@uppervalleypm.com (authuser=1 in the Claude browser), domain property naturesnook.co; both sitemaps submitted Dec 29 2026 (sitemap-products.xml had never been submitted, so only 45 pages were indexed).
