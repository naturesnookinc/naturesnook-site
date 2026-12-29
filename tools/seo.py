"""Build the Rexburg department pages, sitemap.xml and robots.txt.
Usage: python3 tools/seo.py   (run after rebuild.py whenever the catalog changes)
Pages describe what the store carries (brands and product names from data/products.json).
No health claims: nothing here says what a product does."""
import json, os, collections, html, datetime, re
SKIP = re.compile(r'parasit|paracide|bronch|blood sugar|thyroid|adrenal rx|diabet|cancer|arthrit|inflamm|\bpain\b|\bcold\b|\bflu\b|anxiety|depress|\bcure|detox|cleanse|cramp|immun|acne|arth|allerg|candida|prostate|menopaus|cholest|hypertens|blood pressure|migrain|ulcer|ibs\\b|eczema|psoria|gout|nerve pain|adhd|autis|uti\\b|sinus', re.I)  # keep disease-implying names out of the sample lists

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
SITE = 'https://naturesnook.co'
P = json.load(open(ROOT + 'data/products.json'))
TODAY = datetime.date.today().isoformat()
e = html.escape

PAGES = [
 dict(slug='vitamins-supplements-rexburg', dept='Vitamins & Supplements', q='', short='Vitamins & Supplements',
      title="Vitamins & Supplements in Rexburg, Idaho | Nature's Nook",
      desc="Shop vitamins and supplements in Rexburg, Idaho at Nature's Nook: Solaray, NOW Foods, Natural Factors, Garden of Life, Nature's Way, Terry Naturally and our own line.",
      h1='Vitamins & supplements in Rexburg',
      intro="Nature's Nook is a local health food store at 160 E Valley River Dr #2 in Rexburg, Idaho. We carry a wide selection of vitamins, minerals, herbs, probiotics, protein and specialty supplements from well-known brands, plus our own Nature's Nook line made in glass bottles.",
      more="Stop in and our staff can point you to what we carry, or search the full online list to see if we have a brand or product on the shelf. Stock changes, so call ahead if you are making a special trip.",
      fda=True),
 dict(slug='herbs-tinctures-rexburg', dept='Herbs & Tinctures', q='', short='Herbs & Tinctures',
      title="Herbs & Tinctures in Rexburg, Idaho | Nature's Nook",
      desc="Herbs, liquid extracts, capsules and powders in Rexburg, Idaho. Nature's Nook carries Herb Pharm, Starwest Botanicals, Frontier Co-op and our own label herbs.",
      h1='Herbs & tinctures in Rexburg',
      intro="Nature's Nook carries single herbs and herbal blends in liquid extract, capsule and powder form, including our own Nature's Nook line, packaged in glass bottles and sealed for your protection.",
      more="Ask our staff about a specific herb, or search the online list by name to see if it is on the shelf.",
      fda=True),
 dict(slug='essential-oils-rexburg', dept='Essential Oils', q='', short='Essential Oils',
      title="Essential Oils in Rexburg, Idaho | Nature's Nook",
      desc="Essential oils, diffusers and carrier oils in Rexburg, Idaho. Nature's Nook carries NOW Essential Oils, Pranarôm, Garden Essence and our own label oils.",
      h1='Essential oils in Rexburg',
      intro="Nature's Nook stocks single essential oils and blends, carrier oils and diffusers from several brands, including our own Nature's Nook oils.",
      more="Come in to smell the oils in person, or search the online list for a favorite scent or brand.",
      fda=True),
 dict(slug='gluten-free-natural-groceries-rexburg', dept='Grocery', q='', short='Gluten-Free & Natural Groceries',
      title="Gluten-Free & Natural Groceries in Rexburg, Idaho | Nature's Nook",
      desc="Gluten-free breads, baking supplies, snacks and natural pantry staples in Rexburg, Idaho. Bulk herbs, flours, sweeteners and more at Nature's Nook.",
      h1='Gluten-free & natural groceries in Rexburg',
      intro="Besides vitamins and herbs, Nature's Nook is a natural grocer. Our gluten-free section has breads, baking supplies, snacks and meals, and our shelves carry grains and flours, natural sweeteners, nuts and dried fruit, spices, bulk herbs and healthy snacks. We also fill your jugs with distilled water made in the store.",
      more="Always read the package for ingredients and allergens before you buy. If a product you want isn't on the shelf, ask and we'll do our best to order it.",
      fda=False),
 dict(slug='teas-rexburg', dept='Teas', q='', short='Teas',
      title="Herbal Teas in Rexburg, Idaho | Nature's Nook",
      desc="Loose-leaf and bagged teas in Rexburg, Idaho: Traditional Medicinals, Buddha Teas, Triple Leaf, Celestial Seasonings and more at Nature's Nook.",
      h1='Herbal & specialty teas in Rexburg',
      intro="Nature's Nook carries bagged herbal teas, herbal blends and specialty teas from several brands, along with bulk herbs for making your own.",
      more="Ask our staff what we have in stock, or search the online list by brand or tea name.",
      fda=True),
 dict(slug='natural-beauty-personal-care-rexburg', dept='Beauty & Personal Care', q='', short='Beauty & Personal Care',
      title="Natural Beauty & Personal Care in Rexburg, Idaho | Nature's Nook",
      desc="Natural soaps, lotions, hair care, lip balm and body care in Rexburg, Idaho. Dr. Bronner's, Burt's Bees, NOW Solutions and more at Nature's Nook.",
      h1='Natural beauty & personal care in Rexburg',
      intro="Nature's Nook carries cleaner skin care, hair care, soaps, lotions, lip care and everyday personal care products from brands like Dr. Bronner's, Burt's Bees, NOW Solutions and Heritage Store.",
      more="Search the online list for a brand or product, or stop in to see what is on the shelf.",
      fda=False),
 dict(slug='protein-powder-rexburg', dept=('protein|whey|collagen|bone broth', ('Vitamins & Supplements','Grocery')), q='Protein', short='Protein & Protein Powder',
      title="Protein Powder & Protein Products in Rexburg, Idaho | Nature's Nook",
      desc="Protein powder in Rexburg, Idaho: plant-based, whey, collagen and bone broth protein, bars and shakes from Garden of Life, Ancient Nutrition, NOW Sports, Sunwarrior and more at Nature's Nook.",
      h1='Protein powder & protein products in Rexburg',
      intro="Nature's Nook carries protein powders, collagen and bone broth protein, ready-to-drink shakes and protein bars. Plant-based, whey and egg-white options come from brands like Garden of Life, Ancient Nutrition, NOW Sports, Sunwarrior, Biochem, Natural Factors and Nature's Plus.",
      more="Ingredients and allergens differ by flavor and size, so read the package before you buy. Ask our staff what is on the shelf today, or search the online list by brand or flavor.",
      fda=True),
 dict(slug='electrolytes-rexburg', dept=('electrolyte|re-lyte|zerolyte|hydro[ -]?(pak|fuel|magnesium)|rapid hydration|coconut water|super fruit water', ('Vitamins & Supplements','Grocery')), q='Electrolyte', short='Electrolyte Drink Mixes',
      title="Electrolyte Drink Mixes in Rexburg, Idaho | Nature's Nook",
      desc="Electrolyte powders, stick packs and drink mixes in Rexburg, Idaho: Re-Lyte, Trace Minerals, Zhou, Ancient Nutrition, Superieur and coconut water at Nature's Nook.",
      h1='Electrolyte drink mixes in Rexburg',
      intro="Nature's Nook carries electrolyte powders, stick packs and drink mixes in many flavors, including Redmond Re-Lyte, Trace Minerals, Zhou, Ancient Nutrition, Superieur and KAL, plus coconut waters and fruit waters in the cooler.",
      more="Flavors and sizes change, so ask our staff what is on the shelf, or search the online list by brand or flavor.",
      fda=True),
 dict(slug='re-lyte-rexburg', mode='brand', dept=('re-lyte', ('Vitamins & Supplements',)), q='Re-Lyte', show_variants=True, short='Redmond Re-Lyte', name='Redmond Re-Lyte',
      title="Redmond Re-Lyte Electrolyte Drink Mix in Rexburg, Idaho | Nature's Nook", fda=True),
 dict(slug='ancient-nutrition-rexburg', mode='brand', dept='brand:Ancient Nutrition', q='Ancient Nutrition', short='Ancient Nutrition', name='Ancient Nutrition',
      title="Ancient Nutrition in Rexburg, Idaho | Nature's Nook", fda=True),
 dict(slug='terry-naturally-rexburg', mode='brand', dept='brand:Terry Naturally', q='Terry Naturally', short='Terry Naturally', name='Terry Naturally',
      title="Terry Naturally Supplements in Rexburg, Idaho | Nature's Nook", fda=True),
 dict(slug='natural-factors-rexburg', mode='brand', dept='brand:Natural Factors', q='Natural Factors', short='Natural Factors', name='Natural Factors',
      title="Natural Factors Supplements in Rexburg, Idaho | Nature's Nook", fda=True),
 dict(slug='trace-minerals-rexburg', mode='brand', dept='brand:Trace Minerals', q='Trace Minerals', short='Trace Minerals', name='Trace Minerals',
      title="Trace Minerals Research Products in Rexburg, Idaho | Nature's Nook", fda=True),
 dict(slug='nordic-naturals-rexburg', mode='brand', dept='brand:Nordic Naturals', q='Nordic Naturals', short='Nordic Naturals', name='Nordic Naturals',
      title="Nordic Naturals Fish Oil & Omega-3s in Rexburg, Idaho | Nature's Nook", fda=True),
 dict(slug='dr-bronners-rexburg', mode='brand', dept="brand:Dr. Bronner's", q="Dr. Bronner's", short="Dr. Bronner's", name="Dr. Bronner's",
      title="Dr. Bronner's Soap in Rexburg, Idaho | Nature's Nook", fda=False),
 dict(slug='creatine-rexburg', dept=('creatine', ('Vitamins & Supplements',)), q='Creatine', short='Creatine',
      title="Creatine in Rexburg, Idaho | Nature's Nook",
      desc="Creatine monohydrate powders, capsules and stick packs in Rexburg, Idaho: Truspan, Zhou, FitAid, Sunwarrior, NOW Sports, Solaray and more at Nature's Nook.",
      h1='Creatine in Rexburg',
      intro="Nature's Nook carries creatine in powder, capsule and stick-pack form from brands like Truspan, Zhou, FitAid, Sunwarrior, NOW Sports, Solaray, MTN OPS and Trace Minerals.",
      more="Sizes and flavors change, so ask our staff what is on the shelf, or search the online list by brand.",
      fda=True),
 dict(slug='collagen-rexburg', dept=('collagen', ('Vitamins & Supplements','Grocery','Beauty & Personal Care')), q='Collagen', short='Collagen',
      title="Collagen Powder & Collagen Supplements in Rexburg, Idaho | Nature's Nook",
      desc="Collagen peptides, multi-collagen powders, creamers and capsules in Rexburg, Idaho: Ancient Nutrition, Garden of Life, Natural Factors, NeoCell, Sunwarrior and more at Nature's Nook.",
      h1='Collagen in Rexburg',
      intro="Nature's Nook carries collagen peptides and multi-collagen products as powders, creamers and capsules from Ancient Nutrition, Garden of Life, Natural Factors, NeoCell, Nature's Plus, Solaray, Sunwarrior and others.",
      more="Sources and ingredients differ from one product to the next, so read the package before you buy. Ask our staff what is in stock, or search the online list.",
      fda=True),
 dict(slug='mct-oil-rexburg', dept=(r'\bMCT\b', ('Vitamins & Supplements','Grocery')), q='MCT', short='MCT Oil',
      title="MCT Oil in Rexburg, Idaho | Nature's Nook",
      desc="MCT oil, MCT powder and MCT softgels in Rexburg, Idaho: NOW Sports, Nature's Way, Garden of Life and Barlean's at Nature's Nook.",
      h1='MCT Oil in Rexburg',
      intro="Nature's Nook carries MCT oil in liquid, powder and softgel form, unflavored and flavored, from NOW Sports, Nature's Way, Garden of Life and Barlean's. Sizes run from 16 to 32 fl oz bottles.",
      more="Sizes and flavors change, so ask our staff what is on the shelf, or search the online list for MCT.",
      fda=True),
 dict(slug='probiotics-rexburg', dept=('probiotic|acidophilus|lactobac|multidophilus|kefir', ('Vitamins & Supplements','Grocery')), q='Probiotic', short='Probiotics',
      title="Probiotics in Rexburg, Idaho | Nature's Nook",
      desc="Probiotic capsules, powders, kefir and fermented foods in Rexburg, Idaho: Garden of Life, Solaray, Nature's Way, Natural Factors, NOW Foods, Enzymedica and more at Nature's Nook.",
      h1='Probiotics in Rexburg',
      intro="Nature's Nook carries probiotic capsules and powders, refrigerated and shelf-stable, along with kefir starters and fermented foods. Brands include Garden of Life, Solaray, Nature's Way, Natural Factors, NOW Foods, Enzymedica and Nature's Plus.",
      more="Some probiotics are kept in the refrigerator, so ask our staff where to find a specific one, or search the online list by brand.",
      fda=True),
 dict(slug='kids-products-rexburg', dept=('KIDS', None), href='/?dept=Kids#find', short='Kids & Baby Products',
      title="Kids & Baby Products in Rexburg, Idaho | Nature's Nook",
      desc="Children's vitamins, chewables and gummies, kids probiotics, kids toothpaste, herbs for kids and baby care in Rexburg, Idaho at Nature's Nook.",
      h1="Kids & baby products in Rexburg",
      intro="Nature's Nook carries a shelf of products made for children: chewable and gummy vitamins, kids probiotics, children's herbal formulas, kids toothpaste and toothbrushes, and baby care. Brands include Garden of Life, Nature's Way, Nature's Plus, Solaray, Nordic Naturals, Natural Factors, Spry, Burt's Bees and our own Nature's Nook kids' line.",
      more="Always read the package for age ranges, ingredients and allergens, and talk with your child's health care provider about what is right for them. Ask our staff what is on the shelf today, or open the Kids department in the online list.",
      fda=True),
 dict(slug='baby-products-rexburg', dept=('BABY', None), href='/?dept=Baby#find', short='Baby Products',
      title="Baby Products in Rexburg, Idaho | Nature's Nook",
      desc="Baby lotion, bubble bath, castile soap, baby toothbrushes, baby probiotic drops and diaper cream in Rexburg, Idaho at Nature's Nook.",
      h1="Baby products in Rexburg",
      intro="Nature's Nook carries a small shelf of products made for babies: gentle lotion and bubble bath, unscented baby castile soap, baby toothbrushes, baby probiotic drops and powders, diaper cream and teething products. Brands include Burt's Bees, Dr. Bronner's, Mommy's Bliss, Nordic Naturals, SoFresh, Boiron and Hyland's.",
      more="Always read the package for age ranges, ingredients and allergens, and talk with your baby's health care provider about what is right for them. Ask our staff what is on the shelf today, or open the Baby department in the online list.",
      fda=True),
 dict(slug='kids-vitamins-rexburg', dept=('KIDS', ('Vitamins & Supplements',)), href='/?q=Kids%20vitamins#find', short="Kids' Vitamins & Chewables",
      title="Kids' Vitamins, Gummies & Chewables in Rexburg, Idaho | Nature's Nook",
      desc="Children's multivitamins, gummies, chewables and kids probiotics in Rexburg, Idaho: Garden of Life, Nature's Way, Nature's Plus, Solaray, Nordic Naturals, SmartyPants and more at Nature's Nook.",
      h1="Kids' vitamins, gummies & chewables in Rexburg",
      intro="Nature's Nook carries children's multivitamins as gummies, chewables and liquids, plus kids probiotics, kids electrolyte mixes and kids omega products. Brands include Garden of Life, Nature's Way, Nature's Plus (Animal Parade), Solaray, KAL, Nordic Naturals, SmartyPants, Natural Factors and Source Naturals.",
      more="Read the package for the recommended age, serving and ingredients, and talk with your child's health care provider before starting a supplement. Ask our staff what is in stock, or search the online list.",
      fda=True),
 dict(slug='kids-herbs-homeopathics-rexburg', dept=('KIDS', ('Herbs & Tinctures', 'Homeopathic')), href='/?dept=Kids#find', short="Herbs & Homeopathics for Kids",
      title="Herbs for Kids & Children's Homeopathics in Rexburg, Idaho | Nature's Nook",
      desc="Alcohol-free children's herbal liquids and kids homeopathics in Rexburg, Idaho: Nature's Nook Kid's line, Herbs for Kids, Dr. Christopher's Kid-e formulas and Boiron at Nature's Nook.",
      h1="Herbs & homeopathics for kids in Rexburg",
      intro="Nature's Nook carries children's herbal liquids and kids homeopathics, many of them alcohol free and berry flavored. Lines include our own Nature's Nook Kid's formulas, Herbs for Kids, Dr. Christopher's Kid-e formulas, Boiron and Progena.",
      more="Check the package for age and directions, and talk with your child's health care provider about what is right for them. Ask our staff what is on the shelf, or search the online list.",
      fda=True),
 dict(slug='kids-toothpaste-baby-care-rexburg', dept=('KIDS', ('Beauty & Personal Care',)), href='/?q=Kids%20tooth#find', short="Kids' Toothpaste & Baby Care",
      title="Kids' Toothpaste, Toothbrushes & Baby Care in Rexburg, Idaho | Nature's Nook",
      desc="Kids toothpaste and tooth gel, kids toothbrushes, baby lotion, baby bubble bath and gentle baby soap in Rexburg, Idaho: Spry, Desert Essence, XyliWhite, Radius, Burt's Bees and more.",
      h1="Kids' toothpaste & baby care in Rexburg",
      intro="Nature's Nook carries kids toothpaste and tooth gels, kids mouthwash, children's and baby toothbrushes, and gentle baby care such as lotion, bubble bath and unscented castile soap. Brands include Spry, Desert Essence, NOW Solutions XyliWhite, Radius, SoFresh, Burt's Bees and Dr. Bronner's.",
      more="Check each package for age guidance and ingredients. Ask our staff what is on the shelf, or search the online list.",
      fda=False),
 dict(slug='homeopathic-remedies-rexburg', dept='Homeopathic', q='', short='Homeopathic Products',
      title="Homeopathic Products in Rexburg, Idaho | Nature's Nook",
      desc="Homeopathic products in Rexburg, Idaho: Boiron, Hyland's, Bach flower remedies, Boericke & Tafel, MediNatura, Progena and more at Nature's Nook.",
      h1='Homeopathic products in Rexburg',
      intro="Nature's Nook carries a large shelf of homeopathic products, including Boiron single remedies and Boiron combination products, Hyland's, Bach flower remedies, Boericke & Tafel, MediNatura, Progena, Olloïs and Nature's Way.",
      more="Read each package for directions, ingredients and age guidance. Ask our staff what is on the shelf, or search the online list by brand or product name.",
      fda=True),
 dict(slug='boiron-rexburg', mode='brand', dept='brand:Boiron', q='Boiron', short='Boiron', name='Boiron',
      title="Boiron Homeopathic Products in Rexburg, Idaho | Nature's Nook", fda=True),
 dict(slug='hylands-rexburg', mode='brand', dept="brand:Hyland's", q="Hyland's", short="Hyland's", name="Hyland's",
      title="Hyland's Homeopathic Products in Rexburg, Idaho | Nature's Nook", fda=True),
 dict(slug='gluten-free-foods-rexburg', dept=('gluten', ('Grocery',), 'wide'), q='Gluten Free', short='Gluten-Free Foods',
      title="Gluten-Free Foods, Flour & Baking in Rexburg, Idaho | Nature's Nook",
      desc="Gluten-free flours, pasta, snacks and baking mixes in Rexburg, Idaho: Bob's Red Mill, Siete, Tinkyada, The Good Crisp Company, Craize and more at Nature's Nook.",
      h1='Gluten-free foods in Rexburg',
      intro="Nature's Nook carries gluten-free flours, baking mixes, pasta, crackers, chips and snacks from brands like Bob's Red Mill, Siete, Tinkyada, The Good Crisp Company, Craize and Chimes.",
      more="Always read the package for ingredients and allergens before you buy. If a product you want isn't on the shelf, ask and we'll do our best to order it.",
      fda=False),
 dict(slug='visiting-rexburg', dept='Vitamins & Supplements', short='Visiting from out of town',
      title="Visit Nature's Nook in Rexburg: Directions from Driggs, Victor, Jackson & Idaho Falls",
      desc="Planning a trip to Nature's Nook in Rexburg, Idaho? Hours, directions from Driggs, Victor, Jackson and Idaho Falls, and what to ask about before you drive.",
      h1='Visiting from out of town', intro='', more='', fda=False,
      body="""<h1>Visiting from out of town</h1>
<p>Nature's Nook is a local health food store at 160 E Valley River Dr #2 in Rexburg, Idaho. If you are coming from Teton Valley, Jackson or the Idaho Falls area, here is what to know before you make the trip.</p>
<h2>Directions</h2>
<p>Drive times are approximate and winter roads can add time, so check conditions before you leave.</p>
<ul class="cats">
<li><a href="https://www.google.com/maps/dir/?api=1&amp;origin=Driggs%2C+ID&amp;destination=160+E+Valley+River+Rd+%232%2C+Rexburg%2C+ID+83440">From Driggs</a> (about 50 min)</li>
<li><a href="https://www.google.com/maps/dir/?api=1&amp;origin=Victor%2C+ID&amp;destination=160+E+Valley+River+Rd+%232%2C+Rexburg%2C+ID+83440">From Victor</a> (about 1 hr)</li>
<li><a href="https://www.google.com/maps/dir/?api=1&amp;origin=Jackson%2C+WY&amp;destination=160+E+Valley+River+Rd+%232%2C+Rexburg%2C+ID+83440">From Jackson</a> (about 1.5 hr)</li>
<li><a href="https://www.google.com/maps/dir/?api=1&amp;origin=Idaho+Falls%2C+ID&amp;destination=160+E+Valley+River+Rd+%232%2C+Rexburg%2C+ID+83440">From Idaho Falls</a> (about 30 min)</li>
<li><a href="https://www.google.com/maps/dir/?api=1&amp;origin=Rigby%2C+ID&amp;destination=160+E+Valley+River+Rd+%232%2C+Rexburg%2C+ID+83440">From Rigby</a> (about 20 min)</li>
<li><a href="https://www.google.com/maps/dir/?api=1&amp;origin=Ashton%2C+ID&amp;destination=160+E+Valley+River+Rd+%232%2C+Rexburg%2C+ID+83440">From Ashton</a> (about 35 min)</li>
</ul>
<h2>What is worth the drive</h2>
<p>We list thousands of products from hundreds of brands. A few lines we stock in depth:</p>
<ul>
<li><a href="/re-lyte-rexburg/">Redmond Re-Lyte</a> electrolyte drink mixes in dozens of flavors and sizes</li>
<li><a href="/ancient-nutrition-rexburg/">Ancient Nutrition</a>, <a href="/terry-naturally-rexburg/">Terry Naturally</a>, <a href="/natural-factors-rexburg/">Natural Factors</a> and <a href="/trace-minerals-rexburg/">Trace Minerals</a></li>
<li><a href="/herbs-tinctures-rexburg/">Herbs and tinctures</a>, including our own Nature's Nook label</li>
<li><a href="/kids-products-rexburg/">Kids</a> and <a href="/baby-products-rexburg/">baby</a> products: children's vitamins, kids probiotics, kids toothpaste and baby care</li>
<li><a href="/gluten-free-foods-rexburg/">Gluten-free foods</a>, baking supplies and natural groceries</li>
<li><a href="/essential-oils-rexburg/">Essential oils</a>, <a href="/teas-rexburg/">teas</a> and <a href="/natural-beauty-personal-care-rexburg/">natural personal care</a></li>
</ul>
<h2>Before you go</h2>
<p>We are closed Sundays, New Year's Day, Thanksgiving Day and Christmas Day.</p>
<p>Stock changes day to day. If you are driving a long way for one product, call <a href="tel:+12083565284">(208) 356-5284</a> and ask whether it is on the shelf, or <a href="/">search our online list</a> first. Please read each package for ingredients and allergens before you buy.</p>
<p><a class="btn" href="https://www.google.com/maps/dir/?api=1&amp;destination=160+E+Valley+River+Rd+%232%2C+Rexburg%2C+ID+83440">Get directions</a><a class="btn ghost" href="tel:+12083565284">Call the store</a></p>
""")
]

