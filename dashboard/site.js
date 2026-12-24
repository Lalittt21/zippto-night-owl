const el = id => document.getElementById(id);
const all = (selector, root = document) => [...root.querySelectorAll(selector)];
const money = (v, digits = 0) => v == null || !Number.isFinite(v) ? '—' :
  new Intl.NumberFormat('en-IN', {style:'currency', currency:'INR', minimumFractionDigits:digits, maximumFractionDigits:digits}).format(v);
const number = v => new Intl.NumberFormat('en-IN', {maximumFractionDigits:0}).format(v);
const pretty = v => String(v).replaceAll('_',' ').replace(/\b\w/g, c => c.toUpperCase());
const hourName = h => h < 0 ? 'No orders' : String(h).padStart(2,'0') + ':00';
const fields = {city:'city', week:'week', hour:'hour', group:'experiment_group'};
const state = {band:'Night', city:'', week:'', hour:'', group:''};
let pinned = null;
let selectedWeek = 1;
let activePage = 'overview';

function populate(id, values, format = pretty) {
  const select = el(id);
  select.add(new Option('All', ''));
  values.forEach(value => select.add(new Option(format(value), String(value))));
  select.addEventListener('change', () => { state[id] = select.value; render(); });
}
const unique = key => [...new Set(data.metrics.map(row => row[key]))];
populate('city', unique('city').sort());
populate('week', unique('week').sort((a,b)=>a-b), v => 'Week ' + v);
populate('hour', unique('hour').sort((a,b)=>a-b), hourName);
populate('group', unique('experiment_group').sort());

