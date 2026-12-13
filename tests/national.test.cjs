"use strict";
const test=require("node:test"),assert=require("node:assert/strict");
const lab=require("../docs/data-lab-core.js"),c=require("../docs/national-core.js");
const h="State,District,Market,Commodity,Variety,Grade,Arrival_Date,Min Price,Max Price,Modal Price\n";
test("mandi retains lexical values and strict dates",()=>{const rows=c.mandi(lab.parseCsv(h+"Test,District,Mandi,Maize,Local,A,01/12/2026,010.00,30,20\n"));assert.equal(rows[0].minprice,"010.00");assert.equal(rows[0].date,"2026-12-01");assert.deepEqual(rows[0].issues,[]);});
test("review findings not silently corrected",()=>{const r="Test,District,Mandi,Maize,Local,A,31/02/2026,30,10,0\n";const rows=c.mandi(lab.parseCsv(h+r+r));assert.equal(rows[0].date,null);assert.equal(rows[0].modalprice,"0");assert.equal(rows[0].issues.length,3);assert.ok(rows[1].issues.includes("Repeated market/variety/grade/date key"));});
test("unknown schema rejected",()=>assert.throws(()=>c.mandi(lab.parseCsv("state,price\nA,1"))));
test("header normalization detects ambiguity",()=>assert.throws(()=>c.mandi(lab.parseCsv(h.replace("State,","State,state,")+"A,A,B,C,D,E,F,2026-01-01,1,2,1\n"))));
test("UK monthly gaps not imputed",()=>{const r=[["output","wheat","2026-01-01","110.123"],["output","wheat","2026-03-01","120.0"]];const d=c.validUK({schema:1,source:{},rows:r});const p=c.monthly(d.rows);assert.equal(p.length,3);assert.equal(p[1].row,null);assert.equal(p[2].row[3],"120.0");});
test("invalid UK keys rejected",()=>{const r=["output","wheat","2026-01-01","110"];assert.throws(()=>c.validUK({schema:1,source:{},rows:[r,r]}));});

test("published Defra snapshot includes six complete independent monthly series",()=>{
 const fs=require("node:fs"),path=require("node:path");
 const raw=fs.readFileSync(path.join(__dirname,"../docs/uk-defra-data.js"),"utf8");
 const data=c.validUK(JSON.parse(raw.match(/globalThis\.OpenHarvestUK = ([\s\S]*);\s*$/)[1]));
 assert.equal(data.rows.length,198);assert.equal(data.source.release,"2026-11-26");
 assert.match(data.source.archive_sha256,/^[a-f0-9]{64}$/);
 const keys=new Set(data.rows.map(r=>r[0]+"|"+r[1]));assert.equal(keys.size,6);
 for(const k of keys){const series=data.rows.filter(r=>r[0]+"|"+r[1]===k);const points=c.monthly(series);assert.equal(points.length,33);assert.ok(points.every(p=>p.row));}
});
