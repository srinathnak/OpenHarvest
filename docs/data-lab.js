"use strict";
(()=>{
  const $=id=>document.getElementById(id), core=globalThis.OpenHarvestLab, samples=globalThis.OpenHarvestSamples;
  const fmt=new Intl.NumberFormat("en");
  const n=x=>fmt.format(x), mode=()=>document.querySelector('input[name="mode"]:checked').value;
  const fileIds=["audit-file","before-file","after-file"];
  const PAGE=50;
  let result=null, page=0, revision=0, busy=false;
  const today=()=>new Date().toISOString().slice(0,10);
  function clearResult(){result=null;page=0;$("results").hidden=true;$("result-body").replaceChildren();$("result-metrics").replaceChildren();$("result-head").replaceChildren();$("lab-error").hidden=true;}
  function invalidate(){revision++;clearResult();$("lab-status").textContent="";if(!busy)$("run").disabled=false;}
  function setMode(){invalidate();const audit=mode()==="audit";$("audit-fields").hidden=!audit;$("compare-fields").hidden=audit;$("as-of").disabled=!audit;$("stale-days").disabled=!audit;$("key").disabled=audit;$("run").textContent=audit?"Analyze dataset":"Compare files";$("template").textContent=audit?"Download sample price CSV ↓":"Download original and edited samples ↓";}
  function setBusy(value){busy=value;for(const id of ["run","sample","reset","delimiter","template",...fileIds])$(id).disabled=value;for(const radio of document.querySelectorAll('input[name="mode"]'))radio.disabled=value;$("as-of").disabled=value||mode()!=="audit";$("stale-days").disabled=value||mode()!=="audit";$("key").disabled=value||mode()!=="compare";}
  function download(text,name,type){const blob=new Blob([text],{type});const url=URL.createObjectURL(blob);const a=document.createElement("a");a.href=url;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);}
  async function readFile(id){const file=$(id).files[0];if(!file)throw Error("Select the required CSV file(s), or try the sample.");if(file.size>core.LIMITS.bytes)throw Error("File exceeds the 5 MiB limit.");try{return new TextDecoder("utf-8",{fatal:true}).decode(await file.arrayBuffer());}catch{throw Error("The file must be valid UTF-8 text. Export the spreadsheet as UTF-8 CSV.");}}
  const el=(tag,text,cls)=>{const x=document.createElement(tag);if(text!==undefined)x.textContent=text;if(cls)x.className=cls;return x;};
  function card(value,label){const box=el("div");box.append(el("strong",n(value)),el("span",label));$("result-metrics").append(box);}
  function option(value,label){const o=el("option",label);o.value=value;$("finding-filter").append(o);}
  function clip(s){const t=String(s??"");return t.length>350?t.slice(0,350)+"… (full value in JSON)":t;}
  function renderPage(){
    if(!result)return;
    const audit=result.mode==="audit",filter=$("finding-filter").value;
    let entries,head;
    if(audit){entries=filter==="all"?result.findings:result.findings.filter(x=>x.severity===filter);head=["Record","Severity","Field","Finding"];}
    else {
      const map={changed:result.changed_cells,removed_keys:result.removed_keys,added_keys:result.added_keys,removed_columns:result.removed_columns,added_columns:result.added_columns};
      entries=map[filter]||[];
      head=filter==="changed"?["Record key","Field","Before","After"]:["Identifier or column name"];
    }
    const max=Math.max(0,Math.ceil(entries.length/PAGE)-1);page=Math.min(Math.max(page,0),max);
    const tr=el("tr");head.forEach(label=>{const th=el("th",label);th.scope="col";tr.append(th);});$("result-head").replaceChildren(tr);
    const rows=entries.slice(page*PAGE,(page+1)*PAGE).map(x=>{const row=el("tr");if(audit){row.append(el("td",n(x.record)),el("td",x.severity,x.severity),el("td",x.field),el("td",x.message));}else if(filter==="changed"){row.append(...[x.key,x.field,x.before,x.after].map(y=>el("td",clip(y))));}else row.append(el("td",clip(x)));return row;});
    if(!rows.length){const row=el("tr"),td=el("td","No findings in this view.");td.colSpan=head.length;row.append(td);rows.push(row);}
    $("result-body").replaceChildren(...rows);$("finding-count").textContent=entries.length?n(entries.length)+" entries · showing "+n(page*PAGE+1)+"–"+n(Math.min(entries.length,(page+1)*PAGE)):"0 entries";
    $("page-label").textContent="Page "+(page+1)+" of "+(max+1);$("previous").disabled=page===0;$("next").disabled=page>=max;
  }
  function show(r){
    result=r;page=0;$("result-metrics").replaceChildren();$("finding-filter").replaceChildren();
    if(r.mode==="audit"){card(r.records,"Records examined");card(r.affected_records,"Records with findings");card(r.counts.error,"Error findings");card(r.counts.warning,"Warning findings");$("finding-title").textContent="Validation findings";option("all","All findings");option("error","Errors");option("warning","Warnings");$("result-note").textContent=(r.ok?"No errors under these rules.":"Review error findings before using this dataset.")+" Warnings and errors are rule outcomes, not independently confirmed source defects.";}
    else{card(r.before_records,"Original records");card(r.after_records,"Edited records");card(r.counts.changed_cells,"Changed cells");card(r.counts.removed_keys,"Removed keys");card(r.counts.added_keys,"Added keys");card(r.counts.removed_columns+r.counts.added_columns,"Changed columns");$("finding-title").textContent="Exact differences";option("changed","Changed cells");option("removed_keys","Removed keys");option("added_keys","Added keys");option("removed_columns","Removed columns");option("added_columns","Added columns");$("result-note").textContent=r.ok?"No exact keyed differences detected.":"Differences found. Changes may be intentional; inspect the original and edited files before drawing conclusions.";}
    $("table-caption").textContent=r.mode==="audit"?"CSV record numbers include the header as record 1.":"Exact strings; long display values are shortened, but JSON retains the full values.";
    $("results").hidden=false;renderPage();$("results-title").focus({preventScroll:true});$("results").scrollIntoView({behavior:"instant",block:"start"});
  }
  async function analyze(demo){
    if(busy)return;invalidate();const token=revision;setBusy(true);$("lab-status").textContent=demo?"Analyzing invented sample data…":"Reading and checking locally…";
    try{
      const current=mode();let delimiter=$("delimiter").value;delimiter=delimiter==="tab"?"\t":delimiter;
      let r;
      if(demo){delimiter=",";$("delimiter").value=",";for(const id of fileIds)$(id).value="";if(current==="audit"){$("as-of").value="2026-12-13";$("stale-days").value="30";}else $("key").value="row_id";}
      await new Promise(resolve=>setTimeout(resolve,0));
      if(current==="audit"){
        const text=demo?samples.prices:await readFile("audit-file");
        if(!$("stale-days").value.trim())throw Error("Enter a review age threshold.");
        r=core.auditCsv(core.parseCsv(text,delimiter),$("as-of").value,Number($("stale-days").value));
      }else{
        const a=demo?samples.before:await readFile("before-file"),b=demo?samples.after:await readFile("after-file");
        r=core.compareCsv(core.parseCsv(a,delimiter),core.parseCsv(b,delimiter),$("key").value);
      }
      if(token!==revision)return;
      r.synthetic_example=demo;r.delimiter=delimiter;show(r);$("lab-status").textContent=demo?"Sample analysis completed. These are not real market quotations.":"Analysis completed locally.";
    }catch(error){if(token===revision){$("lab-error").textContent=String(error.message||error);$("lab-error").hidden=false;$("lab-status").textContent="No report generated.";}}
    finally{setBusy(false);}
  }
  $("as-of").value=today();
  for(const radio of document.querySelectorAll('input[name="mode"]'))radio.addEventListener("change",setMode);
  for(const id of [...fileIds,"delimiter","as-of","stale-days","key"])$(id).addEventListener("change",invalidate);
  for(const [box,id] of [["audit-drop","audit-file"],["before-drop","before-file"],["after-drop","after-file"]]){
    $(box).addEventListener("dragover",e=>{e.preventDefault();if(!busy)$(box).classList.add("dragging");});
    $(box).addEventListener("dragleave",()=>$(box).classList.remove("dragging"));
    $(box).addEventListener("drop",e=>{e.preventDefault();$(box).classList.remove("dragging");if(busy)return;try{if(e.dataTransfer.files.length!==1)throw Error("Drop exactly one CSV file in each file area.");$(id).files=e.dataTransfer.files;invalidate();}catch(error){invalidate();$("lab-error").textContent=error.message;$("lab-error").hidden=false;}});
  }
  $("lab-form").addEventListener("submit",e=>{e.preventDefault();analyze(false);});
  $("sample").addEventListener("click",()=>analyze(true));
  $("reset").addEventListener("click",()=>{for(const id of fileIds)$(id).value="";$("delimiter").value=",";$("as-of").value=today();$("stale-days").value="30";$("key").value="row_id";invalidate();});
  $("template").addEventListener("click",()=>{if(mode()==="audit")download(samples.prices,"openharvest-synthetic-prices.csv","text/csv;charset=utf-8");else{download(samples.before,"openharvest-original.csv","text/csv;charset=utf-8");download(samples.after,"openharvest-edited.csv","text/csv;charset=utf-8");}});
  $("download").addEventListener("click",()=>{if(result)download(JSON.stringify(result,null,2)+"\n","openharvest-"+result.mode+"-report.json","application/json");});
  $("finding-filter").addEventListener("change",()=>{page=0;renderPage();});
  $("previous").addEventListener("click",()=>{page--;renderPage();});$("next").addEventListener("click",()=>{page++;renderPage();});
  setMode();
})();
