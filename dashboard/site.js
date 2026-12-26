const el = id => document.getElementById(id);
const all = (selector, root = document) => [...root.querySelectorAll(selector)];
const money = (v, digits = 0) => v == null || !Number.isFinite(v) ? '—' :
  new Intl.NumberFormat('en-IN', {style:'currency', currency:'INR', minimumFractionDigits:digits, maximumFractionDigits:digits}).format(v);
const number = v => new Intl.NumberFormat('en-IN', {maximumFractionDigits:0}).format(v);
const pretty = v => String(v).replaceAll('_',' ').replace(/\b\w/g, c => c.toUpperCase());
const hourName = h => h < 0 ? 'No orders' : String(h).padStart(2,'0') + ':00';
const cityColors = {Bengaluru:'#7864db', Mumbai:'#008fa8', Gurugram:'#d77a2c', Hyderabad:'#c34d86'};
const hourHue = h => h < 4 ? 275 - h * 28 : h < 11 ? 175 - (h-4) * 5 :
  h < 18 ? 140 - (h-11) * 14 : 42 - (h-18) * 13;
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
    return '<button class="city-row" data-city="'+city+'" style="--city-color:'+(cityColors[city]||'#087d77')+'" aria-pressed="'+(state.city===city)+'"><span class="city-label">'+city+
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
      return '<button class="hour-col" data-hour="'+h+'" style="--bar-hue:'+hourHue(h)+'" aria-label="'+title+'" title="'+title+'" aria-pressed="'+(state.hour===String(h))+'" '+(value===null?'disabled':'')+'>'+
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
    .map(([label,key])=>'<div class="cost-row" data-cost="'+key+'"><span>'+label+'</span><b>'+money(sum(rows,key))+'</b></div>').join('');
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
  drawWeeklyChart();
  showWeekDetail();
}
let weeklyChartWidth=0;
function selectChartWeek(index) {
  selectedWeek=index;
  all('[data-week]',el('weekly')).forEach(button=>{
    button.setAttribute('aria-pressed',String(Number(button.dataset.week)===index));
    if(Number(button.dataset.week)===index) {
      const guide=el('weekGuide');
      guide.setAttribute('x1',button.dataset.x);
      guide.setAttribute('x2',button.dataset.x);
    }
  });
  showWeekDetail();
}
function drawWeeklyChart() {
  const container=el('weekly');
  const width=Math.max(310,container.clientWidth||640);
  weeklyChartWidth=width;
  const height=300, left=48, right=20, top=20, bottom=43;
  const weeks=data.weekly;
  const low=Math.min(0,...weeks.map(w=>1000*w.ci95_low));
  const high=Math.max(0,...weeks.map(w=>1000*w.ci95_high));
  const step=10;
  const min=Math.floor(low/step)*step, max=Math.ceil(high/step)*step||step;
  const x=i=>left+i*(width-left-right)/(weeks.length-1||1);
  const y=v=>top+(max-v*1000)*(height-top-bottom)/(max-min||1);
  const point=(i,v)=>x(i).toFixed(2)+','+y(v).toFixed(2);
  const line=weeks.map((w,i)=>point(i,w.difference)).join(' ');
  const band=weeks.map((w,i)=>point(i,w.ci95_high)).concat(
    weeks.map((w,i)=>point(i,w.ci95_low)).reverse()).join(' ');
  const ticks=[];
  for(let v=min;v<=max;v+=step) {
    const yy=y(v/1000);
    ticks.push('<line class="'+(v===0?'chart-zero':'chart-grid')+'" x1="'+left+'" x2="'+(width-right)+'" y1="'+yy+'" y2="'+yy+'"/>'+
      '<text class="chart-tick" x="'+(left-9)+'" y="'+(yy+4)+'" text-anchor="end">'+(v>0?'+':'')+v+'</text>');
  }
  const labels=weeks.map((w,i)=>'<text class="chart-tick" x="'+x(i)+'" y="'+(height-15)+'" text-anchor="middle">'+
    (width<500?'W':'Week ')+w.week_index+'</text>').join('');
  const selected=weeks.findIndex(w=>w.week_index===selectedWeek);
  container.innerHTML='<div class="weekly-unit">Difference in night orders per 1,000 assigned customers</div>'+
    '<div class="weekly-plot" style="height:'+height+'px">'+
    '<svg viewBox="0 0 '+width+' '+height+'" width="100%" height="'+height+'" aria-hidden="true">'+
    '<defs><linearGradient id="weeklyBand" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#7864db" stop-opacity=".30"/>'+
    '<stop offset="100%" stop-color="#7864db" stop-opacity=".10"/></linearGradient></defs>'+
    ticks.join('')+'<polygon points="'+band+'" fill="url(#weeklyBand)"/>'+
    '<line id="weekGuide" class="chart-guide" x1="'+x(selected)+'" x2="'+x(selected)+'" y1="'+top+'" y2="'+(height-bottom)+'"/>'+
    '<polyline class="chart-line" points="'+line+'"/>'+labels+'</svg>'+
    weeks.map((w,i)=>'<button class="chart-point" data-week="'+w.week_index+'" data-x="'+x(i)+'" aria-label="Week '+w.week_index+
      ', '+(w.difference*1000).toFixed(1)+' difference in orders per 1,000 customers" aria-pressed="'+(w.week_index===selectedWeek)+
      '" style="left:'+(100*x(i)/width)+'%;top:'+y(w.difference)+'px"><span></span></button>').join('')+'</div>';
  all('[data-week]',container).forEach(button=>{
    button.onclick=()=>selectChartWeek(Number(button.dataset.week));
    button.onkeydown=event=>{
      if(event.key!=='ArrowLeft' && event.key!=='ArrowRight') return;
      event.preventDefault();
      const i=weeks.findIndex(w=>w.week_index===Number(button.dataset.week));
      const next=Math.max(0,Math.min(weeks.length-1,i+(event.key==='ArrowRight'?1:-1)));
      selectChartWeek(weeks[next].week_index);
      all('[data-week]',container)[next].focus();
    };
  });
}
if(typeof ResizeObserver!=='undefined') {
  const weeklyResize=new ResizeObserver(()=>{
    const width=el('weekly').clientWidth;
    if(width>0 && Math.max(310,width)!==weeklyChartWidth) drawWeeklyChart();
  });
  weeklyResize.observe(el('weekly'));
}
function showWeekDetail() {
  const w=data.weekly.find(row=>row.week_index===selectedWeek);
  const end=new Date(w.week_end_exclusive_ist+'T00:00:00Z');
  end.setUTCDate(end.getUTCDate()-1);
  const dateFormat=new Intl.DateTimeFormat('en-GB',{day:'numeric',month:'short',year:'numeric',timeZone:'UTC'});
  const dates=dateFormat.format(new Date(w.week_start_ist+'T00:00:00Z'))+' – '+dateFormat.format(end);
  const perThousand=v=>(1000*v).toFixed(1);
  const delta=1000*w.difference;
  const effect=Math.abs(delta)<0.05?'Almost no difference in night orders':
    Math.abs(delta).toFixed(1)+' '+(delta>0?'more':'fewer')+' night orders per 1,000 assigned customers';
  const range=v=>(v>0?'+':v<0?'−':'')+Math.abs(1000*v).toFixed(1);
  const crossesZero=w.ci95_low<=0 && w.ci95_high>=0;
  const interpretation=crossesZero?
    'The range includes zero, so this week does not show a clear difference between groups.':
    'The range stays '+(w.ci95_low>0?'above':'below')+' zero, suggesting '+(w.ci95_low>0?'more':'fewer')+' night orders with free delivery this week.';
  el('weekDetail').innerHTML=
    '<div class="week-detail-head"><span class="kicker">Selected week</span><span>'+dates+' · IST</span></div>'+
    '<h3>Week '+w.week_index+' · '+effect+'</h3>'+
    '<div class="week-detail-stats"><div><small>Free delivery</small><b>'+perThousand(w.orders_per_user_free_delivery)+
    '</b><span>orders / 1,000 customers</span></div><div><small>Control</small><b>'+perThousand(w.orders_per_user_control)+
    '</b><span>orders / 1,000 customers</span></div></div>'+
    '<p><b>How certain is this?</b> The estimated 95% range is '+range(w.ci95_low)+' to '+range(w.ci95_high)+
    ' orders per 1,000 customers. '+interpretation+'</p>'+
    '<small>Each group includes all assigned customers, including those who placed no night orders.</small>';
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

// The glow is decorative and never intercepts chart clicks or touch scrolling.
const glowTargets = '.hero, .card, .kpi, .filter-box, .experiment-card, .detail-box, .method-list details, .comparison, .city-row, .hour-col, .week-row';
const glowSurfaces = '.hero, .card, .kpi, .filter-box, .experiment-card, .detail-box, .method-list details, .comparison';
const glowTimers = new WeakMap();
function moveGlow(event) {
  const targets = new Set([event.target.closest(glowTargets), event.target.closest(glowSurfaces)]);
  targets.forEach(target => {
    if (!target) return;
    const rect = target.getBoundingClientRect();
    target.style.setProperty('--glow-x', (event.clientX-rect.left)+'px');
    target.style.setProperty('--glow-y', (event.clientY-rect.top)+'px');
    target.classList.add('glow-on');
    clearTimeout(glowTimers.get(target));
    if (event.pointerType !== 'mouse') {
      glowTimers.set(target, setTimeout(()=>target.classList.remove('glow-on'), 900));
    }
  });
}
document.addEventListener('pointermove', moveGlow, {passive:true});
document.addEventListener('pointerdown', moveGlow, {passive:true});
document.addEventListener('pointerout', event=>{
  if (event.pointerType!=='mouse') return;
  new Set([event.target.closest(glowTargets), event.target.closest(glowSurfaces)]).forEach(target=>{
    if (target && !target.contains(event.relatedTarget)) target.classList.remove('glow-on');
  });
}, {passive:true});

const magneticAnchor = document.querySelector('.magnetic-anchor');
const finePointer = window.matchMedia('(hover: hover) and (pointer: fine)');
const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
function resetMagnet() {
  magneticAnchor.style.setProperty('--magnet-x','0px');
  magneticAnchor.style.setProperty('--magnet-y','0px');
  magneticAnchor.classList.remove('is-attracted');
}
document.addEventListener('pointermove', event=>{
  if (event.pointerType!=='mouse' || !finePointer.matches || reducedMotion.matches ||
      activePage!=='overview') return resetMagnet();
  const rect=magneticAnchor.getBoundingClientRect();
  const dx=event.clientX-(rect.left+rect.width/2);
  const dy=event.clientY-(rect.top+rect.height/2);
  const distance=Math.hypot(dx,dy);
  const reach=145;
  if (distance>=reach) return resetMagnet();
  const pull=.42*(1-distance/reach);
  magneticAnchor.style.setProperty('--magnet-x',(dx*pull).toFixed(2)+'px');
  magneticAnchor.style.setProperty('--magnet-y',(dy*pull).toFixed(2)+'px');
  magneticAnchor.classList.add('is-attracted');
}, {passive:true});
document.addEventListener('pointerleave',resetMagnet);
window.addEventListener('blur',resetMagnet);
reducedMotion.addEventListener('change',resetMagnet);
finePointer.addEventListener('change',resetMagnet);

// Methodology exhibits
const methodNames = ['Time and scope','Data cleaning','Unit economics','Experiment','Reproduce'];
let methodIndex = 0;
el('methodSteps').innerHTML = methodNames.map((name,i)=>
  '<button class="method-step" data-step="'+i+'" aria-label="Step '+(i+1)+': '+name+'"><span class="step-number">'+
  String(i+1).padStart(2,'0')+'</span><span class="step-name">'+name+'</span></button>').join('');
function showMethod(index) {
  methodIndex = Math.max(0,Math.min(methodNames.length-1,index));
  all('[data-method]').forEach(panel=>{panel.hidden=Number(panel.dataset.method)!==methodIndex;});
  all('[data-step]',el('methodSteps')).forEach(button=>{
    if(Number(button.dataset.step)===methodIndex) button.setAttribute('aria-current','step');
    else button.removeAttribute('aria-current');
  });
  el('methodProgress').textContent='Step '+(methodIndex+1)+' of '+methodNames.length;
  el('methodProgressBar').style.width=(100*(methodIndex+1)/methodNames.length)+'%';
  el('methodPosition').textContent=(methodIndex+1)+' / '+methodNames.length;
  el('methodPrev').disabled=methodIndex===0;
  el('methodNext').textContent=methodIndex===methodNames.length-1?'Back to start':'Next →';
}
all('[data-step]',el('methodSteps')).forEach(button=>{
  button.onclick=()=>showMethod(Number(button.dataset.step));
  button.onkeydown=event=>{
    const offsets={ArrowDown:1,ArrowRight:1,ArrowUp:-1,ArrowLeft:-1};
    let next;
    if(event.key in offsets) next=Math.max(0,Math.min(4,methodIndex+offsets[event.key]));
    else if(event.key==='Home') next=0;
    else if(event.key==='End') next=4;
    else return;
    event.preventDefault(); showMethod(next);
    all('[data-step]',el('methodSteps'))[next].focus();
  };
});
el('methodPrev').onclick=()=>showMethod(methodIndex-1);
el('methodNext').onclick=()=>showMethod(methodIndex===4?0:methodIndex+1);
showMethod(0);

function updateTimeExhibit() {
  const hour=Number(el('sourceHour').value);
  const minutes=hour*60+(el('timeZone').value==='UTC'?330:0);
  const local=minutes%1440;
  const clock=String(Math.floor(local/60)).padStart(2,'0')+':'+String(local%60).padStart(2,'0');
  el('sourceHourLabel').textContent=String(hour).padStart(2,'0')+':00';
  el('timeResult').textContent=clock+' IST · '+(local<240?'Night':'Day')+
    (minutes>=1440?' · Next local date':' · Same local date');
}
el('sourceHour').oninput=updateTimeExhibit;
el('timeZone').onchange=updateTimeExhibit;
updateTimeExhibit();

const audit=data.audit;
const auditStages=[
  ['Raw rows',audit.raw_rows,'All source order rows, including repeated and test records.'],
  ['Exact deduplication',audit.raw_rows-audit.exact_duplicate_rows_removed,
    number(audit.exact_duplicate_rows_removed)+' identical rows removed.'],
  ['Semantic deduplication',audit.rows_after_deduplication,
    number(audit.semantic_duplicate_rows_removed)+' mirrored rows removed after normalization.'],
  ['Exclude tests',audit.rows_after_test_removal,
    number(audit.test_rows_removed)+' test rows removed from the deduplicated data.'],
  ['Delivered orders',audit.clean_status_counts.DELIVERED,
    number(audit.clean_status_counts.REFUNDED)+' refunded and '+number(audit.clean_status_counts.CANCELLED)+
    ' cancelled orders remain in the clean data. Delivered orders form the delivery denominator.']
];
function showAuditStage(index) {
  all('[data-audit]',el('auditSteps')).forEach(button=>{
    button.setAttribute('aria-pressed',String(Number(button.dataset.audit)===index));
  });
  el('auditDetail').textContent=auditStages[index][0]+' · '+auditStages[index][2];
}
el('auditSteps').innerHTML=auditStages.map(([label,count],i)=>
  '<button class="audit-step" data-audit="'+i+'" style="--step-hue:'+(255-i*28)+'"><span>'+label+
  '</span><span class="audit-track"><i style="width:'+(100*count/audit.raw_rows)+'%"></i></span><b>'+
  number(count)+'</b></button>').join('');
all('[data-audit]',el('auditSteps')).forEach(button=>button.onclick=()=>showAuditStage(Number(button.dataset.audit)));
showAuditStage(0);

const economics=data.economics;
const nightOrderCount=sum(data.metrics.filter(row=>row.band==='Night'),'orders');
const baseStoreCost=economics.night_fixed_store_cost_total_inr/economics.night_store_nights_included;
function updateCostExhibit() {
  const cost=Number(el('storeCost').value);
  const nights=economics.night_store_nights_included;
  const variable=economics.night_variable_contribution_total_inr;
  const margin=(variable-nights*cost)/nightOrderCount;
  el('storeCostLabel').textContent=money(cost);
  el('scenarioMargin').textContent=signed(margin);
  el('breakEven').textContent=money(variable/nights,2);
  el('scenarioNote').textContent=number(nights)+' store nights · '+number(nightOrderCount)+
    ' delivered night orders · supplied cost '+money(baseStoreCost)+' per store night.';
}
el('storeCost').oninput=updateCostExhibit;
el('resetCost').onclick=()=>{el('storeCost').value=String(baseStoreCost);updateCostExhibit();};
updateCostExhibit();

const outcomeOptions=[
  ['night_orders_per_assigned_user','Order frequency','frequency'],
  ['conversion_to_at_least_one_night_order','Conversion','percent'],
  ['night_order_gmv_aov','Average order value','money'],
  ['night_variable_contribution_margin_per_assigned_user','Variable margin','money']
];
function showOutcome(index) {
  const [key,label,kind]=outcomeOptions[index];
  const result=data.experiment[key];
  const format=v=>kind==='percent'?(100*v).toFixed(2)+'%':
    kind==='frequency'?v.toFixed(3):money(v,2);
  const diff=v=>kind==='percent'?signedPercent(100*v)+' pp':
    kind==='frequency'?(v>0?'+':'')+v.toFixed(3):signed(v);
  const max=Math.max(result.treatment_mean,result.control_mean,0.000001);
  all('[data-outcome]',el('methodMetrics')).forEach(button=>
    button.setAttribute('aria-pressed',String(Number(button.dataset.outcome)===index)));
  el('methodEffect').innerHTML=
    [['Free delivery',result.treatment_mean,170],['Control',result.control_mean,260]].map(([name,value,hue])=>
      '<div class="effect-row" style="--step-hue:'+hue+'"><span>'+name+'</span><span class="effect-track"><i style="width:'+
      (100*value/max)+'%"></i></span><b>'+format(value)+'</b></div>').join('')+
    '<p><b>'+label+' difference '+diff(result.difference)+'</b><br>95% CI '+diff(result.ci95_low)+
    ' to '+diff(result.ci95_high)+' · Free delivery minus control</p>';
}
el('methodMetrics').innerHTML=outcomeOptions.map(([,label],i)=>
  '<button data-outcome="'+i+'">'+label+'</button>').join('');
all('[data-outcome]',el('methodMetrics')).forEach(button=>button.onclick=()=>showOutcome(Number(button.dataset.outcome)));
showOutcome(0);

navigate(location.hash.slice(1),false);
render();experiment();
