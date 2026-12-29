"""Rebuild the catalog block in index.html from data/products.json.
Usage: python3 tools/rebuild.py  [brand colors added via NEW_BRANDS dict below]"""
import re,json,sys
import os as _os; ROOT=_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))+'/'
h=open(ROOT+'index.html').read()
p=json.load(open(ROOT+'data/products.json'))
def num(s):
    m=re.search(r'(\d[\d,]*(?:\.\d+)?)',s or '')
    return float(m.group(1).replace(',','')) if m else 0
def key(x):
    return (x['name'].lower(), x['brand']!="Nature's Nook", x['brand'].lower(), num(x['variant']), x['variant'].lower(), num(x['form'].split('·')[-1]), float(x.get('shelf_price') or x['price'] or 0))
p.sort(key=key)
rows=[[x['dept'],x['brand'],x['name'],x['variant'],x['form'],x.get('shelf_price') or x['price'],x['upc'],x.get('msrp') or '',x.get('member_off') or '',x.get('member_until') or '',x.get('fav') or '',x.get('store_off') or '',x.get('store_until') or '',x.get('notice') or '',x.get('cold') or ''] for x in p]
data=json.dumps(rows,ensure_ascii=False,separators=(',',':'))
h=re.sub(r'(<script id="catalog-data" type="application/json">).*?(</script>)',lambda m:m.group(1)+data+m.group(2),h,count=1,flags=re.S)
h=re.sub(r'<strong>Preview:</strong> [\d,]+ products',f'<strong>Preview:</strong> {len(rows):,} products',h)
NEW=json.loads(sys.argv[1]) if len(sys.argv)>1 else {}
new={k:v for k,v in NEW.items() if f'.b-{k}{{' not in h}
if new:
    css=''.join(f'.b-{k}{{--b1:{a};--b2:{b}}}' for k,(a,b,d) in new.items())
    dk1=''.join(f':root[data-theme="dark"] .b-{k}{{--b1:{d}}}' for k,(a,b,d) in new.items())
    dk2='@media (prefers-color-scheme: dark){'+''.join(f':root:not([data-theme="light"]) .b-{k}{{--b1:{d}}}' for k,(a,b,d) in new.items())+'}'
    assert h.count('\n/* Our own line */')==1
    h=h.replace('\n/* Our own line */','\n'+css+'\n'+dk1+'\n'+dk2+'\n/* Our own line */')
open(ROOT+'index.html','w').write(h)
json.dump(p,open(ROOT+'data/products.json','w'),indent=1)
print(len(rows),'products; new brand colors:',list(new))
# --- attach photo library (photo_lib/UPC-front|back|facts.jpg) to products on the site ---
import os
h=open(ROOT+'index.html').read()
m=re.search(r'(<script id="photo-data" type="application/json">)(.*?)(</script>)',h,re.S)
ph=json.loads(m.group(2)); ph.setdefault('_facts',{})
lib=set(os.listdir(ROOT+'photo_lib/w')) if os.path.isdir(ROOT+'photo_lib/w') else set()
try:
    import sys as _s; _s.path.insert(0,ROOT+'tools'); import recenter as _rc
    for _f in lib:
        if _f.endswith(('-front.webp','-facts.webp','-back.webp','-alt2.webp','-alt3.webp','-alt4.webp','-alt5.webp')): _rc.recenter(ROOT+'photo_lib/w/'+_f)
except Exception as e: print('recenter skipped',e)
try:
    import webp as _wp; print('small photo copies made', _wp.build())
