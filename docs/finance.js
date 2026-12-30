// Finance tab and interconnection queue. Reference figures checked 30 Dec 2026.
let money=[];
const SRC={
  bnef:["BNEF cost survey 2026","https://about.bnef.com/insights/commodities/energy-storage-costs-2026/"],
  nrel:["NREL 2025 projections, as summarised by Caspr","https://www.caspr.ai/blog/why-do-battery-storage-cost-forecasts-disagree"],
  lbnl:["Berkeley Lab, Queued Up 2026","https://emp.lbl.gov/sites/default/files/2026-06/Queued%20Up%202026%20Edition.pdf"],
  iq:["interconnectionqueues.com","https://interconnectionqueues.com/"],
  glint:["Glint Solar","https://www.glintsolar.com/resources/everything-you-need-to-know-about-developing-battery-energy-storage-systems-bess"]};
const cite=(v,...k)=>k.forEach(x=>{const a=el("a","Source: "+SRC[x][0],el("div","",v));a.href=SRC[x][1];a.target="_blank";a.rel="noopener"});
function plot(v,head,config){
  const box=el("div","",v,"item");box.style.cursor="default";el("b",head,box);
  if(!window.Chart){el("p","Charts need an internet connection.",box);return}
  const wrap=el("div","",box);wrap.style.cssText="position:relative;height:240px";
  config.options={maintainAspectRatio:false,...config.options};money.push(new Chart(el("canvas","",wrap),config));
}
const bar=(labels,sets,extra={})=>({type:"bar",data:{labels,datasets:sets.map(([label,d,c])=>({label,data:d,backgroundColor:c}))},options:extra});
views.Finance=v=>{
  money.forEach(c=>c.destroy());money=[];
  el("h3","CAPEX estimator",v);
  const row=el("div","",v,"row"),input=(label,val)=>{const w=el("label",label+" ",row),i=el("input","",w);i.type="number";i.min=0;i.value=val;i.style.width="90px";return i};
  const mw=input("MW",100),hrs=input("Hours",4),price=input("US$/kWh",125),out=el("div","",v,"kpis");
  const calc=()=>{const total=mw.value*hrs.value*price.value/1000;out.replaceChildren();
    [["Total, US$ million",total],["Battery cabinets",total*210/334],["Everything else",total*124/334]].forEach(([l,n])=>{const c=el("div","",out);el("b",n.toFixed(1),c);el("span",l,c)})};
  [mw,hrs,price].forEach(i=>i.oninput=calc);calc();
  el("p","The split uses NREL's US model (US$210 of US$334/kWh is battery cabinets). Other countries differ. Enter your own price: turnkey prices exclude some project costs.",v);
  plot(v,"Four-hour turnkey cost BNEF expects by 2036 (US$/kWh)",bar(["China","India","Europe","US"],[["2036",[48,71,90,126],"#0f7c80"]]));
  el("p","BNEF 2026 global average turnkey price: US$109/kWh (2 h: 110, 4 h: 108). US figure assumes Chinese-sourced batteries.",v);cite(v,"bnef");
  plot(v,"US installed four-hour cost projection (2024 US$/kWh)",bar(["2024 actual","2030 low","2030 mid","2030 high"],[["US$/kWh",[334,207,279,354],"#f2a541"]]));
  el("p","NREL's installed cost is not comparable with BNEF's turnkey price: it covers more.",v);cite(v,"nrel");
  el("h3","Investment reported in tracked deals",v);
  const deals=data.filter(p=>p.capex);
  if(!deals.length)el("p","None captured yet. New scans and enrichment add it when an article states it.",v);
  deals.forEach(p=>{el("div",`${title(p)}: ${p.capex}`,v);card(p,v)});
  if(deals.length)el("p","A reported investment may include solar, grid works or financing, so check before comparing.",v);
};
const analysis=views.Analysis;
views.Analysis=v=>{
  analysis(v);money.forEach(c=>c.destroy());money=[];
  el("h3","Interconnection queue (reference data, not from your deals)",v);
  plot(v,"US storage waiting to connect, end 2025 (GW)",bar(["All US","ERCOT"],[["GW",[749,165],"#0f7c80"]]));
  el("p","Historically only about 13% of queued capacity (all technologies) has been built, so a queue is not a pipeline forecast.",v);cite(v,"lbnl","iq");
  plot(v,"Germany battery connection requests, 2025 (GW)",bar(["Applications","Confirmed commitments"],[["GW",[720,78],"#5b6ee1"]]));
  el("p","Italy: 316.6 GW of connection requests at 30 June 2026, 4% with firm contracts, 74% in the south and islands. This covers more than batteries.",v);cite(v,"glint");
};
