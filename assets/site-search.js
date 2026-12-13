(() => {
  'use strict';
  const norm = s => s.normalize('NFKD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^\p{L}\p{N}]+/gu,' ').trim();
  function rank(docs,query){
    const q=norm(query).replace(/\bfieldlight(?: institute)?\b/g,'').trim()||norm(query), terms=q.split(/\s+/).filter(Boolean);
    if(!terms.length)return [];
    const exact=docs.filter(doc=>norm(doc.title)===q);
    if(exact.length)return exact.map(doc=>({doc,score:10000}));
    return docs.map(doc=>{
      const t=norm(doc.title),h=norm(doc.headings),b=norm(doc.text+' '+doc.description), hay=t+' '+h+' '+b;
      if(!terms.every(term=>hay.includes(term)))return null;
      const score=(t===q?10000:0)+(t.includes(q)?2000:0)+(h.includes(q)?500:0)+terms.reduce((n,w)=>n+(t.includes(w)?100:0)+(h.includes(w)?20:0),0);
      return {doc,score};
    }).filter(Boolean).sort((a,b)=>b.score-a.score||a.doc.title.localeCompare(b.doc.title));
  }
  if(typeof module!=='undefined')module.exports={rank};
  if(typeof document==='undefined')return;
  const open=document.querySelector('.fl-search-open');if(!open)return;
  const page=document.querySelector('[data-search-page]');
  // The static link and directory remain available without dialog support.
  if(!page && typeof HTMLDialogElement==='undefined')return;
  const dialog=page||document.createElement('dialog');
  if(!page){
    dialog.className='fl-search-dialog';dialog.setAttribute('aria-labelledby','fl-search-title');
    dialog.innerHTML='<div class="fl-search-top"><div><p class="fl-search-kicker">FIELDLIGHT / FIND YOUR WAY</p><h2 id="fl-search-title">Search the work.</h2></div><button type="button" class="fl-search-close" aria-label="Close search">×</button></div><div data-search-form></div>';
    document.body.append(dialog);
    open.setAttribute('aria-haspopup','dialog');
  }
  const form=dialog.querySelector('[data-search-form]');
  form.innerHTML='<label class="fl-search-label" for="fl-search-input">A title, a phrase, a thread of an idea.</label><input id="fl-search-input" type="search" autocomplete="off" maxlength="300" placeholder="What are you looking for?"><p class="fl-search-status" role="status" aria-live="polite">Search across the public writing, research and systems.</p><button type="button" class="fl-search-retry" hidden>Try loading search again</button><ol class="fl-search-results"></ol><button type="button" class="fl-search-more" hidden>Show more results</button><p class="fl-search-foot">Public work only. Your search stays in your browser.</p>';
  const input=form.querySelector('input'),status=form.querySelector('[role=status]'),list=form.querySelector('ol'),retry=form.querySelector('.fl-search-retry'),more=form.querySelector('.fl-search-more');
  let docs=null,pending=null,previous,limit=20,failed=false,timer;
  const el=(tag,cls,text)=>{const n=document.createElement(tag);n.className=cls;n.textContent=text;return n;};
  function render(){
    list.replaceChildren();more.hidden=true;
    if(failed){status.textContent='Search couldn’t load. Try again, or browse all public pages.';return;}
    const q=input.value.trim();if(!q){status.textContent='Search across the public writing, research and systems.';return;}
    if(!docs){status.textContent='Loading the public index…';return;}
    const found=rank(docs,q);status.textContent=found.length?`${found.length} ${found.length===1?'result':'results'}`:'No matches. Try a shorter phrase or another word.';
    for(const {doc} of found.slice(0,limit)){
      const li=el('li','',''),a=el('a','fl-search-result','');a.href=doc.url;
      a.append(el('span','fl-search-section',doc.section),el('h3','',doc.title),el('p','',doc.description||doc.text.slice(0,180)+'…'));
      li.append(a);list.append(li);
    }
    more.hidden=found.length<=limit;
    if(!more.hidden)status.textContent+=` · Showing the first ${limit}`;
  }
  async function load(){
    if(docs)return;if(pending)return pending;
    failed=false;retry.hidden=true;status.textContent='Loading the public index…';
    pending=(async()=>{
      const controller=new AbortController(),timeout=setTimeout(()=>controller.abort(),15000);
      try{
        const r=await fetch('/assets/search-index.json',{signal:controller.signal});if(!r.ok)throw Error();
        const value=await r.json();
        if(!Array.isArray(value)||!value.every(d=>d&&['url','title','description','headings','text','section'].every(k=>typeof d[k]==='string')&&d.url.startsWith('/')&&!d.url.startsWith('//')&&!d.url.includes('\\')))throw Error();
        docs=value;render();
      }catch{
        failed=true;retry.hidden=false;render();
        const li=el('li','',''),a=el('a','','Browse all public pages');a.href='/search/';li.append(a);list.append(li);
      }finally{clearTimeout(timeout);pending=null;}
    })();return pending;
  }
  function show(){
    if(page){input.focus();load();return;}
    if(dialog.open)return;
    previous=document.activeElement;dialog.showModal();document.documentElement.classList.add('fl-searching');input.focus();load();
  }
  open.addEventListener('click',e=>{if(e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;e.preventDefault();show();});
  if(!page){
    dialog.querySelector('.fl-search-close').addEventListener('click',()=>dialog.close());
    dialog.addEventListener('close',()=>{document.documentElement.classList.remove('fl-searching');previous?.focus();});
    dialog.addEventListener('click',e=>{if(e.target===dialog){const r=dialog.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)dialog.close();}});
    dialog.addEventListener('keydown',e=>{
      if(e.key==='Escape'){e.preventDefault();dialog.close();}
      if(e.key==='Tab'){
        const focusable=[...dialog.querySelectorAll('a[href],button:not([disabled]),input:not([disabled])')].filter(n=>n.getClientRects().length);
        const first=focusable[0],last=focusable.at(-1);
        if(e.shiftKey&&document.activeElement===first){e.preventDefault();last.focus();}
        else if(!e.shiftKey&&document.activeElement===last){e.preventDefault();first.focus();}
      }
    });
  }else{page.querySelector('details').open=false;load();}
  input.addEventListener('input',()=>{limit=20;clearTimeout(timer);timer=setTimeout(render,100);});
  input.addEventListener('keydown',e=>{if(e.key==='ArrowDown'){e.preventDefault();list.querySelector('a')?.focus();}});
  retry.addEventListener('click',load);
  more.addEventListener('click',()=>{const old=limit;limit+=20;render();list.children[old]?.querySelector('a')?.focus();});
  document.addEventListener('keydown',e=>{if((e.metaKey||e.ctrlKey)&&e.key.toLowerCase()==='k'){e.preventDefault();if(!page&&dialog.open)dialog.close();else show();}});
})();
