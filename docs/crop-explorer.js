"use strict";
(()=>{
const $=id=>document.getElementById(id),core=globalThis.OpenHarvestCrop,lab=globalThis.OpenHarvestLab;
const svgNS="http://www.w3.org/2000/svg",number=new Intl.NumberFormat("en",{maximumFractionDigits:2});
let data=null,current=null,busy=false;
const bundled=globalThis.OpenHarvestCropData;
let initialArea=new URLSearchParams(location.search).get('area');
function el(tag,text,cls){const e=document.createElement(tag);if(text!==undefined)e.textContent=text;if(cls)e.className=cls;return e;}
function svg(tag,attrs,text){const e=document.createElementNS(svgNS,tag);for(const [k,v] of Object.entries(attrs))e.setAttribute(k,String(v));if(text!==undefined)e.textContent=text;return e;}
function options(id,entries,value){const target=$(id);target.replaceChildren(...entries.map(([v,label])=>{const o=el("option",label);o.value=String(v);return o;}));if(entries.some(([v])=>String(v)===String(value)))target.value=String(value);target.disabled=!entries.length;}
function metric(value,label){const e=el("div");e.append(el("strong",value),el("span",label));$("crop-metrics").append(e);}
function selectedOptions(){
  const areas=Object.entries(data.areas).sort((a,b)=>a[1].localeCompare(b[1]));
  const prior=initialArea||$("area").value||data.observations[0][0];options("area",areas,prior);
  initialArea=null;items();
}
function noSeries(message){
  current=null;$("crop-results").hidden=true;
  $("series-unavailable").textContent=message;$("series-unavailable").hidden=false;
  for(const id of ["currency","first-year","last-year"])options(id,[]);
}
function items(){
  const a=$("area").value;
  const values=[...new Set(data.observations.filter(r=>r[0]===a).map(r=>r[1]))].map(i=>[i,data.items[i]]).sort((a,b)=>a[1].localeCompare(b[1]));
  options("item",values,$("item").value);
  if(!values.length){noSeries("No matching annual wheat, rice or maize prices in this published selection for "+data.areas[a]+". See Harvest Atlas for broader source coverage or import another CSV.");return;}
  currencies();
}
function currencies(){
  const a=$("area").value,i=$("item").value;
  const available=new Set(data.observations.filter(r=>r[0]===a&&r[1]===i).map(core.element));
  const choices=["5532","5530","5531"].filter(e=>available.has(e)).map(e=>[e,core.label(e)]);
  options("currency",choices,$("currency").value||"5532");
  years();
}
function years(){
  const a=$("area").value,i=$("item").value,c=$("currency").value;
  const ys=data.observations.filter(r=>r[0]===a&&r[1]===i&&core.element(r)===c).map(r=>r[2]);
  const published=data.source&&data.source.kind!=="local"&&data.schema===2;
  const historical=published&&Math.max(...ys)<2015;const first=published&&!historical?2015:Math.min(...ys),last=published&&!historical?2024:Math.max(...ys);
  const choices=Array.from({length:last-first+1},(_,i)=>[first+i,String(first+i)]);
  options("first-year",choices,first);options("last-year",choices,last);render();
}
function provenance(){
  const source=data.source||{};
  const published=source.kind!=="local";
  const root=$("source-summary");
  root.replaceChildren(el("strong",published?"Published worldwide cereal selection":"Local CSV loaded"));
  root.append(el("p",number.format(data.observations.length)+" annual price observations · "+new Set(data.observations.map(r=>r[0])).size+" areas with selected prices · "+Object.keys(data.items).length+" commodity codes"+(published?". Selected coverage only.":". "+(data.excluded_records||0)+" other-element or nonannual rows excluded.")));
  $("crop-attribution").textContent=published?"FAO. "+String(source.catalogue_revision||"").slice(0,4)+". FAOSTAT: Agricultural Producer Prices (PP). Accessed on "+String(source.retrieved_utc||"").slice(0,10)+". https://www.fao.org/faostat/en/#data/PP. Licence: CC-BY-4.0 (subject to FAO database terms and third-party exceptions).":"User-supplied FAOSTAT-format CSV. Source provenance and archive identity have not been verified. Check the provider's original terms and metadata.";
  $("crop-selection").textContent=published?source.selection||"Selected annual USD observations.":source.note||"Local data; not independently verified.";
  $("crop-technical").hidden=!published;$("crop-hash").textContent=source.archive_sha256||"";$("crop-retrieved").textContent=source.retrieved_utc?"Retrieved: "+source.retrieved_utc:"";
}
function empty(){
  data=null;current=null;$("crop-results").hidden=true;
  for(const id of ["area","item","currency","first-year","last-year"])options(id,[]);
  $("source-summary").replaceChildren(el("strong","Published price subset is not yet available"),el("p","Import a filtered FAOSTAT CSV below to explore real historical observations. No invented prices are shown."));
  $("crop-attribution").textContent="FAOSTAT: Agricultural Producer Prices (PP).";$("crop-selection").textContent="Awaiting verified subset publication.";$("crop-technical").hidden=true;
}
function load(d){data=core.validate(d);provenance();selectedOptions();}
function chart(result,first,last,currency){
  const root=$("crop-chart");root.replaceChildren();
  if(!result.rows.length){root.append(el("p","No reported observations in the selected years."));return;}
  const W=720,H=300,L=88,R=18,T=20,B=44;
  const values=result.rows.map(r=>Number(r[3]));
  const lo=Math.min(0,...values),hi=Math.max(0,...values),span=hi-lo||1;
  const step=Math.pow(10,Math.floor(Math.log10(span/4)));
  const rough=span/(4*step),tick=(rough<=1?1:rough<=2?2:rough<=5?5:10)*step;
  const min=Math.floor(lo/tick)*tick,max=Math.ceil(hi/tick)*tick||tick;
  const x=y=>L+(W-L-R)*(last===first?.5:(y-first)/(last-first));
  const yy=v=>T+(H-T-B)*(1-(v-min)/(max-min||1));
  const s=svg("svg",{viewBox:"0 0 "+W+" "+H,role:"img","aria-label":"Annual producer-price chart ("+core.label(currency)+"). Exact values and missing years are listed below."});
  const ticks=Math.min(12,Math.round((max-min)/tick));
  for(let i=0;i<=ticks;i++){const v=min+i*tick,y=yy(v);s.append(svg("line",{x1:L,x2:W-R,y1:y,y2:y,class:"gridline"}),svg("text",{x:L-8,y:y+4,"text-anchor":"end",class:"axis-label"},number.format(v)));}
  const skip=Math.max(1,Math.ceil((last-first+1)/6));
  for(let y=first;y<=last;y++){if((y-first)%skip!==0&&y!==last)continue;s.append(svg("text",{x:x(y),y:H-17,"text-anchor":"middle",class:"axis-label"},String(y)));}
  for(const seg of result.segments){
    if(seg.length>1)s.append(svg("polyline",{points:seg.map(p=>x(p.year)+","+yy(Number(p.row[3]))).join(" "),class:"series-line"}));
    for(const p of seg){const circle=svg("circle",{cx:x(p.year),cy:yy(Number(p.row[3])),r:5,class:"series-dot"});circle.append(svg("title",{},p.year+": "+p.row[3]+" "+core.label(currency)+" · flag "+(p.row[4]||"(blank)")));s.append(circle);}
  }
  root.append(s);
}
function render(){
  if(!data)return;
  const a=$("area").value,i=$("item").value;
  let first=Number($("first-year").value),last=Number($("last-year").value);
  if(first>last){last=first;$("last-year").value=String(last);}
  const currency=$("currency").value;const result=core.series(data,a,i,first,last,currency);current={a,i,first,last,currency,result};$("series-unavailable").hidden=true;$("chart-unit").textContent="Nominal "+core.label(currency)+", as published. No exchange-rate or inflation adjustment. Local currency units may change over time; do not compare local-currency values across countries.";
  $("series-title").textContent=data.items[i]+" · "+data.areas[a];
  $("crop-metrics").replaceChildren();metric(result.rows.length?result.rows[result.rows.length-1][3]:"—",result.rows.length?"Latest in range ("+result.rows[result.rows.length-1][2]+") · "+core.label(currency):"No observed price");metric(number.format(result.rows.length),"Reported years");metric(number.format(result.missing),"Missing years");
  chart(result,first,last,currency);$("series-note").textContent=result.missing+" missing year(s) in the selected range. "+(data.source.kind!=="local"&&result.rows.length&&result.rows.every(r=>r[2]<2015)?"Historical-only series: no matching 2015–2024 observations. ":"")+"Source status flags are retained without interpreting or rewriting them.";
  $("crop-rows").replaceChildren(...result.points.map(p=>{const tr=el("tr",undefined,p.row?"":"missing");const th=el("th",String(p.year));th.scope="row";tr.append(th,...(p.row?[p.row[3],p.row[5],p.row[4]||"(blank)",p.row[6]||"—"]:["—","—","—","No reported observation"]).map(v=>el("td",v)));return tr;}));
  $("crop-results").hidden=false;
}
async function local(){
  if(busy)return;busy=true;$("crop-load").disabled=true;$("crop-reset").disabled=true;$("crop-error").hidden=true;$("crop-import-status").textContent="Reading CSV locally…";
  try{const f=$("crop-file").files[0];if(!f)throw Error("Choose a CSV file.");if(f.size>lab.LIMITS.bytes)throw Error("File exceeds the 5 MiB limit.");const text=new TextDecoder("utf-8",{fatal:true}).decode(await f.arrayBuffer());const d=$("crop-delimiter").value;load(core.fromCsv(lab.parseCsv(text,d==="tab"?"\t":d)));$("crop-import-status").textContent="Local series loaded. No file was uploaded.";}
  catch(e){$("crop-error").textContent=String(e.message||e);$("crop-error").hidden=false;$("crop-import-status").textContent="Import failed; previous dataset is unchanged.";}
  finally{busy=false;$("crop-load").disabled=false;$("crop-reset").disabled=false;}
}
function reset(){if(busy)return;$("crop-error").hidden=true;$("crop-import-status").textContent="";$("crop-file").value="";try{if(bundled)load(bundled);else empty();}catch(e){empty();$("crop-error").textContent="Published subset could not be validated."; $("crop-error").hidden=false;}}
$("area").addEventListener("change",items);$("item").addEventListener("change",currencies);$("currency").addEventListener("change",years);$("first-year").addEventListener("change",render);$("last-year").addEventListener("change",render);
$("crop-load").addEventListener("click",local);$("crop-reset").addEventListener("click",reset);
$("crop-download").addEventListener("click",()=>{if(!data||!current)return;const {a,i,first,last,currency,result}=current;const report={tool:"openharvest-crop-explorer-v1",source:data.source,area_code:a,area:data.areas[a],item_code:i,item:data.items[i],element_code:currency,frequency:"annual",unit:core.label(currency),first,last,observations:result.rows.map(r=>({year:r[2],value:r[3],flag:r[4],original_unit:r[5],note:r[6]})),missing_years:result.points.filter(p=>!p.row).map(p=>p.year)};const url=URL.createObjectURL(new Blob([JSON.stringify(report,null,2)+"\n"],{type:"application/json"}));const link=el("a");link.href=url;link.download="openharvest-crop-series.json";document.body.append(link);link.click();link.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);});
reset();
})();
