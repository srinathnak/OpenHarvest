"use strict";
// Generate localized overview pages, their dynamic dictionary, and shared language navigation.
// Usage: node scripts/build_locales.cjs [--check]
const fs=require("node:fs"),path=require("node:path");
const root=path.resolve(__dirname,".."),docs=path.join(root,"docs");
const BASE_URL="https://srinathnak.github.io/OpenHarvest/";
// Bump when language navigation changes to avoid serving earlier cached HTML.
const LANGUAGE_REVISION="20261213-2";
const MAIN=["index.html","data-lab.html","crop-explorer.html","harvest-atlas.html","market-watch.html"];
function esc(s){return String(s).replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll(">","&gt;").replaceAll('"',"&quot;").replaceAll("'","&#x27;");}

function nav(reg,lang){
 const current=reg[lang]||reg.en, label=current.label, name=current.name;
 return `<nav class="language-switch" aria-label="${esc(label)}"><details class="language-picker"><summary><span class="language-label">${esc(label)}</span> <bdi>${esc(name)}</bdi></summary><div class="language-options">${Object.entries(reg).map(([code,v])=>`<a href="${esc(v.path+"?langrev="+LANGUAGE_REVISION)}" lang="${esc(code)}" hreflang="${esc(code)}"${lang===code?' aria-current="page"':""}>${esc(v.name)}</a>`).join("")}</div></details></nav>`;
}

function alternates(reg){return Object.entries(reg).map(([code,v])=>`<link rel="alternate" hreflang="${esc(code)}" href="${BASE_URL}${v.path==="./"?"":v.path}">`).join("")+`<link rel="alternate" hreflang="x-default" href="${BASE_URL}">`;}

function patchNav(html,reg,lang,overview){
 if(!/<nav class="language-switch"[\s\S]*?<\/nav>/.test(html))throw Error("Language navigation missing");
 let out=html.replace(/<nav class="language-switch"[\s\S]*?<\/nav>/,nav(reg,lang));
 if(overview){const alt=alternates(reg);out=out.replace(/<link rel="alternate" hreflang="[^"]+" href="[^"]+">/g,"");out=out.replace("</head>",alt+"</head>");}
 return out;
}