DEPTS = {p['dept'] for p in PAGES if isinstance(p['dept'], str)}


# brand pages list only neutral, ingredient-style product names: skip anything whose name reads like a health claim
BRAND_SKIP = re.compile(r'relief|rescue|support|health|heart|kidney|liver|bladder|urinary|sinu|respir|vira|anxio|calm|sleep|zzz|sexual|libido|testost|performance|erect|estro|psa\b|prostate|joint|mobil|digest|gut|\beye|dry eye|cogni|memory|brain|thought|stress|cortisol|adrenal|adrenap|thyroid|pleura|silver|metx|berberine|sucontral|glucose|sugar|immun|weight|fat loss|nerve|hormon|menopaus|bone|beauty|clinical|revitaliz|vitality|lift|trauma|detox|cleanse|boost|critical|senior|\blean\b', re.I)

DENY = re.compile(r'proline|burrito|ramen|biscuit|gravy|beauty|bromelain|big stick|smoothie|hydrangea', re.I)


# Kids products: same rule as the Kids chip on the site (index.html KIDRX / KIDEX); keep the two in step
KIDRX = re.compile(r"(^|[^a-z0-9])(kids?|kidz|childrens?|child|toddlers?|babies|baby|infants?|bigfriends|big friends|teens?|junior|pediatric)([^a-z0-9]|$)|kid-e|animal parade|calmkids|camilia|teething|diaper")
KIDEX = re.compile(r"prenatal|postnatal|mom & baby|pickle|kidney|baby (spinach|bella|corn|greens|food)|mama")
# Baby chip (index.html BABYRX): a smaller set inside Kids; keep the two in step
BABYRX = re.compile(r"(^|[^a-z0-9])(babies|baby|infants?|newborns?)([^a-z0-9]|$)|camilia|teething|diaper|kid-e-col")
# keep the kids sample lists to plain product names (no condition or symptom wording)
KIDSKIP = re.compile(r'orega|sooth|hydrosol|anxi|cough|syrup|silver|calm|focus|stress|sleep|bronch|allerg|colic|\bear\b|potty|immun|attention|mellow|pain|oral|cold|sneez|congest|digest|regular|learning|behavior|brain|eye|wellness|biotic|echinacea|teething|nasal|mucus|relief|support',re.I)
HOMSKIP = re.compile(r'chestal|coldcalm|sinus|oscillo|sleepcalm|stodal|cough|quietude|camilia|calm|symptom|sore|throat|breathe|aller|dander|legs|restful|bioplasma|cold|flu\b|pain|nasal|migrain|vertigo|diarrh|constip|hemorr|sleep|stress|anxi|relief|rescue|teeth|ear\b|cramp|nausea|motion|bladder|hair|nerve|attend|guard|bioallers',re.I)
def is_kid(x):
    t = ' '.join([x['brand'], x['name'], x['variant'], x['form'], x['dept'], x['upc']]).lower().replace("'", '').replace('\u2019', '')
    return bool(KIDRX.search(t)) and not KIDEX.search(t)


