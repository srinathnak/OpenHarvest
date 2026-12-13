/* Data Lab core: local lexical CSV processing, no network or DOM dependencies. */
"use strict";
(()=>{
const REQUIRED=["country","market_id","commodity_id","date","currency","price","unit","price_type","price_flag","source"];
const LIMITS={"bytes":5242880,"rows":25000,"columns":128,"cell":65536,"findings":100000};
function parseCsv(text, delimiter=",") {
  if (typeof text!=="string" || text.length>LIMITS.bytes) throw Error("Input exceeds the 5 MiB limit.");
  if (![",",";","\t"].includes(delimiter)) throw Error("Choose comma, semicolon or tab.");
  if(text.charCodeAt(0)===0xfeff) text=text.slice(1);
  let rows=[], row=[], field="", state=0, started=false;
  function cell() {
    if(field.length>LIMITS.cell) throw Error("A cell exceeds the 65,536-character limit.");
    row.push(field); field=""; state=0;
    if(row.length>LIMITS.columns) throw Error("More than 128 columns.");
  }
  function record() {
    cell(); rows.push(row); row=[]; started=false;
    if(rows.length>LIMITS.rows+1) throw Error("More than 25,000 data records.");
  }
  for(let i=0;i<text.length;i++) {
    const c=text[i];
    if(state===1) {
      if(c==='"') { if(text[i+1]==='"'){field+='"';i++;} else state=2; }
      else field+=c;
      continue;
    }
    if(c===delimiter) {cell();started=true;continue;}
    if(c==="\n"||c==="\r") {if(c==="\r"&&text[i+1]==="\n")i++;record();continue;}
    if(state===2) throw Error("Unexpected character after a quoted field in record "+(rows.length+1)+".");
    if(c==='"') {
      if(field.length) throw Error("Unexpected quote in record "+(rows.length+1)+".");
      state=1;started=true;continue;
    }
    field+=c;started=true;
  }
  if(state===1) throw Error("Unclosed quoted field.");
  if(started||row.length||field.length||state===2) record();
  if(!rows.length) throw Error("The CSV is empty.");
  const header=rows.shift();
  if(header.some(h=>!h.trim())||new Set(header).size!==header.length) throw Error("CSV headers must be nonempty and unique.");
  if(!rows.length) throw Error("The CSV has no data records.");
  rows.forEach((r,i)=>{if(r.length!==header.length)throw Error("Record "+(i+2)+" has "+r.length+" fields; expected "+header.length+".");});
  return {header,rows};
}

function dayNumber(value) {
  if(!/^\d{4}-\d{2}-\d{2}$/.test(value)||value.slice(0,4)==="0000") return null;
  const d=new Date(value+"T00:00:00Z");
  return Number.isFinite(d.getTime())&&d.toISOString().slice(0,10)===value?d.getTime()/86400000:null;
}

function positiveDecimal(s) {return /^[0-9]+(?:\.[0-9]+)?$/.test(s)&&/[1-9]/.test(s);}

function explicitWeight(s) {
  const m=/^(?:(\d+(?:\.\d+)?) )?(g|kg|t|lb)$/.exec(s.trim());
  return !!m&&(!m[1]||positiveDecimal(m[1]));
}

function auditCsv(table, asOf, staleDays) {
  const as=dayNumber(asOf);
  if(as===null||!Number.isInteger(staleDays)||staleDays<0||staleDays>3650000)throw Error("Choose a valid reference date and age threshold (0–3,650,000 days).");
  const missing=REQUIRED.filter(f=>!table.header.includes(f));
  if(missing.length)throw Error("Missing required columns: "+missing.join(", ")+". Use the sample template.");
  const ix=Object.fromEntries(REQUIRED.map(f=>[f,table.header.indexOf(f)]));
  const findings=[], counts={error:0,warning:0};
  // All members of repeated canonical keys fail, even if their prices match.
  const identityFields=REQUIRED.filter(f=>f!=="price");
  const first=new Map(), duplicates=new Map();
  table.rows.forEach((row,i)=>{
    const record=i+2, key=JSON.stringify(identityFields.map(f=>row[ix[f]])), price=row[ix.price];
    if(first.has(key)){
      const related=first.get(key);
      duplicates.set(record,related);
      if(!duplicates.has(related.record))duplicates.set(related.record,{record,price});
    }else first.set(key,{record,price});
  });
  let affected=0;
  const flags=new Set(["observed","imputed","forecast","aggregate","mixed_actual_aggregate","estimated"]);
  const stages=new Set(["retail","wholesale","farmgate"]);
  table.rows.forEach((row,i)=>{
    const record=i+2, get=f=>row[ix[f]], before=findings.length;
    function add(code,severity,field,message,context={}) {
      if(findings.length>=LIMITS.findings)throw Error("Too many findings for this browser pilot; split the dataset.");
      findings.push({record,code,severity,field,message,...context});counts[severity]++;
    }
    for(const f of REQUIRED)if(!get(f).trim())add("missing_value","error",f,"Required value is blank.");
    for(const f of ["country","currency"])if(!/^[A-Z]{3}$/.test(get(f)))add("invalid_code_format","error",f,"Expected three uppercase letters; registry membership is not checked.");
    if(!stages.has(get("price_type")))add("unknown_price_type","error","price_type","Expected retail, wholesale or farmgate.");
    if(!flags.has(get("price_flag")))add("unknown_price_flag","error","price_flag","Unknown observation flag.");
    const d=dayNumber(get("date"));
    if(d===null)add("invalid_date","error","date","Expected a valid YYYY-MM-DD date.");
    else if(get("price_flag")!=="forecast"){
      if(d>as)add("future_nonforecast","error","date","Nonforecast observation is after the reference date.");
      else if(as-d>staleDays)add("older_than_threshold","warning","date","Observation is older than the chosen threshold; historical records may be expected.");
    }
    if(!positiveDecimal(get("price")))add("invalid_positive_decimal","error","price","Expected a positive decimal with a dot and no grouping separators.");
    if(!explicitWeight(get("unit"))){
      const m=/^([+-]?[0-9]+(?:\.[0-9]+)?) (g|kg|t|lb)$/.exec(get("unit").trim());
      const invalid=m&&(m[1].startsWith("-")||!/[1-9]/.test(m[1]));
      add(invalid?"invalid_unit_quantity":"unconvertible_unit","error","unit",invalid?"Explicit mass quantity must be positive.":"Unsupported mass unit for this audit; no conversion is guessed.");
    }
    if(duplicates.has(record)){
      const related=duplicates.get(record);
      add("duplicate_observation_key","error","market_id","Repeated canonical observation key; resolve all matching records before using the dataset.",{related_record:related.record,price:get("price"),related_price:related.price});
    }
    if(findings.length>before)affected++;
  });
  return {tool:"openharvest-data-lab-v2",report_schema:"openharvest.browser-audit.v2",identity_schema:"canonical-observation-v1",mode:"audit",ok:counts.error===0,records:table.rows.length,affected_records:affected,as_of:asOf,stale_days:staleDays,counts,findings,note:"Rule findings, not verified data defects. No currency conversion, unit conversion, automatic repair or price-accuracy guarantee."};
}

function compareCsv(before, after, key) {
  function index(t,label) {
    const k=t.header.indexOf(key);
    if(k<0)throw Error("Missing key column in "+label+": "+key);
    const map=new Map();
    t.rows.forEach((r,i)=>{if(!r[k].trim()||map.has(r[k]))throw Error(label+" record "+(i+2)+" has an empty or duplicate key.");map.set(r[k],r);});
    return map;
  }
  if(!key.trim())throw Error("Enter a stable unique key column name.");
  const old=index(before,"Original"), fresh=index(after,"Edited");
  const removed_columns=before.header.filter(h=>!after.header.includes(h)).sort(),added_columns=after.header.filter(h=>!before.header.includes(h)).sort();
  const removed_keys=[...old.keys()].filter(k=>!fresh.has(k)).sort(),added_keys=[...fresh.keys()].filter(k=>!old.has(k)).sort();
  const fields=before.header.map((name,i)=>({name,i,j:after.header.indexOf(name)})).filter(f=>f.j>=0);
  const changed_cells=[];
  for(const id of old.keys()){
    if(!fresh.has(id))continue;
    const a=old.get(id),b=fresh.get(id);
    for(const f of fields)if(a[f.i]!==b[f.j]){
      if(changed_cells.length>=LIMITS.findings)throw Error("Too many changed cells for this browser pilot; split the dataset.");
      changed_cells.push({key:id,field:f.name,before:a[f.i],after:b[f.j]});
    }
  }
  const counts={changed_cells:changed_cells.length,removed_keys:removed_keys.length,added_keys:added_keys.length,removed_columns:removed_columns.length,added_columns:added_columns.length};
  return {tool:"openharvest-data-lab-v1",mode:"compare",ok:Object.values(counts).every(n=>n===0),key_field:key,before_records:old.size,after_records:fresh.size,counts,changed_cells,removed_keys,added_keys,removed_columns,added_columns,note:"Exact decoded string comparison, ignoring row and column order. Changes may be intentional. Changed keys are removed/added; lost originals cannot be recovered without a reference."};
}
const api={REQUIRED,LIMITS,parseCsv,dayNumber,positiveDecimal,explicitWeight,auditCsv,compareCsv};
if(typeof module!=="undefined"&&module.exports)module.exports=api;else globalThis.OpenHarvestLab=api;
})();