function renderPage(reg,lang){
 const item=reg[lang],t=item.copy,d=item.dynamic,e=esc;
 const tools=[["Market Watch","market-watch.html"],["Harvest Atlas","harvest-atlas.html"],["Crop Explorer","crop-explorer.html"],["Data Lab","data-lab.html"]];
 return `<!doctype html>
<html lang="${e(lang)}"${item.dir?' dir="'+e(item.dir)+'"':""}><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#14213d"><meta name="description" content="${e(t.intro)}">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self'; style-src 'self' https://fonts.googleapis.com; font-src https://fonts.gstatic.com; img-src 'self' data:; connect-src 'none'; base-uri 'none'; form-action 'none'; object-src 'none'">
<title>${e(t.title)}</title>${alternates(reg)}
<link rel="canonical" href="${BASE_URL}${item.path}"><link rel="icon" href="assets/harvest-mark.svg" type="image/svg+xml"><link rel="stylesheet" href="dashboard.css"><link rel="stylesheet" href="data-lab.css"><link rel="stylesheet" href="language.css"><script defer src="dashboard-data.js"></script><script defer src="india-msp-data.js"></script><script defer src="locale-data.js"></script><script defer src="localized-home.js"></script></head>
<body><a class="skip" href="#main">${e(t.skip)}</a>
<div class="utility"><div class="shell utility-inner"><span>${e(t.tag)}</span><span>${e(t.historical)}</span></div></div>
<header class="shell top"><a class="brand" href="${item.path}"><img src="assets/harvest-mark.svg" width="48" height="48" alt=""><span class="wordmark"><span lang="en" dir="ltr">OpenHarvest</span><small>${e(t.brand)}</small></span></a><nav aria-label="${e(t.navLabel)}">${["coverage","tools","msp","research"].map((id,i)=>`<a href="#${id}">${e(t.nav[i])}</a>`).join("")}<a class="nav-github" lang="en" dir="ltr" href="https://github.com/srinathnak/OpenHarvest">GitHub ↗</a></nav>${nav(reg,lang)}</header>
<main id="main"><section class="hero shell localized-hero"><div class="hero-copy"><p class="eyebrow">${e(t.heroKicker)}</p><h1>${e(t.hero1)}<br><em>${e(t.hero2)}</em></h1><p class="hero-intro">${e(t.intro)}</p><div class="hero-actions"><a class="button" href="#tools">${e(t.cta)}</a><a href="#msp">${e(t.secondary)}</a></div></div><figure class="hero-art"><img src="assets/fieldscape.svg" alt="${e(t.art)}" width="800" height="560" fetchpriority="high"></figure></section>
<div class="shell"><p class="locale-scope">${e(t.scope)}</p></div>
<section class="coverage" id="coverage"><div class="shell"><div class="coverage-heading"><div><p class="eyebrow">${e(t.coverageKicker)}</p><h2>${e(t.coverageTitle)}</h2></div><p>${e(t.coverageSource)}</p></div><p id="locale-coverage-status" role="status">${e(t.loading)}</p><div class="metrics" id="locale-overview" hidden></div><noscript><p>${e(d.unavailable)}</p></noscript><p class="coverage-foot">${e(t.coverageNote)}</p></div></section>
<div class="shell"><section class="section" id="tools"><p class="eyebrow">${e(t.toolsKicker)}</p><h2>${e(t.toolsTitle)}</h2><div class="locale-tool-grid">${t.tools.map(([title,desc],i)=>`<article class="panel"><p class="eyebrow" lang="en" dir="ltr">${tools[i][0]}</p><h3>${e(title)}</h3><p>${e(desc)}</p><a class="button lab-primary" href="${tools[i][1]}" hreflang="en">${e(t.english)}</a></article>`).join("")}</div></section>
<section class="section" id="msp"><p class="eyebrow">${e(t.mspKicker)}</p><h2>${e(t.mspTitle)}</h2><p class="callout">${e(t.mspCaution)}</p><div class="panel"><div class="locale-filters"><label for="locale-season">${e(t.season)}<select id="locale-season" disabled><option value="kharif">${e(t.seasons[0])}</option><option value="rabi">${e(t.seasons[1])}</option></select></label><label for="locale-search">${e(t.search)}<input id="locale-search" type="search" placeholder="${e(t.placeholder)}" disabled></label></div><p id="locale-msp-status" class="muted" role="status">${e(t.loading)}</p><div class="scroll"><table class="locale-msp-table"><caption>${e(t.caption)}</caption><thead id="locale-msp-head"></thead><tbody id="locale-msp-rows"></tbody></table></div><noscript><p>${e(d.unavailable)} <a href="https://www.pib.gov.in/PressReleasePage.aspx?PRID=2260618">${e(t.source)}</a></p></noscript><div class="report-actions"><a id="locale-msp-source" href="https://www.pib.gov.in/PressReleasePage.aspx?PRID=2260618">${e(t.source)}</a><a id="locale-msp-verify" href="https://www.pib.gov.in/PressReleasePage.aspx?PRID=2269182">${e(t.verify)}</a></div><p class="muted">${e(t.mspSource)}</p></div>
<div class="panel"><h3>${e(t.mandiGuide)}</h3><p>${e(t.mandiText)}</p><a class="button lab-primary" href="market-watch.html?source=mandi" hreflang="en">${e(t.mandiLink)}</a></div></section>
<section class="section" id="research"><p class="eyebrow">${e(t.researchKicker)}</p><h2>${e(t.researchTitle)}</h2><p>${e(t.researchIntro)}</p><div id="locale-findings" class="matches" hidden></div><p class="callout">${e(t.researchCaution)}</p><a href="https://github.com/srinathnak/OpenHarvest/blob/main/reports/faostat-counterparts-2026-12-13.md" hreflang="en">${e(t.researchLink)}</a></section></div>
<section class="contribute"><div class="shell"><h2>${e(t.contribute)}</h2><p>${e(t.contributeText)}</p><a class="button" href="https://github.com/srinathnak/OpenHarvest/issues" hreflang="en">${e(t.feedback)}</a></div></section></main>
<footer class="shell footer"><p>${e(t.attribution)} <a href="https://www.fao.org/contact-us/terms/db-terms-of-use/">${e(t.terms)}</a></p><div class="footer-bottom"><span>${e(t.footer)}</span><a href="https://github.com/srinathnak/OpenHarvest">${e(t.repo)}</a></div></footer></body></html>
`;
}

function dynamicAsset(reg){return "/* Generated from locales/catalog.json; source numbers are read from original data assets. */\nglobalThis.OpenHarvestLocales = "+JSON.stringify(Object.fromEntries(Object.entries(reg).filter(([k,v])=>v.dynamic).map(([k,v])=>[k,v.dynamic])),null,2)+";\n";}
const registry=JSON.parse(fs.readFileSync(path.join(root,"locales/catalog.json"),"utf8"));
const output=new Map();
for(const [lang,v] of Object.entries(registry)){
 if(v.copy)output.set(v.path,renderPage(registry,lang));
 else if(v.path!=="./")output.set(v.path,patchNav(fs.readFileSync(path.join(docs,v.path),"utf8"),registry,lang,true));
}
for(const file of MAIN)output.set(file,patchNav(fs.readFileSync(path.join(docs,file),"utf8"),registry,file==="index.html"?"en":"tool",file==="index.html"));
output.set("locale-data.js",dynamicAsset(registry));
let changed=[];
for(const [name,content] of output){const p=path.join(docs,name);if(!fs.existsSync(p)||fs.readFileSync(p,"utf8")!==content){changed.push(name);if(!process.argv.includes("--check"))fs.writeFileSync(p,content,"utf8");}}
if(changed.length&&process.argv.includes("--check")){console.error("Stale generated locales: "+changed.join(", "));process.exitCode=1;}else console.log("Locale outputs current ("+output.size+" files).");