def is_baby(x):
    t = ' '.join([x['brand'], x['name'], x['variant'], x['form'], x['dept'], x['upc']]).lower().replace("'", '').replace('\u2019', '')
    return bool(BABYRX.search(t)) and not KIDEX.search(t)


def pool(key):
    """products for a page: a department name, or a (regex, depts) filter"""
    if isinstance(key, str) and key.startswith('brand:'):
        return [x for x in P if x['brand'] == key[6:]]
    if isinstance(key, tuple) and key[0] == 'BABY':
        return [x for x in P if is_baby(x)]
    if isinstance(key, tuple) and key[0] == 'KIDS':
        return [x for x in P if (key[1] is None or x['dept'] in key[1]) and is_kid(x)]
    if isinstance(key, tuple):
        rx, depts = key[0], key[1]
        wide = len(key) > 2 and key[2] == 'wide'
        r = re.compile(rx, re.I)
        return [x for x in P if x['dept'] in depts and
                r.search(x['name'] + (' ' + x['variant'] + ' ' + x['form'] if wide else '')) and not DENY.search(x['name'])]
    return [x for x in P if x['dept'] == key]


def brands_for(dept):
    c = collections.Counter(x['brand'] for x in pool(dept))
    out = [b for b, n in c.most_common()]
    own = "Nature's Nook"
    if own in out:
        out.remove(own); out.insert(0, own)
    return out