except Exception as e: print('webp skipped', e)
try: _ver=json.load(open(ROOT+'data/photo_ver.json'))
except Exception: _ver={}
def _fast(u,k,d): return f'photo_lib/{d}/{u}-{k}.webp'+(f'?v={_ver[u]}' if u in _ver else '')  # data/photo_ver.json {UPC: n}: bump n after REPLACING a picture so browsers fetch the new one
onsite={x['upc'] for x in p}; n=0
ph['_thumbs']={}; ph['_strip']={}; ph['_facts']={}
for _k in [k for k in ph if not k.startswith('_')]: del ph[_k]  # drop pictures of removed/renamed products  # rebuilt from the library each time so removed pictures don't linger
for u in onsite:
    if f'{u}-front.webp' in lib:
        ks=[k for k in ('front','back','alt2','alt3','alt4','alt5') if f'{u}-{k}.webp' in lib]
        ph[u]=[_fast(u,k,'w') for k in ks]; ph['_thumbs'][u]=[_fast(u,k,'t') for k in ks]; ph['_strip'][u]=[_fast(u,k,'s') for k in ks]
        if f'{u}-facts.webp' in lib: ph['_facts'][u]=_fast(u,'facts','w'); ph['_thumbs'][u].append(_fast(u,'facts','t')); ph['_strip'][u].append(_fast(u,'facts','s'))
        n+=1
try:  # data/fits.json {bottleUPC: [attachmentUPC]} -> pictures of the bottle with each attachment (tools/fit_views.py), shown in the picture row
    _ft=json.load(open(ROOT+'data/fits.json')); _nm={str(p['upc']):p for p in json.load(open(ROOT+'data/products.json'))}
    ph['_fits']={b:[[x,_nm[x]['name'],_fast(b,'fit-'+x,'w'),_fast(b,'fit-'+x,'s')] for x in xs if x in _nm and f'{b}-fit-{x}.webp' in lib] for b,xs in _ft.items() if b in onsite}
except FileNotFoundError: pass
try:  # data/colors.json: {UPC: {"cup": kind, "colors": [[name, hex, kind]]}} -> bottle stays put, lid swipes through colors (photo_lib/w/UPC-<kind>.webp, transparent layers)
    _cl=json.load(open(ROOT+'data/colors.json')); ph['_colors']={u:{'cup':_fast(u,v['cup'],'w'),'c':[[n,hx,_fast(u,k,'w')] for n,hx,k in v['colors'] if f'{u}-{k}.webp' in lib]} for u,v in _cl.items() if u in onsite and f"{u}-{v['cup']}.webp" in lib}
except Exception as e: print('colors skipped',e)
try:  # data/together.json: {UPC: {"t": heading, "u": [UPCs]}} -> "goes with this" list in the product view
    _tg=json.load(open(ROOT+'data/together.json')); ph['_together']={u:{'t':v['t'],'u':[x for x in v['u'] if x in onsite]} for u,v in _tg.items() if u in onsite}
except Exception as e: print('together skipped',e)
h=h[:m.start(2)]+json.dumps(ph,separators=(',',':'))+h[m.end(2):]
open(ROOT+'index.html','w').write(h)
print('photo library attached to',n,'products')
# --- clean facts tables (data/facts.json) -> data/facts-site.json, loaded by the page after it opens (keeps index.html light) ---
if os.path.exists(ROOT+'data/facts.json'):
    import hashlib
    h=open(ROOT+'index.html').read()
    m=re.search(r'(<script id="photo-data" type="application/json">)(.*?)(</script>)',h,re.S)
    ph=json.loads(m.group(2)); ph.pop('_factsData',None)
    fx=json.load(open(ROOT+'data/facts.json')); fd={u:v for u,v in fx.items() if u in onsite}
    body=json.dumps(fd,separators=(',',':'),ensure_ascii=False)
    open(ROOT+'data/facts-site.json','w',encoding='utf-8').write(body)
    ver=hashlib.md5(body.encode()).hexdigest()[:10]
    h=h[:m.start(2)]+json.dumps(ph,separators=(',',':'),ensure_ascii=False).replace('</','<\\/')+h[m.end(2):]
    h,k=re.subn(r'(<script id="facts-src" type="text/plain">)[^<]*(</script>)',lambda mm:mm.group(1)+'data/facts-site.json?v='+ver+mm.group(2),h)
    assert k==1, 'facts-src tag missing from index.html'
    open(ROOT+'index.html','w').write(h)
    print('clean facts tables:',len(fd),'(data/facts-site.json, v='+ver+')')
