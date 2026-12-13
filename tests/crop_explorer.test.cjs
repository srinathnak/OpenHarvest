"use strict";
const test=require("node:test"),assert=require("node:assert/strict");
const c=require("../docs/crop-explorer-core.js"),lab=require("../docs/data-lab-core.js");
const header="Area Code,Area,Item Code,Item,Element Code,Year,Months,Unit,Value,Flag,Note\n";
const input=header+"001,Test area,15,Wheat,5532,2020,Annual value,USD,123.40,A,synthetic\n001,Test area,15,Wheat,5532,2022,Annual value,USD,0.00,E,synthetic\n001,Test area,15,Wheat,5530,2021,Annual value,LCU,1000,A,synthetic\n001,Test area,15,Wheat,5532,2021,January,USD,90,A,synthetic\n";
test("preserve source values and keep currencies separate",()=>{const d=c.fromCsv(lab.parseCsv(input));assert.equal(d.observations.length,3);assert.equal(d.excluded_records,1);assert.equal(d.observations[0][3],"123.40");assert.equal(d.observations[1][3],"0.00");assert.equal(d.source.kind,"local");});
test("gaps split lines without imputation",()=>{const d=c.fromCsv(lab.parseCsv(input));const s=c.series(d,"001","15",2020,2022);assert.equal(s.missing,1);assert.equal(s.segments.length,2);assert.equal(s.points[1].row,null);});
test("duplicate annual keys fail",()=>assert.throws(()=>c.fromCsv(lab.parseCsv(input+"001,Test area,15,Wheat,5532,2020,Annual value,USD,124,A,synthetic\n")),/Repeated/));
test("wrong unit fails",()=>assert.throws(()=>c.fromCsv(lab.parseCsv(input.replace("USD,123.40","LCU,123.40"))),/Unsupported/));
test("invalid year and missing schema fail",()=>{assert.throws(()=>c.fromCsv(lab.parseCsv(input.replace("2020","20x0"))));assert.throws(()=>c.fromCsv(lab.parseCsv("a,b\n1,2")));});
test("empty series is explicit",()=>{const d=c.fromCsv(lab.parseCsv(input));const s=c.series(d,"001","15",2023,2024);assert.equal(s.rows.length,0);assert.equal(s.missing,2);});
test("conflicting labels fail",()=>assert.throws(()=>c.fromCsv(lab.parseCsv(input.replace("001,Test area,15,Wheat,5532,2022","001,Different,15,Wheat,5532,2022")))));
test("invalid numbers fail rather than coerce",()=>assert.throws(()=>c.fromCsv(lab.parseCsv(input.replace("123.40","NaN")))));

test("published worldwide selection matches original archive and retains every area",()=>{
 const fs=require("node:fs"),path=require("node:path");
 const read=name=>JSON.parse(fs.readFileSync(path.join(__dirname,"../docs",name),"utf8").match(/globalThis\.\w+ = ([\s\S]*);\s*$/)[1]);
 const d=c.validate(read("crop-explorer-data.js")), atlas=read("atlas-data.js"), baseline=require("../reports/faostat-2026-12-13.json");
 assert.equal(d.source.archive_sha256,baseline.archive_sha256);
 assert.equal(d.source_records_examined,baseline.records);
 assert.equal(Object.keys(d.areas).length,baseline.distinct_area_codes);
 assert.ok(d.observations.length>=7038);
 assert.equal(d.areas["100"],"India");
 assert.match(d.areas["229"],/United Kingdom/);
 assert.equal(Object.values(atlas.coverage).reduce((s,x)=>s+x.count,0),baseline.records);
 assert.equal(Object.values(atlas.coverage).reduce((s,x)=>s+Object.values(x.annual_cereal).reduce((a,b)=>a+b,0),0),d.observations.length);
 assert.equal(d.observations.filter(r=>r[2]>=2015).length,7038);
 assert.ok(d.observations.some(r=>r[0]==="229"));
});

test("LCU and USD are independent series",()=>{const d=c.fromCsv(lab.parseCsv(input));assert.equal(c.series(d,"001","15",2020,2022,"5530").rows[0][3],"1000");assert.equal(c.series(d,"001","15",2020,2022,"5532").rows.length,2);});