def examples_for(dept, n=24, full=False):
    seen, out = set(), []
    # one product name per brand first, round-robin, so the list is varied
    by = collections.defaultdict(list)
    for x in pool(dept):
        if SKIP.search(x['name']) or (full and SKIP.search(x['variant'])):
            continue
        if isinstance(dept, str) and (dept == 'Homeopathic' or dept in ('brand:Boiron', "brand:Hyland's")) and HOMSKIP.search(x['name']):
            continue
        if isinstance(dept, tuple) and dept[0] in ('KIDS', 'BABY') and KIDSKIP.search(x['name'] + ' ' + x['variant']):
            continue
        if isinstance(dept, str) and dept.startswith('brand:') and BRAND_SKIP.search(x['name']):
            continue
        label = x['name'] + (' \u2014 ' + x['variant'] if full and x['variant'] else '')
        by[x['brand']].append(label)
    order = brands_for(dept)
    while len(out) < n and any(by[b] for b in order):
        for b in order:
            while by[b]:
                nm = by[b].pop(0)
                key = (b, nm.lower())
                if key not in seen:
                    seen.add(key); out.append((b, nm)); break
            if len(out) >= n:
                break
    return out


CSS = """:root{color-scheme:light;--pine:#1d7542;--ink:#1b1f1c;--muted:#4c584f;--line:#d4e1d7;--bg:#f2f6f2;--surface:#fff;--gold:#e8a33d;--gold-soft:#fdf1d8}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font-family:system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;font-size:1.0625rem;line-height:1.65}
a{color:var(--pine);font-weight:600}
a:focus-visible,.btn:focus-visible{outline:3px solid #8a4a1f;outline-offset:3px;border-radius:4px}
.skip{position:absolute;left:8px;top:-80px;background:#fff;color:var(--ink);padding:.7rem 1rem;border:2px solid var(--ink);border-radius:8px;z-index:5}
.skip:focus{top:8px}
header{background:#1d4a31;border-bottom:3px solid var(--gold)}
header .in{max-width:860px;margin:0 auto;padding:14px 16px;display:flex;align-items:center;justify-content:space-between;gap:1rem}
header a{color:#fff;text-decoration:none;display:inline-block;padding:.4rem 0}
header a:focus-visible{outline-color:#fff}
header .logo{background:#fff;border-radius:10px;padding:6px 10px;display:block}
header .logo img{display:block;height:44px;width:auto}
main{max-width:860px;margin:0 auto;padding:28px 16px 40px}
main:focus{outline:none}
h1{font-size:clamp(1.8rem,5vw,2.5rem);line-height:1.12;margin:0 0 .6rem}
h1::after{content:"";display:block;width:72px;height:5px;border-radius:2px;background:var(--gold);margin-top:.6rem}
h2{font-size:1.3rem;line-height:1.3;margin:2rem 0 .5rem}
p,ul{margin:.6rem 0}
.btn{display:inline-block;background:var(--pine);color:#fff;text-decoration:none;font-weight:700;padding:.8rem 1.3rem;border-radius:999px;box-shadow:0 3px 0 var(--gold);margin:.4rem .6rem .4rem 0}
.btn.ghost{background:#fff;color:var(--pine);border:1.5px solid var(--pine);box-shadow:none}
.box{background:var(--surface);border:1px solid var(--line);border-radius:14px;padding:1rem 1.2rem;margin:1.2rem 0}
.box.visit{border-top:5px solid var(--gold)}
.brands{list-style:none;padding:0;display:flex;flex-wrap:wrap;gap:.4rem .5rem}
.brands li{background:var(--surface);border:1px solid var(--line);border-radius:999px;padding:.15rem .75rem;font-size:.95rem}
.ex{columns:2;column-gap:2rem;padding-left:1.1rem}
.ex li{break-inside:avoid;margin:.25rem 0}
.ex span{color:var(--muted);font-size:.9rem}
.cats{list-style:none;padding:0;display:flex;flex-wrap:wrap;gap:.3rem 1.2rem}
.fda{color:var(--muted);font-size:.9rem;border-top:1px solid var(--line);padding-top:.8rem;margin-top:1.6rem}
footer{border-top:3px solid var(--gold);background:var(--surface);color:var(--muted);font-size:.92rem}
footer .in{max-width:860px;margin:0 auto;padding:20px 16px 28px}
footer ul{list-style:none;margin:0 0 .8rem;padding:0;display:flex;flex-wrap:wrap;gap:.2rem 1.2rem}
footer a{display:inline-block;padding:.3rem 0}
@media (max-width:600px){.ex{columns:1}}
@media print{header,footer ul,.skip{display:none}body{background:#fff}}"""

