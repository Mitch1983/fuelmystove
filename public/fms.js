/* Shared helpers for Fuel My Stove pages: loads prices.json and energy.json and renders tables. */
(function(){
  const KWH={logs:1050,heat:4.8,smokeless:8};
  const NAME={logs:'Kiln-dried logs',heat:'Heat logs',smokeless:'Smokeless coal'};
  const UNIT={logs:'loose m³',heat:'kg',smokeless:'kg'};
  const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const gbp=v=>'£'+Number(v).toLocaleString('en-GB',{minimumFractionDigits:2,maximumFractionDigits:2});
  const p1=v=>v.toFixed(1)+'p';
  function load(){
    return Promise.all([
      fetch('/prices.json',{cache:'no-cache'}).then(r=>r.json()),
      fetch('/energy.json',{cache:'no-cache'}).then(r=>r.json())
    ]).then(([pr,en])=>{
      const D=pr.products.map(r=>Object.assign({},r,{pk:r.q?r.pr/r.q/KWH[r.t]*100:null,per:r.q?r.pr/r.q:null}));
      return {checked:pr.checked,D,en};
    });
  }
  function cheapest(D,t){return D.filter(r=>r.t===t&&r.pk!=null).sort((a,b)=>a.pk-b.pk)[0]}
  function dateText(iso){const [y,m,d]=iso.split('-').map(Number);return new Date(y,m-1,d).toLocaleDateString('en-GB',{day:'numeric',month:'long',year:'numeric'})}
  /* Cost per kWh of heat delivered into the room, for stove fuels and home energy. */
  function heatRows(D,en){
    const rows=[];
    for(const t of ['smokeless','heat','logs']){const r=cheapest(D,t);if(r)rows.push({k:'Cheapest '+NAME[t].toLowerCase()+' in a stove',d:r.s+', '+r.p,v:r.pk/en.eff.stove,stove:1})}
    rows.push({k:'Mains gas boiler',d:'Price cap '+en.gas+'p per kWh, about '+Math.round(en.eff.boiler*100)+'% efficient',v:en.gas/en.eff.boiler});
    rows.push({k:'Air source heat pump',d:'Electricity at '+en.elec+'p, about '+en.eff.heatPumpCop+' kWh of heat per kWh',v:en.elec/en.eff.heatPumpCop});
    rows.push({k:'Electric heater',d:'Electricity at '+en.elec+'p per kWh',v:en.elec});
    return rows.sort((a,b)=>a.v-b.v);
  }
  function heatBars(rows){
    const max=Math.max(...rows.map(r=>r.v));
    return '<ol class="hbars">'+rows.map(r=>`<li class="${r.stove?'is-stove':'is-home'}"><div class="hb-l"><b>${esc(r.k)}</b><span>${esc(r.d)}</span></div><div class="hb-bar"><i style="width:${Math.max(r.v/max*100,10).toFixed(1)}%"></i><em>${p1(r.v)}</em></div></li>`).join('')+'</ol>';
  }
  function priceTable(D,filter,limit){
    const list=D.filter(filter).filter(r=>r.pk!=null).sort((a,b)=>a.pk-b.pk).slice(0,limit||99);
    if(!list.length)return '<p class="muted">No prices to show right now.</p>';
    return '<div class="scroll"><table class="pt"><thead><tr><th>Retailer and product</th><th class="n">Price</th><th class="n">Per unit</th><th class="n">p per kWh</th><th></th></tr></thead><tbody>'+
      list.map(r=>`<tr><td><b>${esc(r.s)}</b><br><span class="muted">${esc(r.p)}</span>${r.min&&!r.bulk?'<br><span class="minb">£'+r.min+' minimum order for delivery</span>':''}</td><td class="n">${gbp(r.pr)}</td><td class="n">${gbp(r.per)}<br><span class="muted">per ${UNIT[r.t]}</span></td><td class="n"><b class="pk">${p1(r.pk)}</b></td><td><a class="go" href="${esc(r.u)}" target="_blank" rel="noopener">View deal</a></td></tr>`).join('')+'</tbody></table></div>';
  }
  window.FMS={load,cheapest,heatRows,heatBars,priceTable,dateText,gbp,p1,esc,NAME,KWH};
})();
/* Light / dark mode switch. The choice is remembered in this browser. */
(function(){
  const root=document.documentElement;
  function sync(b){const dark=root.dataset.theme==='dark';b.setAttribute('aria-pressed',String(dark));b.setAttribute('aria-label',dark?'Switch to light mode':'Switch to dark mode');b.title=dark?'Light mode':'Dark mode'}
  function init(){
    const b=document.getElementById('themetog');if(!b)return;
    sync(b);
    b.addEventListener('click',()=>{
      const dark=root.dataset.theme!=='dark';
      if(dark)root.dataset.theme='dark';else delete root.dataset.theme;
      try{localStorage.setItem('fms-theme',dark?'dark':'light')}catch(e){}
      sync(b);
    });
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
})();
