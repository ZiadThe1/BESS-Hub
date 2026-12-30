// Calendar, revenue indicators, digest and company profiles
(()=>{
const get=u=>fetch(u).then(r=>r.ok?r.json():null).catch(()=>null);
let events=[],prices={},company="",zone="",line;
const nav=document.getElementById("nav");nav.style.overflowX="auto";
const st=el("style","#nav button{flex:1 0 auto;padding:14px 12px}",document.body);
const anchor=(t,u,p)=>{if(/^https?:/.test(u)){const a=el("a",t,p);a.href=u;a.target="_blank";a.rel="noopener"}};
views.Calendar=v=>{
  el("h3","Upcoming tenders and auctions",v);
  const today=new Date().toISOString().slice(0,10),next=events.filter(e=>e.date>=today);
  if(!next.length)el("p","No dated events captured yet.",v);
  next.forEach(e=>{const c=el("div","",v,"item");el("b",`${e.date}, ${e.market}`,c);el("small",`${e.event}. In ${Math.ceil((Date.parse(e.date)-Date.now())/864e5)} days.`,c);anchor("Confirm in source",e.url,c)});
};
views.Revenue=v=>{
  el("h3","Day-ahead price spreads, Europe",v);
  const zones=Object.keys(prices);
  if(!zones.length)return el("p","No price data yet. Run src/extras.py.",v);
  zone=zone||zones[0];const s=el("select","",v);zones.forEach(z=>el("option",z,s));s.value=zone;s.onchange=()=>{zone=s.value;draw()};
  const months=Object.keys(prices[zone]),box=el("div","",v,"item");box.style.cssText="height:260px;position:relative";
  line?.destroy();
  if(window.Chart)line=new Chart(el("canvas","",box),{type:"line",data:{labels:months,datasets:[0,1].map(i=>({label:(i?4:2)+"-hour spread, EUR/MWh",data:months.map(m=>prices[zone][m][i]),borderColor:i?"#f2a541":"#0f7c80"}))},options:{maintainAspectRatio:false}});
  el("p","Monthly average of each day's highest minus lowest price hours (UTC days). This is a perfect-foresight indicator before losses, fees and ancillary income, not expected revenue. Current month is partial.",v);
  anchor("Data: energy-charts.info, Bundesnetzagentur | SMARD.de, CC BY 4.0","https://energy-charts.info",v);
};
function digest(){
  const since=new Date(Date.now()-7*864e5).toISOString().slice(0,10),today=new Date().toISOString().slice(0,10);
  const fresh=data.filter(p=>(p.announced||p.date_added)>=since);
  const out=[`BESS weekly digest, ${today}`,"",`NEW DEALS (${fresh.length})`];
  fresh.slice(-15).forEach(p=>out.push(`- ${title(p)}${p.country?", "+p.country:""}${p.mwh?", "+p.mwh+" MWh":""}: ${p.source_url}`));
  out.push("","UPCOMING DATES");events.filter(e=>e.date>=today).slice(0,8).forEach(e=>out.push(`- ${e.date} ${e.market}: ${e.event}`));
  out.push("","RULES AND TENDERS IN THE NEWS");news.slice(0,8).forEach(n=>out.push(`- ${n.title}`));
  out.push("","AI-collected from news. Verify before relying on it.");return out.join("\n");
}
views.Digest=v=>{
  const text=digest(),b=el("div","",v,"row");
  el("button","Copy",b).onclick=e=>navigator.clipboard.writeText(text).then(()=>e.target.textContent="Copied");
  el("button","Download",b).onclick=()=>file("bess-digest.txt",text);
  el("pre",text,v).style.cssText="white-space:pre-wrap;overflow-wrap:anywhere;background:var(--card);padding:12px";
};
const companies=views.Companies;
views.Companies=v=>{
  const names=[...new Set(data.map(p=>p.developer).filter(Boolean))].sort();
  const s=el("select","",v);el("option","Company profile: choose",s).value="";names.forEach(n=>el("option",n,s));s.value=company;s.onchange=()=>{company=s.value;draw()};
  if(!names.includes(company))return companies(v);
  const list=data.filter(p=>p.developer===company).sort((a,b)=>(b.announced||"").localeCompare(a.announced||""));
  const uniq=k=>[...new Set(list.map(p=>p[k]).filter(Boolean))].join(", ")||"Not reported";
  el("h3",company,v);
  [["Tracked entries",list.length],["Reported MWh",list.filter(p=>p.type!=="Tender"&&p.status!=="M&A").reduce((t,p)=>t+(p.mwh||0),0)],["Markets",uniq("country")],["Battery suppliers",uniq("battery_supplier")],["Offtakers",uniq("offtaker")],["Revenue models",uniq("revenue_model")]].forEach(([k,x])=>el("div",`${k}: ${x}`,v));
  anchor("Search latest news","https://news.google.com/search?q="+encodeURIComponent(company+" battery storage"),v);
  el("h3","Projects, newest first",v);list.forEach(p=>card(p,v));
};
const markets_=views.Markets;
views.Markets=v=>{
  if(!ZONES[country])return markets_(v);
  const old=data;data=old.filter(p=>ZONES[country].test([p.grid_zone,p.headline].join(" "))).map(p=>({...p,country}));
  markets_(v);data=old;
};
Promise.all([get("data/calendar.json"),get("data/spreads.json")]).then(([a,b])=>{events=a||[];prices=b||{};draw()});
})();