FOOT = """<footer><div class="in"><ul>
<li><a href="/faq/">FAQ</a></li><li><a href="/returns/">Returns &amp; refunds</a></li><li><a href="/privacy/">Privacy policy</a></li><li><a href="/cookies/">Cookie policy</a></li><li><a href="/terms/">Terms of use</a></li><li><a href="/accessibility/">Accessibility</a></li></ul>
<p>&copy; Nature's Nook &middot; 160 E Valley River Dr #2, Rexburg, ID 83440 &middot; <a href="tel:+12083565284">(208) 356-5284</a></p>
</div></footer>"""

FDA = '<p class="fda">Statements about dietary supplements on this site have not been evaluated by the Food and Drug Administration. These products are not intended to diagnose, treat, cure, or prevent any disease. Talk with your health care provider about what is right for you.</p>'


def link(page):
    from urllib.parse import quote
    if page.get('href'):
        return page['href']
    qs = []
    if page.get('q'):
        qs.append('q=' + quote(page['q']))
    elif page['dept'] != 'Grocery':
        qs.append('dept=' + quote(page['dept']))
    else:
        qs.append('q=' + quote('Gluten Free'))
    return '/?' + '&'.join(qs) + '#find'


def brand_copy(page):
    items = [nm for b, nm in examples_for(page['dept'], 6)]
    n = len(pool(page['dept']))
    nm = page['name']
    lead = ', '.join(items[:4])
    page['h1'] = f"{nm} in Rexburg"
    page['desc'] = f"Shop {nm} in Rexburg, Idaho at Nature's Nook, including {', '.join(items[:3])} and more. {n} {nm} products listed."
    page['intro'] = f"Nature's Nook is a local health food store at 160 E Valley River Dr #2 in Rexburg, Idaho. We carry {n} {nm} products, including {lead} and more."
    page['more'] = "Flavors, sizes and stock change, so call or stop in, or search the online list to see what is on the shelf. Brand names belong to their owners; Nature's Nook is an independent retailer."


