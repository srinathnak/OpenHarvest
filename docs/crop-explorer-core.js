/* Annual FAOSTAT producer-price explorer. No network or DOM dependencies. */
"use strict";
(()=>{
const validUnit=s=>["USD","USD/T","USD/TONNE"].includes(s.trim().toUpperCase());
const validValue=s=>typeof s==="string"&&/^-?[0-9]+(?:\.[0-9]+)?$/.test(s)&&Number.isFinite(Number(s))&&Math.abs(Number(s))<=1e12;
const code=s=>typeof s==="string"&&/^[0-9]+$/.test(s);
const year=y=>Number.isInteger(y)&&y>=1900&&y<=2100;
const fields=["Area Code","Area","Item Code","Item","Element Code","Year","Months","Unit","Value","Flag"];
function validate(data){
  if(!data||data.schema!==1||!data.areas||!data.items||!Array.isArray(data.observations)||!data.observations.length||data.observations.length>25000)throw Error("No supported annual USD price observations.");
  const seen=new Set();
  for(const r of data.observations){
    if(!Array.isArray(r)||r.length!==7||!code(r[0])||!code(r[1])||!year(r[2])||!validValue(r[3])||typeof r[4]!=="string"||typeof r[5]!=="string"||!validUnit(r[5])||typeof r[6]!=="string"||!Object.hasOwn(data.areas,r[0])||!Object.hasOwn(data.items,r[1])||typeof data.areas[r[0]]!=="string"||!data.areas[r[0]].trim()||typeof data.items[r[1]]!=="string"||!data.items[r[1]].trim())throw Error("Unsupported price, unit, year or source identifier.");
    const k=JSON.stringify(r.slice(0,3));if(seen.has(k))throw Error("Repeated annual area/item/year key. Review duplicates before importing.");seen.add(k);
  }
  return data;
}
function fromCsv(table){
  const missing=fields.filter(f=>!table.header.includes(f));if(missing.length)throw Error("Missing FAOSTAT columns: "+missing.join(", "));
  const ix=Object.fromEntries([...fields,"Note"].map(f=>[f,table.header.indexOf(f)]));
  const areas=Object.create(null),items=Object.create(null),observations=[];
  let excluded=0;
  for(const r of table.rows){
    const get=f=>ix[f]>=0?r[ix[f]]:"";
    if(get("Element Code")!=="5532"||get("Months").trim().toLowerCase()!=="annual value"){excluded++;continue;}
    const a=get("Area Code"),i=get("Item Code"),y=get("Year");
    if(!code(a)||!code(i)||!/^[0-9]{4}$/.test(y))throw Error("Invalid source identifier or year.");
    if((Object.hasOwn(areas,a)&&areas[a]!==get("Area"))||(Object.hasOwn(items,i)&&items[i]!==get("Item")))throw Error("Conflicting names for the same source code.");
    areas[a]=get("Area");items[i]=get("Item");
    observations.push([a,i,Number(y),get("Value"),get("Flag"),get("Unit"),get("Note")]);
  }
  return validate({schema:1,areas,items,observations,excluded_records:excluded,source:{kind:"local",note:"User-supplied CSV; archive identity and provenance not independently verified."}});
}
function series(data,area,item,first,last){
  if(!year(first)||!year(last)||first>last)throw Error("Choose a valid year range.");
  const rows=data.observations.filter(r=>r[0]===area&&r[1]===item&&r[2]>=first&&r[2]<=last).sort((a,b)=>a[2]-b[2]);
  const lookup=new Map(rows.map(r=>[r[2],r]));
  const points=Array.from({length:last-first+1},(_,i)=>({year:first+i,row:lookup.get(first+i)||null}));
  const segments=[];let segment=[];
  for(const p of points){if(p.row)segment.push(p);else if(segment.length){segments.push(segment);segment=[];}}
  if(segment.length)segments.push(segment);
  return {rows,points,segments,missing:points.length-rows.length};
}
const api={validate,fromCsv,series};
if(typeof module!=="undefined"&&module.exports)module.exports=api;else globalThis.OpenHarvestCrop=api;
})();
