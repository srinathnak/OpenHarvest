"use strict";
const test=require("node:test"),assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path");
const c=require("../docs/data-lab-core.js");
const load=name=>fs.readFileSync(path.join(__dirname,"..","examples",name),"utf8");
test("agricultural sample",()=>{const r=c.auditCsv(c.parseCsv(load("prices.csv")),"2026-12-13",30);assert.deepEqual(r.counts,{error:2,warning:1});assert.equal(r.records,6);});
test("spreadsheet changes",()=>{const r=c.compareCsv(c.parseCsv(load("before.csv")),c.parseCsv(load("after.csv")),"row_id");assert.equal(r.counts.changed_cells,6);assert.equal(r.changed_cells.find(x=>x.field==="external_id").before,"123456789012345678");});
test("quoted Unicode, BOM, separators and newlines",()=>assert.equal(c.parseCsv('\uFEFFid;value\r\n001;"a;""b""\n二"\r\n',";").rows[0][1],'a;"b"\n二'));
test("invalid CSV fails closed",()=>{for(const s of ['a,b\n1,"x','a,b\n1,"x"z','a,a\n1,2','a,b\n1','a,b','a,b\n1,a"b'])assert.throws(()=>c.parseCsv(s));});
test("preserve key, ignore ordering",()=>assert.equal(c.compareCsv(c.parseCsv("id,x\n01,a\n02,b"),c.parseCsv("x,id\nb,02\na,01"),"id").ok,true));
test("changed keys and columns reported",()=>{const r=c.compareCsv(c.parseCsv("id,x\n01,a"),c.parseCsv("id,y\n1,a"),"id");assert.deepEqual(r.removed_keys,["01"]);assert.deepEqual(r.added_keys,["1"]);assert.deepEqual(r.removed_columns,["x"]);assert.deepEqual(r.added_columns,["y"]);});
test("duplicate keys fail",()=>assert.throws(()=>c.compareCsv(c.parseCsv("id,x\n1,a\n1,b"),c.parseCsv("id,x\n1,a"),"id")));
test("dates and lexical price validation",()=>{assert.equal(c.dayNumber("2026-02-30"),null);assert.notEqual(c.dayNumber("2024-02-29"),null);assert.equal(c.positiveDecimal("00000000000000000000000000001"),true);assert.equal(c.positiveDecimal("0.00"),false);assert.equal(c.positiveDecimal("1e9"),false);});
test("unsupported units",()=>{assert.equal(c.explicitWeight("90 kg"),true);assert.equal(c.explicitWeight("bushel"),false);assert.equal(c.explicitWeight("0 kg"),false);});
test("forecast and duplicate observation",()=>{const t=c.parseCsv(load("prices.csv"));const row=t.rows[0].slice();row[t.header.indexOf("date")]="2027-01-01";row[t.header.indexOf("price_flag")]="forecast";t.rows=[row,row.slice()];const a=c.auditCsv(t,"2026-12-13",30);assert.deepEqual(a.counts,{error:2,warning:0});assert.equal(a.ok,false);assert.deepEqual(a.findings.map(f=>f.record),[2,3]);assert.equal(a.findings[0].code,"duplicate_observation_key");});
test("reject missing schema",()=>assert.throws(()=>c.auditCsv(c.parseCsv("id,x\n1,a"),"2026-12-13",30)));
test("limits",()=>assert.throws(()=>c.parseCsv("x\n"+"a\n".repeat(25001))));

test("conflicting duplicate prices mark all members and preserve exact values",()=>{const t=c.parseCsv(load("prices.csv")),r=t.rows[0].slice(),s=r.slice();s[t.header.indexOf("price")]="2500";t.rows=[r,s,r.slice()];const a=c.auditCsv(t,"2026-12-13",30);assert.equal(a.ok,false);assert.equal(a.report_schema,"openharvest.browser-audit.v2");assert.equal(a.identity_schema,"canonical-observation-v1");assert.deepEqual(a.counts,{error:3,warning:0});assert.deepEqual(a.findings.map(f=>f.record),[2,3,4]);assert.equal(a.findings[0].related_price,"2500");assert.equal(a.findings[1].related_record,2);});
test("zero or unsupported mass quantity fails canonical audit",()=>{const t=c.parseCsv(load("prices.csv"));const r=t.rows[0];t.rows=["50 kg","bushel","0 kg","-2 kg"].map((u,i)=>{const v=r.slice();v[t.header.indexOf("market_id")]="k"+i;v[t.header.indexOf("unit")]=u;return v;});const a=c.auditCsv(t,"2026-12-13",30);assert.equal(a.ok,false);assert.deepEqual(a.findings.map(f=>f.code),["unconvertible_unit","invalid_unit_quantity","invalid_unit_quantity"]);assert.deepEqual(a.counts,{error:3,warning:0});});