def build(page):
    if page.get('mode') == 'brand':
        brand_copy(page)
    brands = brands_for(page['dept'])
    shown = brands[:40]
    ex = examples_for(page['dept'], 60 if page.get('mode') == 'brand' else 24, full=bool(page.get('show_variants')))
    n = len(pool(page['dept']))
    url = f"{SITE}/{page['slug']}/"
    ld = {
      "@context": "https://schema.org",
      "@graph": [
        {"@type": "BreadcrumbList", "itemListElement": [
          {"@type": "ListItem", "position": 1, "name": "Nature's Nook", "item": SITE + "/"},
          {"@type": "ListItem", "position": 2, "name": page['short'], "item": url}]},
        {"@type": "CollectionPage", "@id": url + "#page", "url": url, "name": page['title'], "description": page['desc'],
         "about": {"@id": SITE + "/#store"}, "isPartOf": {"@id": SITE + "/#website"}}
      ]}
    others = ''.join(f'<li><a href="/{p["slug"]}/">{e(p["short"])}</a></li>' for p in PAGES if p is not page)
    ex_html = ''.join((f'<li>{e(nm)}</li>' if page.get('show_variants') else f'<li>{e(nm)} <span>({e(b)})</span></li>') for b, nm in ex)
    out = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light">
<title>{e(page['title'])}</title>
<meta name="description" content="{e(page['desc'])}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Nature's Nook">
<meta property="og:title" content="{e(page['title'])}">
<meta property="og:description" content="{e(page['desc'])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/img/og-storefront.jpg">
<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">
<link rel="icon" type="image/png" sizes="192x192" href="/img/icon-192.png">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="48x48" href="/favicon-48.png">
<style>{CSS}</style>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
<a class="skip" href="#main">Skip to main content</a>
<header><div class="in"><a class="logo" href="/"><img src="/img/logo.svg" alt="Nature's Nook home" width="72" height="44"></a><a href="/">&larr; Back to naturesnook.co</a></div></header>
<main id="main" tabindex="-1">
<h1>{e(page['h1'])}</h1>
<p>{e(page['intro'])}</p>
<p>{e(page['more'])}</p>
<p><a class="btn" href="{link(page)}">Search these products ({n:,} listed)</a><a class="btn ghost" href="tel:+12083565284">Call (208) 356-5284</a></p>
{'' if page.get('mode') == 'brand' else '<h2>Brands we carry</h2><ul class="brands">' + ''.join(f'<li>{e(b)}</li>' for b in shown) + '</ul>'}
<h2>{'A look at what we carry' if page.get('mode') == 'brand' else 'A few things on our shelves'}</h2>
<ul class="ex">{ex_html}</ul>
<p>This is a small sample. Prices and stock change, so the price in store applies.</p>
<div class="box visit">
<h2 style="margin-top:0">Visit Nature's Nook</h2>
<p><strong>160 E Valley River Dr #2, Rexburg, ID 83440</strong><br>Monday&ndash;Friday 9:00 AM&ndash;6:00 PM &middot; Saturday 9:00 AM&ndash;5:00 PM &middot; Sunday closed<br><a href="tel:+12083565284">(208) 356-5284</a> &middot; <a href="https://www.google.com/maps/place/Nature's+Nook/@43.8328504,-111.7814928,17z/data=!3m1!4b1!4m5!3m4!1s0x53540a4f81e4cd11:0x3eac0f64cb6f41e9!8m2!3d43.8328504!4d-111.7793041" rel="noopener">Directions</a></p>
</div>
<h2>More from Nature's Nook</h2>
<ul class="cats">{others}<li><a href="/">Home</a></li></ul>
{FDA if page['fda'] else ''}
</main>
{FOOT}
</body>
</html>
"""
    if page.get('body'):
        out = re.sub(r'(<main id="main" tabindex="-1">\n).*?(<div class="box visit">)', lambda m: m.group(1) + page['body'] + m.group(2), out, count=1, flags=re.S)
    d = ROOT + page['slug']
    os.makedirs(d, exist_ok=True)
    open(d + '/index.html', 'w').write(out)


for pg in PAGES:
    build(pg)

import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import product_pages
PROD = product_pages.build_all(ROOT, SITE, P, CSS, FOOT, FDA, SKIP)

urls = [('/', '1.0', 'weekly')] + [(f"/{p['slug']}/", '0.8', 'weekly') for p in PAGES] + \
       [('/faq/', '0.6', 'monthly'), ('/marys-wellness-center-rexburg/', '0.7', 'monthly'), ('/coupon/', '0.5', 'monthly')] + \
       [(f'/{s}/', '0.3', 'yearly') for s in ('returns', 'privacy', 'cookies', 'terms', 'accessibility')]
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
for u, pr, fr in urls:
    sm += f'  <url><loc>{SITE}{u}</loc><lastmod>{TODAY}</lastmod><changefreq>{fr}</changefreq><priority>{pr}</priority></url>\n'
sm += '</urlset>\n'
open(ROOT + 'sitemap.xml', 'w').write(sm)
# AI search and assistant crawlers are named so it is clear they are welcome (each named group needs its own Allow).
AI_BOTS = ['OAI-SearchBot', 'ChatGPT-User', 'GPTBot', 'Claude-SearchBot', 'Claude-User', 'ClaudeBot', 'PerplexityBot',
           'Perplexity-User', 'Google-Extended', 'Applebot', 'Applebot-Extended', 'bingbot']
robots = 'User-agent: *\nAllow: /\n\n' + ''.join(f'User-agent: {b}\nAllow: /\n\n' for b in AI_BOTS)
robots += f'Sitemap: {SITE}/sitemap.xml\nSitemap: {SITE}/sitemap-products.xml\n'
open(ROOT + 'robots.txt', 'w').write(robots)
import llms_txt
llms_txt.build(ROOT)
import beacon
beacon.inject_all(ROOT)
print('pages:', len(PAGES), '| sitemap urls:', len(urls), '| product pages:', len(PROD))