function rowsExcept(exclude = '') {
  return data.metrics.filter(row =>
    (!state.band || row.band === state.band) &&
    Object.entries(fields).every(([key, field]) => key === exclude || !state[key] || String(row[field]) === state[key])
  );
}
function sum(rows, field) { return rows.reduce((total, row) => total + (Number(row[field]) || 0), 0); }
function perOrder(rows, field) { const count = sum(rows,'orders'); return count ? sum(rows,field)/count : null; }
function snapshot(rows) {
  return {orders:sum(rows,'orders'), aov:perOrder(rows,'gmv'), cm:perOrder(rows,'contribution'),
    label:[state.band || 'All hours', state.city || 'All cities', state.week ? 'Week ' + state.week : 'All weeks',
      state.hour ? hourName(Number(state.hour)) : 'All hours', state.group ? pretty(state.group) : 'All groups'].join(' · ')};
}
function signed(v, digits = 2) {
  if (v == null || !Number.isFinite(v)) return '—';
  return (v > 0 ? '+' : '') + money(v, digits);
}
function setBand(value) {
  state.band = value;
  if (state.hour !== '' && value && ((Number(state.hour) < 4) !== (value === 'Night'))) {
    state.hour = ''; el('hour').value = '';
  }
  render();
}
all('[data-band]').forEach(button => button.addEventListener('click', () => setBand(button.dataset.band)));
el('reset').onclick = () => {
  Object.assign(state, {band:'Night',city:'',week:'',hour:'',group:''});
  Object.keys(fields).forEach(key => { el(key).value = ''; });
  render();
};
function setSelect(key, value) {
  state[key] = state[key] === String(value) ? '' : String(value);
  el(key).value = state[key];
  render();
}
function cityChart() {
  const rows = rowsExcept('city');
  const values = [...new Set(rows.map(r=>r.city))].map(city => ({
    city, value:perOrder(rows.filter(r=>r.city===city),'contribution')
  })).filter(v=>v.value!==null).sort((a,b)=>a.value-b.value);
  if (!values.length) { el('cityBars').textContent = 'No deliveries for this selection.'; return; }
  const min = Math.min(0,...values.map(v=>v.value)), max = Math.max(0,...values.map(v=>v.value));
  const scale = v => 100*(v-min)/(max-min || 1), zero = scale(0);
  el('cityBars').innerHTML = values.map(({city,value}) => {
    const end=scale(value);
    return '<button class="city-row" data-city="'+city+'" aria-pressed="'+(state.city===city)+'"><span>'+city+
      '</span><span class="track"><i class="zero" style="left:'+zero+'%"></i><i class="fill '+(value<0?'neg':'')+
      '" style="left:'+Math.min(end,zero)+'%;width:'+Math.abs(end-zero)+'%"></i></span><span class="value">'+money(value,2)+'</span></button>';
  }).join('');
  all('[data-city]', el('cityBars')).forEach(button => button.onclick=()=>setSelect('city',button.dataset.city));
}
function hourChart() {
  const rows = rowsExcept('hour');
  const hours = Array.from({length:24},(_,h)=>h).filter(h => !state.band || (h<4)===(state.band==='Night'));
  const values = hours.map(h=>({h,value:perOrder(rows.filter(r=>r.hour===h),'contribution')}));
  if (!values.some(v=>v.value!==null)) { el('hourChart').textContent='No deliveries for this selection.'; return; }
  const min=Math.min(0,...values.map(v=>v.value||0)), max=Math.max(0,...values.map(v=>v.value||0));
  const scale=v=>100*(max-v)/(max-min || 1), zero=scale(0);
  el('hourChart').innerHTML = '<div class="hour-wrap"><div class="hour-grid" style="grid-template-columns:repeat('+hours.length+',minmax(0,1fr))">'+
    values.map(({h,value})=>{
      const end=scale(value||0), title=hourName(h)+' · '+money(value,2)+' per order';
      return '<button class="hour-col" data-hour="'+h+'" aria-label="'+title+'" title="'+title+'" aria-pressed="'+(state.hour===String(h))+'" '+(value===null?'disabled':'')+'>'+
        (value===null?'':'<i class="hour-bar '+(value<0?'neg':'')+'" style="top:'+Math.min(end,zero)+'%;height:'+Math.abs(end-zero)+'%"></i>')+'</button>';
    }).join('')+'<i class="hour-axis" style="top:'+zero+'%"></i></div><div class="hour-labels">'+
    '<span>'+hourName(hours[0])+'</span><span>'+hourName(hours[hours.length-1])+'</span></div></div>'+
    '<div class="chart-note">Hover or focus for values. Select an hour to filter.</div>';
  all('[data-hour]',el('hourChart')).forEach(button=>button.onclick=()=>setSelect('hour',button.dataset.hour));
}
function render() {
  const rows=rowsExcept(), snap=snapshot(rows), n=snap.orders;
  all('[data-band]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.band===state.band)));
  el('orders').textContent=number(n);
  el('gmv').textContent=money(sum(rows,'net_gmv'));
  el('aov').textContent=money(snap.aov,2);
  el('cm').textContent=money(snap.cm,2);
  el('cm').className=snap.cm<0?'negative':snap.cm>0?'positive':'';
  const chips=[state.band || 'All hours',state.city || 'All cities',state.week?'Week '+state.week:'All weeks',
    state.hour?hourName(Number(state.hour)):null,state.group?pretty(state.group):null].filter(Boolean);
  el('selection').innerHTML=chips.map(v=>'<span class="chip">'+v+'</span>').join('')+
    ((state.hour||state.group)?'<span class="notice">Some unallocated store costs may be excluded.</span>':'');
  cityChart(); hourChart();
  const onTime=n?100*sum(rows,'on_time_orders')/n:null;
  el('service').innerHTML=onTime===null?'<p class="muted">No deliveries.</p>':
    '<div class="service-number">'+onTime.toFixed(1)+'%</div><div class="progress"><i style="width:'+onTime+'%"></i></div>'+
    '<p class="muted">'+number(sum(rows,'on_time_orders'))+' of '+number(n)+' deliveries on time</p>';
  el('costs').innerHTML=[['Net revenue','net_revenue'],['Rider cost','rider_cost'],['Packaging','packaging_cost'],['Night store cost','store_cost'],['Contribution','contribution']]
    .map(([label,key])=>'<div class="cost-row"><span>'+label+'</span><b>'+money(sum(rows,key))+'</b></div>').join('');
  renderComparison(snap);
}
function renderComparison(current) {
  const box=el('comparison');
  box.hidden=!pinned;
  el('pin').setAttribute('aria-pressed',String(!!pinned));
  el('pin').textContent=pinned?'Replace pin':'Pin comparison';
  if (!pinned) return;
  const change=current.cm==null || pinned.cm==null ? null : current.cm-pinned.cm;
  box.innerHTML='<div><b>Pinned selection</b><br><span class="muted">'+pinned.label+'</span></div>'+
    '<div>'+number(pinned.orders)+' orders · '+money(pinned.cm,2)+' / order</div>'+
    '<div>Current difference <b>'+signed(change)+'</b> / order</div><button class="text-btn" id="unpin">Clear pin</button>';
  el('unpin').onclick=()=>{pinned=null;renderComparison(current);};
}
el('pin').onclick=()=>{pinned=snapshot(rowsExcept());renderComparison(pinned);};
el('export').onclick=()=>{
  const rows=rowsExcept();
  const keys=['city','week','hour','band','experiment_group','orders','gmv','net_gmv','net_revenue','rider_cost','packaging_cost','store_cost','on_time_orders','contribution'];
  const csv=[keys.join(','),...rows.map(row=>keys.map(key=>String(row[key]??'').replaceAll('"','""')).map(v=>'"'+v+'"').join(','))].join('\n');
  const url=URL.createObjectURL(new Blob([csv],{type:'text/csv;charset=utf-8'}));
  const link=document.createElement('a');link.href=url;link.download='night-owl-selection.csv';link.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
};

function experiment() {
  const e=data.experiment, freq=e.night_orders_per_assigned_user, conv=e.conversion_to_at_least_one_night_order;
  const aov=e.night_order_gmv_aov, cm=e.night_variable_contribution_margin_per_assigned_user;
  const cards=[
    ['Night order frequency','+'+freq.percent_lift.toFixed(1)+'%',freq.treatment_mean.toFixed(3)+' vs '+freq.control_mean.toFixed(3)+' orders / user'],
    ['Conversion',signedPercent(100*conv.difference)+' pp',(100*conv.treatment_mean).toFixed(2)+'% vs '+(100*conv.control_mean).toFixed(2)+'%'],
    ['Night AOV',signed(aov.difference),money(aov.treatment_mean,2)+' vs '+money(aov.control_mean,2)],
    ['Variable margin / user',signed(cm.difference),money(cm.treatment_mean,2)+' vs '+money(cm.control_mean,2)]
  ];
  el('experimentCards').innerHTML=cards.map(([label,value,sub])=>'<article class="experiment-card"><span>'+label+'</span><strong>'+value+'</strong><small>'+sub+'</small></article>').join('');
  const lo=Math.min(0,...data.weekly.map(w=>w.ci95_low)), hi=Math.max(0,...data.weekly.map(w=>w.ci95_high));
  const scale=v=>100*(v-lo)/(hi-lo||1);
  el('weekly').innerHTML=data.weekly.map(w=>
    '<button class="week-row" data-week="'+w.week_index+'" aria-pressed="'+(selectedWeek===w.week_index)+'"><span>Week '+w.week_index+
    '</span><span class="ci-track"><i class="ci-zero" style="left:'+scale(0)+'%"></i><i class="ci-line" style="left:'+scale(w.ci95_low)+'%;width:'+(scale(w.ci95_high)-scale(w.ci95_low))+
    '%"></i><i class="ci-dot" style="left:'+scale(w.difference)+'%"></i></span><b>'+(w.difference>0?'+':'')+w.difference.toFixed(3)+'</b></button>'
  ).join('');
  all('[data-week]',el('weekly')).forEach(b=>b.onclick=()=>{selectedWeek=Number(b.dataset.week);experiment();});
  const w=data.weekly.find(w=>w.week_index===selectedWeek);
  el('weekDetail').textContent='Week '+w.week_index+' · '+w.week_start_ist+' to '+w.week_end_exclusive_ist+
    ' (end exclusive). Difference '+w.difference.toFixed(4)+' orders per user, 95% CI '+w.ci95_low.toFixed(4)+' to '+w.ci95_high.toFixed(4)+'.';
}
function signedPercent(v) { return (v>0?'+':'')+v.toFixed(2); }
function navigate(page, updateHash=true) {
  if (!['overview','experiment','methods'].includes(page)) page='overview';
  activePage=page;
  all('.page').forEach(section=>{section.hidden=section.id!==page;});
  all('.nav [data-tab]').forEach(b=>b.dataset.tab===page?b.setAttribute('aria-current','page'):b.removeAttribute('aria-current'));
  if(updateHash && location.hash!=='#'+page) history.pushState(null,'','#'+page);
}
all('[data-tab]').forEach(b=>b.onclick=()=>navigate(b.dataset.tab));
window.addEventListener('popstate',()=>navigate(location.hash.slice(1),false));
window.addEventListener('hashchange',()=>navigate(location.hash.slice(1),false));
el('theme').onclick=()=>{
  const theme=document.documentElement.dataset.theme==='dark'?'light':'dark';
  document.documentElement.dataset.theme=theme;
  try{localStorage.setItem('night-owl-theme',theme);}catch{}
};
try{document.documentElement.dataset.theme=localStorage.getItem('night-owl-theme')||'light';}catch{}
navigate(location.hash.slice(1),false);
render();experiment();
