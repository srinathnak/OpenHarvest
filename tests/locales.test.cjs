"use strict";
const test=require("node:test"),assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path");
const docs=path.join(__dirname,"..","docs"),read=name=>fs.readFileSync(path.join(docs,name),"utf8");
const asset=(name,global)=>JSON.parse(read(name).split("globalThis."+global+" = ")[1].trim().slice(0,-1));
const registry=require("../locales/catalog.json"),locales=asset("locale-data.js","OpenHarvestLocales"),msp=asset("india-msp-data.js","OpenHarvestMSP");
const langs=["zh-CN","hi","es","ar","fr","bn","pt","te"];
test("all eight translated overviews cover every published MSP crop and variety",()=>{assert.deepEqual(Object.keys(locales),langs);for(const lang of langs){const t=locales[lang];for(const r of [...msp.kharif,...msp.rabi])assert.ok(t.crops[r[0]],lang+": "+r[0]);for(const r of msp.kharif)if(r[1])assert.ok(t.varieties[r[1]],lang+": "+r[1]);assert.equal(t.metricLabels.length,4);assert.equal(t.researchMetrics.length,3);assert.equal(t.headers.length,4);assert.equal(new Intl.NumberFormat(t.numberLocale,{numberingSystem:"latn"}).resolvedOptions().numberingSystem,"latn");}});
test("translated labels include intended language scripts",()=>{assert.match(locales.te.crops.Paddy,/[\u0C00-\u0C7F]/);assert.match(locales.hi.crops.Paddy,/[\u0900-\u097F]/);assert.match(locales.ar.crops.Paddy,/[\u0600-\u06FF]/);assert.match(locales["zh-CN"].crops.Paddy,/[\u4E00-\u9FFF]/);assert.match(locales.bn.crops.Paddy,/[\u0980-\u09FF]/);for(const l of ["es","fr","pt"])assert.notEqual(locales[l].crops.Paddy,"Paddy");});
test("localized pages reuse original data and declare lang and RTL correctly",()=>{for(const lang of langs){const html=read(registry[lang].path);assert.ok(html.includes('<html lang="'+lang+'"'));if(lang==="ar")assert.ok(html.includes('dir="rtl"'));for(const file of ["dashboard-data.js","india-msp-data.js","locale-data.js","localized-home.js","language.css"])assert.ok(html.includes(file));assert.ok(html.includes("connect-src 'none'"));assert.ok(html.includes('id="locale-msp-rows"'));assert.ok(html.includes('id="locale-findings"'));for(const code of Object.keys(registry))assert.ok(html.includes('rel="alternate" hreflang="'+code+'"'));}});
test("nine native language options on every main page",()=>{assert.equal(Object.keys(registry).length,9);for(const page of ["index.html","data-lab.html","crop-explorer.html","harvest-atlas.html","market-watch.html",...langs.map(l=>registry[l].path)]){const html=read(page);assert.ok(html.includes('<details class="language-picker">'),page);for(const [code,v] of Object.entries(registry))assert.ok(html.includes('href="'+v.path+'?langrev=20261213-2" lang="'+code+'" hreflang="'+code+'"'),page+" "+code);}});

test("language menu follows 2026 total-speaker order on every page",()=>{
 const expected=["en","zh-CN","hi","es","ar","fr","bn","pt","te"];
 assert.deepEqual(Object.keys(registry),expected);
 for(const page of ["index.html","data-lab.html","crop-explorer.html","harvest-atlas.html","market-watch.html",...langs.map(l=>registry[l].path)]){
   const menu=read(page).match(/<div class="language-options">([\s\S]*?)<\/div>/)[1];
   assert.deepEqual([...menu.matchAll(/hreflang="([^"]+)"/g)].map(m=>m[1]),expected,page);
 }
});

test("all locale links use the current cache revision and preserve language choice",()=>{
 for(const [lang,v] of Object.entries(registry)){
  const page=read(v.path==="./"?"index.html":v.path);
  const menu=page.match(/<div class="language-options">([\s\S]*?)<\/div>/)[1];
  const links=[...menu.matchAll(/href="([^"]+)" lang="([^"]+)" hreflang="[^"]+"([^>]*)>/g)];
  assert.equal(links.length,9);
  assert.equal(links.filter(m=>m[3].includes('aria-current="page"')).length,1);
  assert.equal(links.find(m=>m[3].includes('aria-current="page"'))[2],lang);
  for(const [,href,code] of links)assert.equal(href,registry[code].path+"?langrev=20261213-2");
 }
});
