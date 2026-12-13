"use strict";
(()=>{
const lang=document.documentElement.lang, t=globalThis.OpenHarvestLocales[lang],msp=globalThis.OpenHarvestMSP,d=window.OPENHARVEST_DATA;
const $=id=>document.getElementById(id), n=new Intl.NumberFormat(t.numberLocale||"en-IN",{numberingSystem:"latn"}),fmt=x=>n.format(x);
function el(tag,text,cls){const x=document.createElement(tag);if(text!==undefined)x.textContent=text;if(cls)x.className=cls;return x;}
function metric(root,v,l,cls){const box=el("div",undefined,cls);const value=el("strong",v);value.dir="ltr";box.append(value,el("span",l));root.append(box);}
function cell(row,text,cls){const td=el("td",text,cls);if(cls==="num")td.dir="ltr";row.append(td);return td;}
function sourceLabel(row,value,translations){const td=cell(row,translations[value]||value||"—");if(value&&translations[value]&&translations[value]!==value){const s=el("small",value);s.lang="en";s.dir="ltr";td.append(s);}else if(value){td.lang="en";td.dir="ltr";}}
try{
 const b=d.baseline,r=d.review,c=r.slc_candidate_context;
 if(!r.snapshot_match||!r.baseline_reconciled||Object.values(b.elements).reduce((a,v)=>a+v,0)!==b.records)throw Error("unreconciled");
 const values=[fmt(b.records),fmt(b.distinct_area_codes),fmt(b.distinct_item_codes),b.first_year+"–"+b.last_year];
 values.forEach((v,i)=>metric($("locale-overview"),v,t.metricLabels[i],"metric"));
 $("locale-overview").hidden=false;$("locale-coverage-status").hidden=true;
 [r.sign_counts.zero,r.sign_counts.negative,c.paired_status_counts["LCU:positive|USD:positive"]].forEach((v,i)=>metric($("locale-findings"),fmt(v),t.researchMetrics[i],"match"));
 $("locale-findings").hidden=false;
}catch(e){$("locale-coverage-status").textContent=t.unavailable;}
function renderMSP(){
 const season=$("locale-season").value, q=$("locale-search").value.trim().normalize("NFC").toLocaleLowerCase(lang),k=season==="kharif",rows=msp[season],source=msp.sources[season];
 const labels=k?t.headers.slice(0,3):[t.headers[0],t.headers[2],t.headers[3]];
 const head=el("tr");labels.forEach(v=>{const th=el("th",v);th.scope="col";head.append(th);});$("locale-msp-head").replaceChildren(head);
 const matches=rows.filter(r=>[r[0],t.crops[r[0]]||"",...(k?[r[1],t.varieties[r[1]]||""]:[])].some(s=>s.normalize("NFC").toLocaleLowerCase(lang).includes(q)));
 const body=matches.map(r=>{const row=el("tr");sourceLabel(row,r[0],t.crops);if(k){sourceLabel(row,r[1],t.varieties);cell(row,fmt(r[2]),"num");}else{cell(row,fmt(r[1]),"num");cell(row,fmt(r[2]),"num");}return row;});
 if(!body.length){const row=el("tr"),td=cell(row,t.none);td.colSpan=3;body.push(row);}
 $("locale-msp-rows").replaceChildren(...body);
 $("locale-msp-status").textContent=fmt(matches.length)+" "+t.entries+" · "+t.announced+": "+source.date;
 $("locale-msp-source").href=source.url;$("locale-msp-verify").href=source.verification_url;
}
try{
 if(msp.schema!==1||!Array.isArray(msp.kharif)||!Array.isArray(msp.rabi)||!msp.kharif.every(r=>Number.isSafeInteger(r[2])&&r[2]>0)||!msp.rabi.every(r=>r.slice(1).every(v=>Number.isSafeInteger(v)&&v>0)))throw Error("invalid schedule");
 $("locale-season").addEventListener("change",renderMSP);$("locale-search").addEventListener("input",renderMSP);
 renderMSP();$("locale-season").disabled=false;$("locale-search").disabled=false;
}catch(e){$("locale-msp-status").textContent=t.unavailable;}
})();
