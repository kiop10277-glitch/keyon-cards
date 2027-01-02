window.__setup=async function(){const W=ms=>new Promise(r=>setTimeout(r,ms));
const g=t=>[...document.querySelectorAll('[aria-checked]')].find(e=>(e.getAttribute('aria-label')||e.closest('[class]')?.innerText||'').includes(t));
if(g('Images only').getAttribute('aria-checked')!='true'){g('Images only').click(); await W(600);}
const gr=g('Grounding with Google Search'); if(gr.getAttribute('aria-checked')=='true'){gr.click(); await W(600);}
if(document.querySelectorAll('mat-select')[0].innerText.trim()!='4:5'){document.querySelectorAll('mat-select')[0].click(); await W(800);
const o=[...document.querySelectorAll('mat-option')].find(e=>e.innerText.trim()=='4:5'); o&&o.click(); await W(800);}
return JSON.stringify([[...document.querySelectorAll('[aria-checked]')].map(e=>e.getAttribute('aria-checked')).join(','),[...document.querySelectorAll('mat-select')].map(e=>e.innerText.trim())]);};
window.__log=[];
window.__run2=async function(src,prefix,start){
 const W=ms=>new Promise(r=>setTimeout(r,ms));
 const L=m=>window.__log.push(new Date().toTimeString().slice(0,8)+' '+m);
 const ps=await fetch(src+'?t='+Date.now()).then(r=>r.json()); L('start '+(start+1)+'/'+ps.length);
 const seen=new Set();
 for(let i=start;i<ps.length;i++){
  let got=null,tries=0;
  while(!got && tries<4){
   tries++;
   const errs0=document.body.innerText.split("isn't available").length;
   const ta=document.querySelector('textarea'); ta.focus();
   const set=Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype,'value').set; set.call(ta,ps[i]);
   ta.dispatchEvent(new Event('input',{bubbles:true})); await W(800);
   [...document.querySelectorAll('ms-chat-turn img')].forEach(x=>seen.add(x.src));
   document.querySelector('button.ctrl-enter-submits').click(); L('run '+(i+1)+' try '+tries);
   const t0=Date.now();
   while(!got && Date.now()-t0<240000){
    await W(3000);
    const turns=document.querySelectorAll('ms-chat-turn'); turns[turns.length-1]?.scrollIntoView({block:'center'});
    got=[...document.querySelectorAll('ms-chat-turn img')].find(x=>!seen.has(x.src)&&x.complete&&x.naturalWidth>1000);
    if(!got && document.body.innerText.split("isn't available").length>errs0){ L('unavailable, wait 60s'); await W(60000); break; }
    if(!got && /thought block/.test(document.body.innerText)){ L('THOUGHT ERR'); window.__fail=i+1; return; }
   }
  }
  if(!got){L('FAIL '+(i+1)); window.__fail=i+1; return;}
  seen.add(got.src);
  const c=document.createElement('canvas'); c.width=got.naturalWidth; c.height=got.naturalHeight; c.getContext('2d').drawImage(got,0,0);
  const a=document.createElement('a'); a.href=c.toDataURL('image/jpeg',0.95); a.download=prefix+(i+1)+'.jpg'; document.body.appendChild(a); a.click(); a.remove();
  L('saved '+prefix+(i+1)); await W(1500);
 }
 L('DONE');
};
