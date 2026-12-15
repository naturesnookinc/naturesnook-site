/* Ask a question (AI). Dormant unless NN_ASK.endpoint is set (see tools/ask/README.md).
   Stores one thing in the browser: a random visitor ID and "disclaimer accepted", used only for the per-visitor daily limit. */
window.NN_ASK={endpoint:"",maxQ:400};
(function(){
  var C=window.NN_ASK; if(!C.endpoint||!window.nnCat) return;
  var d=document, K=window.nnCat, last=null, lastFocus=null, busy=false;
  function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
  function money(n){return '$'+Number(n).toFixed(2)}
  var st={}; try{st=JSON.parse(localStorage.getItem('nnAsk')||'{}')}catch(e){}
  if(!st.id||st.id.length<16){ var a=new Uint8Array(12); (window.crypto||window.msCrypto).getRandomValues(a); st.id=[].map.call(a,function(b){return ('0'+b.toString(16)).slice(-2)}).join(''); }
  function save(){ try{localStorage.setItem('nnAsk',JSON.stringify(st))}catch(e){} }

  // ---- label text for one product (plain text, from the typed label tables) ----
  function strip(s){return String(s||'').replace(/<[^>]+>/g,'').replace(/&nbsp;/g,' ').replace(/&amp;/g,'&').replace(/\s+/g,' ').trim()}
  function labelText(u){
    var f=(K.P._factsData||{})[u]; if(!f) return '';
    if(f.kind==='oil') return f.fields.map(function(r){return strip(r[0])+': '+strip(r[1])}).join('; ')+(f.caution?' Caution: '+strip(f.caution):'');
    var t=strip(f.title)+(f.serving?' (serving '+strip(f.serving)+(f.servings?', '+strip(f.servings)+' servings':'')+')':'')+': ';
    t+=(f.rows||[]).map(function(r){return strip(r[0])+(r[1]?' '+strip(r[1]):'')+(r[2]&&!/^\*+$|^†$/.test(r[2])?' ('+strip(r[2])+')':'')}).join('; ');
    if(f.other) t+='. Other ingredients: '+strip(f.other);
    if(f.notes) t+='. '+strip(f.notes);
    return t;
  }
  function info(i,withSizes){
    var o={u:i[6],brand:i[1],name:i[2],variant:i[3]||'',size:(i[4]||'').split(' · ')[1]||'',price:Number(i[5]).toFixed(2),label:labelText(i[6])};
    if(i[8]) o.member=(i[5]-i[8]).toFixed(2);
    var g=withSizes&&window.nnGroup&&nnGroup.info(i);
    if(g&&g.m.length>1) o.sizes=g.m.filter(function(x){return x[6]!==i[6]}).map(function(x){return [x[3],(x[4]||'').split(' · ')[1]].filter(Boolean).join(' ')+' $'+Number(x[5]).toFixed(2)}).join('; ');
    return o;
  }

  // ---- find the products a general question is about ----
  var STOP=/^(the|and|for|with|what|whats|which|who|how|does|did|can|could|should|would|will|you|your|have|has|any|are|is|was|its|it's|this|that|these|those|good|best|use|used|uses|using|take|taking|safe|okay|ok|while|when|from|about|into|help|helps|need|want|like|some|much|many|more|most|ingredient|ingredients|product|products|carry|sell|store|they|them|there|their|also|just|than|then|pregnant|pregnancy|nursing|breastfeeding|kids|child|children|baby|day|daily|dose|work|works|thing|things|get|got|make|makes|really|very)$/;
  var idx=null;
  function words(s){return (s.toLowerCase().match(/[a-z0-9][a-z0-9-]{2,}/g)||[]).filter(function(w){return !STOP.test(w)})}
  function build(){
    idx=K.data.map(function(i){var f=(K.P._factsData||{})[i[6]];
      return {i:i,n:(' '+i[1]+' '+i[2]+' '+i[3]+' ').toLowerCase(),f:f?(' '+strip(JSON.stringify(f.rows||f.fields||''))+' '+strip(f.other||'')+' ').toLowerCase():'',k:f&&f.rows?f.rows.length:9};});
  }
  function find(q){
    if(!idx) build();
    var ws=words(q); if(!ws.length) return [];
    var seen={}, hits=[];
    idx.forEach(function(x){
      var s=0; ws.forEach(function(w){ var stem=w.replace(/(ies|es|s)$/,''); if(stem.length<3) stem=w;
        if(x.n.indexOf(' '+stem)>=0) s+=4; else if(x.n.indexOf(stem)>=0) s+=2; if(x.f.indexOf(stem)>=0) s+=1; });
      if(s>0) hits.push({x:x,s:s+(x.k<=3?.6:0)+(x.f?.4:0)});
    });
    hits.sort(function(a,b){return b.s-a.s||a.x.i[5]-b.x.i[5]});
    var out=[];
    for(var k=0;k<hits.length&&out.length<7;k++){ var i=hits[k].x.i, g=(i[1]+'|'+i[2]).toLowerCase(); if(seen[g]) continue; seen[g]=1; out.push(i); }
    return out;
  }

  // ---- dialog ----
  var back=d.createElement('div'); back.className='pk-back ak-back'; back.hidden=true;
  back.innerHTML='<div class="pk ak" role="dialog" aria-modal="true" aria-labelledby="ak-h"><button type="button" class="pk-x" aria-label="Close">×</button><div id="ak-body"></div></div>';
  d.body.appendChild(back);
  var dlg=back.firstChild, body=d.getElementById('ak-body'), focusItem=null;
  function close(){ back.hidden=true; if(lastFocus&&lastFocus.focus) try{lastFocus.focus()}catch(e){} }
  dlg.querySelector('.pk-x').addEventListener('click',close);
  back.addEventListener('click',function(e){ if(e.target===back) close(); });
  d.addEventListener('keydown',function(e){
    if(back.hidden) return;
    if(e.key==='Escape'){ e.stopImmediatePropagation(); close(); return; }
    if(e.key==='Tab'){ var f=[].slice.call(dlg.querySelectorAll('button,input,textarea,a[href]')).filter(function(x){return !x.disabled&&x.offsetParent!==null}); if(!f.length) return; var a=f[0], z=f[f.length-1];
      if(e.shiftKey&&d.activeElement===a){e.preventDefault(); z.focus();} else if(!e.shiftKey&&d.activeElement===z){e.preventDefault(); a.focus();} }
  },true);

  function open(item){
    focusItem=item||null; last=null; lastFocus=d.activeElement; back.hidden=false;
    if(!st.ok) disclaimer(); else ask();
  }
  var NOTE='We are not doctors, pharmacists or dietitians. Answers come from an AI that reads the product labels on this website, and they are general information, not medical advice. AI can make mistakes, so always read the label on the product itself. If you are pregnant, nursing, giving it to a child, taking medication or have a health condition, check with your doctor or pharmacist before using any supplement. In an emergency, call 911.';
  function disclaimer(){
    body.innerHTML='<h2 id="ak-h">Before you ask</h2><p class="ak-warn">'+esc(NOTE)+'</p>'
     +'<label class="pk-consent ak-ok"><input type="checkbox" id="ak-agree"><span>I understand this is not medical advice.</span></label>'
     +'<p class="pk-msg err" id="ak-dmsg" role="status"></p><button type="button" class="pk-btn" id="ak-go">Continue</button>'
     +'<p class="pk-fine">Please don&rsquo;t type names, phone numbers or other personal details into your question. See our <a href="/privacy/">privacy policy</a>.</p>';
    d.getElementById('ak-go').addEventListener('click',function(){
      if(!d.getElementById('ak-agree').checked){ d.getElementById('ak-dmsg').textContent='Please check the box to continue.'; return; }
      st.ok=1; save(); ask();
    });
    d.getElementById('ak-agree').focus();
  }
  function ask(){
    var it=focusItem;
    body.innerHTML='<h2 id="ak-h">'+(it?'Ask about this product':'Ask a question')+'</h2>'
     +(it?'<p class="ak-about">'+esc(it[1]+' '+it[2])+'</p>':'<p class="pk-fine">Ask what a product or ingredient is used for, what&rsquo;s in it, or what its label says about pregnancy, kids or medications.</p>')
     +'<p class="ak-mini">Not medical advice. Check with your doctor or pharmacist, especially if you are pregnant, nursing or take medication.</p>'
     +'<form id="ak-form" novalidate><label for="ak-q" class="sr-only">Your question</label><textarea id="ak-q" rows="3" maxlength="'+C.maxQ+'" placeholder="'+(it?'e.g. Is this safe to take while pregnant?':'e.g. What is ashwagandha used for?')+'"></textarea>'
     +'<button type="submit" class="pk-btn" id="ak-send">Ask</button></form>'
     +'<div id="ak-out" aria-live="polite"></div>';
    d.getElementById('ak-form').addEventListener('submit',send);
    d.getElementById('ak-q').focus();
  }
  function send(e){
    e.preventDefault(); if(busy) return;
    var ta=d.getElementById('ak-q'), q=ta.value.trim(), out=d.getElementById('ak-out'), btn=d.getElementById('ak-send');
    if(q.length<3){ out.innerHTML='<p class="pk-msg err">Please type a question.</p>'; return; }
    var items=focusItem?[focusItem].concat(find(q).filter(function(i){return i[6]!==focusItem[6]}).slice(0,3)):find(q);
    var products=items.map(function(i,n){return info(i,n===0&&!!focusItem)});
    busy=true; btn.disabled=true; out.innerHTML='<p class="ak-wait">Reading the labels…</p>';
    fetch(C.endpoint,{method:'POST',headers:{'Content-Type':'text/plain;charset=utf-8'},redirect:'follow',
      body:JSON.stringify({v:st.id,q:q,focus:!!focusItem,products:products,prev:last})})
     .then(function(r){return r.json()})
     .then(function(j){
       if(!j||!j.ok){ var m={'visitor limit':'You&rsquo;ve reached today&rsquo;s question limit. Please call us at (208) 356-5284 or stop by, and we&rsquo;ll gladly help.','site limit':'The question helper is resting for today. Please call us at (208) 356-5284 and we&rsquo;ll help.','slow':'That was a lot of questions at once. Please wait a minute and try again.'}[j&&j.error];
         throw {show:m}; }
       last={q:q,a:j.answer};
       var named=items.filter(function(i){return j.answer.toLowerCase().indexOf(i[2].toLowerCase())>=0});
       if(focusItem&&named.indexOf(focusItem)<0) named.unshift(focusItem);
       out.innerHTML='<div class="ak-q">'+esc(q)+'</div><div class="ak-a">'+j.answer.split(/\n{2,}/).map(function(p){return '<p>'+esc(p).replace(/\n/g,'<br>')+'</p>'}).join('')+'</div>'
        +(named.length?'<div class="ak-prods"><span>Products mentioned</span>'+named.slice(0,5).map(function(i){return '<button type="button" class="ak-p" data-u="'+esc(i[6])+'">'+esc(i[1]+' '+i[2])+' <b>'+money(i[5])+'</b></button>'}).join('')+'</div>':'')
        +'<p class="ak-mini">AI answer based on the product labels on this site. Not medical advice; check the label and ask your doctor or pharmacist.'+(typeof j.left==='number'?' '+j.left+' question'+(j.left===1?'':'s')+' left today.':'')+'</p>';
       out.querySelectorAll('.ak-p').forEach(function(b){b.addEventListener('click',function(){ close(); K.show(b.getAttribute('data-u')); })});
       ta.value=''; ta.placeholder='Ask a follow-up question';
     })
     .catch(function(err){ out.innerHTML='<p class="pk-msg err">'+((err&&err.show)||'We couldn&rsquo;t get an answer just now. Please try again, or call (208) 356-5284.')+'</p>'; })
     .then(function(){ busy=false; btn.disabled=false; });
  }

  // ---- entry points ----
  var tools=d.querySelector('#find .cat-tools');
  if(tools){ var b=d.createElement('button'); b.type='button'; b.className='ak-entry'; b.innerHTML='<svg viewBox="0 0 24 24" aria-hidden="true" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/><path d="M9.5 9.5a2.5 2.5 0 1 1 3.3 2.4c-.5.2-.8.6-.8 1.1v.5M12 16.5h.01"/></svg>Ask a question about a product or ingredient';
    b.addEventListener('click',function(){open(null)}); tools.parentNode.insertBefore(b,tools.nextSibling); }
  window.nnAskHook=function(i){
    var box=d.getElementById('pd-ask'); if(!box) return;
    box.innerHTML='<button type="button" class="ak-pd">Ask a question about this product</button>';
    box.firstChild.addEventListener('click',function(){open(i)});
  };
})();
