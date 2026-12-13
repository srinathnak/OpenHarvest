"use strict";
(()=>{
const $=id=>document.getElementById(id),data=globalThis.OpenHarvestAtlas,geo=globalThis.OpenHarvestMap;
const fmt=new Intl.NumberFormat("en"),n=x=>fmt.format(x),ns="http://www.w3.org/2000/svg",PAGE=25;
const colors=["#dce2e5","#ffe79a","#a4cda8","#448b5d","#1d3a8a"];
let selected=null,page=0,matched=[],paths=[];
function el(tag,text,cls){const e=document.createElement(tag);if(text!==undefined)e.textContent=text;if(cls)e.className=cls;return e;}
function svg(tag,attrs){const e=document.createElementNS(ns,tag);for(const [k,v] of Object.entries(attrs))e.setAttribute(k,String(v));return e;}
function count(a,mode=$("atlas-mode").value){const c=data.coverage[a];return mode==="cereal"?Object.values(c.annual_cereal).reduce((a,b)=>a+b,0):c[mode];}
function boundaries(){return $("atlas-mode").value==="cereal"?[1,10,50,100]:[1,1000,10000,30000];}
function color(value){if(value===null)return colors[0];if(!value)return colors[0];const b=boundaries();return colors[value>=b[3]?4:value>=b[2]?3:value>=b[1]?2:1];}
function updateMap(){
  for(const p of paths){const a=p.getAttribute("data-area");const v=a?count(a):null;p.setAttribute("fill",color(v));p.classList.toggle("selected",a===selected);p.querySelector("title").textContent=p.getAttribute("data-name")+": "+(a?n(v)+" records":"Unmatched boundary or no source area");}
  const b=boundaries(),labels=["No matched records","1–"+n(b[1]-1),n(b[1])+"–"+n(b[2]-1),n(b[2])+"–"+n(b[3]-1),n(b[3])+"+"];
  $("atlas-legend").replaceChildren(...labels.map((text,i)=>{const box=el("span"),swatch=el("i");swatch.style.backgroundColor=colors[i];box.append(swatch,el("span",text));return box;}));
}
function map(){
  const root=svg("svg",{viewBox:"0 0 720 360",role:"img","aria-label":"Interactive map of matched source area coverage. Use the searchable area table for keyboard access."});
  const codes=new Map(),names=new Map();
  for(const [a,v] of Object.entries(data.areas)){if(v.m49){if(codes.has(v.m49))codes.set(v.m49,null);else codes.set(v.m49,a);}if(names.has(v.name))names.set(v.name,null);else names.set(v.name,a);}
  const aliases={"United States of America":"United States of America","United Kingdom":"United Kingdom of Great Britain and Northern Ireland","United Republic of Tanzania":"United Republic of Tanzania","Russia":"Russian Federation","South Korea":"Republic of Korea","North Korea":"Democratic People's Republic of Korea","Czech Republic":"Czechia","Vietnam":"Viet Nam","Laos":"Lao People's Democratic Republic","Iran":"Iran (Islamic Republic of)","Syria":"Syrian Arab Republic","Bolivia":"Bolivia (Plurinational State of)","Venezuela":"Venezuela (Bolivarian Republic of)","Moldova":"Republic of Moldova","Taiwan":"China, Taiwan Province of"};
  for(const g of geo.features){let a=g.iso?codes.get(g.iso):null;if(!a)a=names.get(g.name)||names.get(aliases[g.name]);const p=svg("path",{d:g.path,"data-name":g.name});if(a){p.setAttribute("data-area",a);p.addEventListener("click",()=>select(a));}p.append(svg("title",{}));root.append(p);paths.push(p);}
  $("atlas-map").append(root);updateMap();
}
function select(a){
  selected=a;const c=data.coverage[a],area=data.areas[a];
  $("atlas-detail-title").textContent=area.name;
  const list=el("dl");
  const rows=[["Archive records",n(c.count)],["First / last year",c.first+"–"+c.last],["Distinct item codes",n(c.items)],["Annual records",n(c.annual)],["Monthly records",n(c.monthly)],["Price index records",n(c.elements["5539"]||0)],...(c.price_years?[["Actual price years (LCU)",c.price_years["5530"]?c.price_years["5530"].join("–"):"None"]]:[]),["Local currency cereal prices",n(c.annual_cereal["5530"]||0)],["Standard local currency cereal prices",n(c.annual_cereal["5531"]||0)],["USD cereal prices",n(c.annual_cereal["5532"]||0)],...(c.historical_cereal?[["Historical fallback price records",n(Object.values(c.historical_cereal).reduce((x,y)=>x+y,0))]]:[])];
  for(const [k,v] of rows){const d=el("div");d.append(el("dt",k),el("dd",v));list.append(d);}
  const years=el("div",undefined,"atlas-years");
  for(let y=c.first;y<=c.last;y++){const span=el("span",String(y),c.years[String(y)]?"":"gap");span.title=c.years[String(y)]?n(c.years[String(y)])+" records":"No records in this snapshot";years.append(span);}
  $("atlas-detail").replaceChildren(list,el("p","Years represented (pale grey = gap)", "muted"),years);if(area.m49==="356"||area.m49==="826"){const note=el("p",undefined,"muted");note.append(document.createTextNode("National data tools: "));const link=el("a",area.m49==="356"?"AGMARKNET mandi wholesale prices ↗":"UK Defra agricultural price indices ↗");link.href=area.m49==="356"?"market-watch.html?source=mandi":"market-watch.html?source=uk";note.append(link);if(area.m49==="356"){const msp=el("a","India MSP schedules ↗");msp.href="market-watch.html?source=msp";note.append(document.createTextNode(" · "),msp);}$("atlas-detail").append(note);}
  const link=$("atlas-explore");link.href="crop-explorer.html?area="+encodeURIComponent(a);link.hidden=false;link.textContent=count(a,"cereal")?"Explore cereal prices ↗":"View selected-price availability ↗";
  updateMap();
}
function table(){
  const q=$("atlas-search").value.trim().toLowerCase();
  matched=Object.keys(data.areas).filter(a=>{const name=data.areas[a].name.toLowerCase();return name.includes(q)||((q==="england"||q==="uk"||q==="great britain")&&name.includes("united kingdom"));}).sort((a,b)=>data.areas[a].name.localeCompare(data.areas[b].name));
  const max=Math.max(0,Math.ceil(matched.length/PAGE)-1);page=Math.min(max,Math.max(0,page));
  $("atlas-match-count").textContent=n(matched.length)+" source areas"+(q==="england"?" · England is part of the UK; these are UK-wide records.":"");
  $("atlas-rows").replaceChildren(...matched.slice(page*PAGE,(page+1)*PAGE).map(a=>{const tr=el("tr"),th=el("th");th.scope="row";const button=el("button",data.areas[a].name);button.type="button";button.addEventListener("click",()=>select(a));th.append(button);tr.append(th,el("td",n(count(a))),el("td",String(data.coverage[a].last)));return tr;}));
  $("atlas-page").textContent="Page "+(page+1)+" of "+(max+1);$("atlas-prev").disabled=page===0;$("atlas-next").disabled=page>=max;
}
try{
 if(!data||!geo)throw Error("Published coverage is awaiting verified extraction.");
 const areas=Object.keys(data.areas);
 if(!areas.length||areas.some(a=>!data.coverage[a]||!Number.isInteger(data.coverage[a].count))||areas.reduce((s,a)=>s+data.coverage[a].count,0)!==data.source_records_examined)throw Error("Coverage totals do not reconcile.");
 const cereal=areas.filter(a=>count(a,"cereal")>0).length;
 $("atlas-status").textContent="Verified archive coverage · "+n(areas.length)+" area codes · "+n(cereal)+" with selected annual cereal prices. Area codes are not necessarily sovereign countries.";
 for(const [v,l] of [[n(data.source_records_examined),"Archive observations"],[n(areas.length),"Source area codes"],[n(cereal),"Areas with selected cereals"]]){const d=el("div");d.append(el("strong",v),el("span",l));$("atlas-metrics").append(d);}
 $("atlas-provenance").textContent="FAO. "+data.source.catalogue_revision.slice(0,4)+". FAOSTAT: Agricultural Producer Prices (PP). Accessed "+data.source.retrieved_utc.slice(0,10)+". https://www.fao.org/faostat/en/#data/PP. Licence: CC-BY-4.0, subject to FAO terms and third-party exceptions.";
 $("atlas-hash").textContent=data.source.archive_sha256;
 $("atlas-content").hidden=false;map();table();
 const india=areas.find(a=>data.areas[a].name==="India");select(india||matched[0]);
 $("atlas-search").addEventListener("input",()=>{page=0;table();});
 $("atlas-mode").addEventListener("change",()=>{updateMap();table();});
 $("atlas-prev").addEventListener("click",()=>{page--;table();});$("atlas-next").addEventListener("click",()=>{page++;table();});
}catch(e){$("atlas-content").hidden=true;$("atlas-status").textContent=String(e.message||e)+" No unverified coverage is displayed.";}
})();
