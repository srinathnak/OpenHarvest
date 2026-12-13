/* Source-specific validation for national agricultural data. */
"use strict";
(()=>{
const key=s=>s.trim().toLowerCase().replace(/[\s_-]+/g,"");
const decimal=s=>typeof s==="string"&&/^\d+(?:\.\d+)?$/.test(s)&&Number.isFinite(Number(s))&&Number(s)<=1e12;
function date(s){
  if(/^\d{2}\/\d{2}\/\d{4}$/.test(s)){const [d,m,y]=s.split("/");s=y+"-"+m+"-"+d;}
  if(!/^\d{4}-\d{2}-\d{2}$/.test(s)||s.startsWith("0000"))return null;
  const t=new Date(s+"T00:00:00Z");return Number.isFinite(t.getTime())&&t.toISOString().slice(0,10)===s?s:null;
}
function mandi(table){
  const fields=["state","district","market","commodity","variety","grade","arrivaldate","minprice","maxprice","modalprice"];
  const cols=table.header.map(key);
  if(new Set(cols).size!==cols.length)throw Error("Ambiguous normalized CSV headers.");
  const missing=fields.filter(f=>!cols.includes(f));if(missing.length)throw Error("Required AGMARKNET columns missing: "+missing.join(", "));
  const idx=Object.fromEntries(fields.map(f=>[f,cols.indexOf(f)])),seen=new Set();
  return table.rows.map((r,i)=>{
    const o=Object.fromEntries(fields.map(f=>[f,r[idx[f]]])),issues=[];
    const day=date(o.arrivaldate);
    if(!day)issues.push("Invalid arrival date");
    if(fields.slice(0,6).some(f=>!o[f].trim()))issues.push("Blank identity field");
    const prices=[o.minprice,o.modalprice,o.maxprice];
    if(!prices.every(decimal))issues.push("Invalid or missing price");
    else {if(prices.some(p=>Number(p)===0))issues.push("Zero price: review");if(Number(prices[0])>Number(prices[1])||Number(prices[1])>Number(prices[2]))issues.push("Minimum/modal/maximum order: review");}
    const id=JSON.stringify([...fields.slice(0,6).map(f=>o[f]),day||o.arrivaldate]);
    if(seen.has(id))issues.push("Repeated market/variety/grade/date key");seen.add(id);
    return {...o,date:day,record:i+2,issues};
  });
}
function validUK(d){
  if(!d||d.schema!==1||!d.source||!Array.isArray(d.rows)||!d.rows.length||d.rows.length>5000)throw Error("Verified UK index snapshot is unavailable.");
  const seen=new Set();
  for(const r of d.rows){
    if(!Array.isArray(r)||r.length!==4||!["input","output"].includes(r[0])||typeof r[1]!=="string"||!/^[a-z_]+$/.test(r[1])||!date(r[2])||!r[2].endsWith("-01")||!decimal(r[3])||Number(r[3])<=0)throw Error("Invalid UK index observation.");
    const k=JSON.stringify(r.slice(0,3));if(seen.has(k))throw Error("Duplicate UK index key.");seen.add(k);
  }
  return d;
}
function monthly(rows){
  const ordered=rows.slice().sort((a,b)=>a[2].localeCompare(b[2]));
  if(!ordered.length)return [];
  const number=s=>Number(s.slice(0,4))*12+Number(s.slice(5,7))-1;
  const a=number(ordered[0][2]),b=number(ordered.at(-1)[2]);if(b-a>1200)throw Error("Date range exceeds chart limit.");
  const byMonth=new Map(ordered.map(r=>[number(r[2]),r]));
  return Array.from({length:b-a+1},(_,i)=>({month:Math.floor((a+i)/12)+"-"+String((a+i)%12+1).padStart(2,"0")+"-01",row:byMonth.get(a+i)||null}));
}
const api={mandi,validUK,monthly,date};
if(typeof module!=="undefined"&&module.exports)module.exports=api;else globalThis.OpenHarvestNational=api;
})();
