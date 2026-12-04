# Pending work (updated 2026-12-04)

Start a new session with: "read PENDING.md and continue". Update this file every time you push.

## Staged: picture and/or facts table saved, NOT on the site yet (need the shelf-tag price)
Solaray, UPC (name):
- 76280043211 Lipotropic 1000 Plus with Betaine HCl and B-6, 100 capsules (picture + table)
- 76280042078 IP-6 Inositol Hexaphosphate, 120 capsules (picture + table)
- 76280041804 Vitamin E dry form with mixed tocopherols 268 mg, 50 capsules (picture + table)
- 76280041156 Food Carotene 7,500 mcg, 50 softgels (picture + table)
- 76280041217 Food Carotene 7,500 mcg, 200 softgels (picture + table)
- 76280039504 Eurocalm with Valerian, 60 vegcaps (picture + table)
- 76280037838 Saw Palmetto 160 mg, 120 softgels
- 76280037623 Pygeum 100 mg, 30 vegcaps; 76280037678 Saw Palmetto & Pygeum with Zinc, 60 vegcaps
- 76280037012 Milk Thistle 175 mg, 120 vegcaps; 76280037203 / 76280037210 Milk Thistle Phytosome 30 and 60; 76280037524 Nettle 300 mg, 60
- 76280036879 Maca 300 mg; 76280036589 Green Tea 250 mg, 30; 76280036596 Guggul & Red Yeast Rice; 76280036619 Hawthorn & CoQ10; 76280036640 Hawthorn 600 mg, 30
- 76280035001 Korean Ginseng 535 mg; 76280036008 / 76280036015 Ginkgo 60 mg (60/120); 76280036039 / 76280036046 Ginkgo + Gotu Kola 120 mg (30/60)
- Pictures only (no label/SFP yet): 76280033755 Dong Quai, 76280034004 Echinacea Angustifolia, 76280034073 Black Elderberry Lozenges, 76280034165 Fenugreek, 76280034202 Feverfew, 76280023008 Memory Blend SP-30 (also needs SFP image), 76280023305 Histamine Blend SP-33, 76280030181 Andrographis, 76280030204 Arabinogalactan, 76280030501 Devil's Claw with Bromelain, 76280030693 Asparagus, 76280030709 Astragalus, 76280030754 Bamboo, 76280030808 Artichoke, 76280030846 Gallbladder Support, 76280031003 Bilberry 42 mg 60, 76280031126 Bilberry 160 mg + Blueberry, 76280031577 Glucoreg, 76280031706 Black Cohosh 545 mg, 76280031737 Black Cohosh 80 mg, 76280033625 Cordyceps
- 2 gallon and 3 gallon blue plastic bottles with spout (smaller = 2 gal, larger = 3 gal): need price and ideally a store code; pictures not saved yet (Bottles & Supplies)
- photo_lib/w also holds pictures for hundreds of 733739... (NOW) UPCs that are not on the site; leave them unless asked

## Prices still needed for products without a table/picture
Solaray Yellow Dock 500 mg (76280017007), Avena Sativa 350 mg (76280014181), Red Root 420 mg (76280015003), Sarsaparilla 450 mg (76280015409), Garlic 500 mg 100 ct, American Ginseng, Eleuthero, Glucomannan, Green Tea, Mushroom Immune Complex, Muira Puama, Chlorella, Damiana, Echinacea Purpurea, Fennel, Fenugreek & Thyme, Catuaba, Flaxseed Oil, DHA, Black Currant Seed Oil, Borage, Evening Primrose, CranActin, Crandophilus, Peppermint Oil w/ Rosemary & Thyme, Beta Glucan x2, Hormone Blend SP-1

## Questions waiting for Tylan
- Confirm shelf prices: Food Carotene 500 mcg 100 ct ($13.43, 76280041101) and Food Carotene 7,500 mcg 100 ct ($27.62, 76280041200)
- Add capsule count to same-strength Solaray variant names? (offered, no answer)
- List the Solaray products still without pictures, grouped by type? (offered, no answer)
- Own-wording variant names awaiting OK: Bladderwrack, Devil's Claw, Butcher's Broom, Cascara

## Backlog
Larger YumEarth Vitamin C Pops picture; Country Prime snack sticks; Justin's 2-cup packs; Hume Fragrance Free; Bee Box Honey (4 products); stocking-stuffers replacement deodorant; Solaray Zinc Copper (76280471052); Wiley Wallaby ingredient list; Mill Creek spelling; Licorice 76280013702 serving size; Devil's Claw 525 mg facts label; Helimix variant text; Cinnamon Bark; Kefirlab vanilla; clearance items; Search Console / Bing re-fetch of /coupon/ and both sitemaps; mobile fit check of the "Stocking stuffers" nav item.

## Workflow reminders
- Add photos: `python3 tools/photo_lib.py UPC front file`; replaced pictures need a bump in data/photo_ver.json.
- Build in background (foreground limit 120 s): `rm -f /tmp/done; (python3 tools/rebuild.py >/tmp/rb.log 2>&1 && python3 tools/seo.py >/tmp/seo.log 2>&1; echo $? >/tmp/done) & sleep 100; cat /tmp/done`
- Commit with the Co-Authored-By and Claude-Session trailers, push `git push -q origin HEAD:main`, then check origin matches HEAD and the tree is clean.
