'use strict';
const {test}=require('node:test');const assert=require('node:assert/strict');
const C=require('../js/calibration.js'),P=require('../js/profile.js'),AI=require('../js/ai_export.js');
const meta={printer:'テスト機',paper:'普通紙',quality:'標準'};
const selections=[75,60,55,65,70,60,null];
test('60% reference matches all seven requested RGB values',()=>{
for(const c of C.COLORS){assert.deepEqual(C.swatchRGB(c.id,60),c.rgb);for(let n=20;n<=100;n++){assert.ok(C.swatchRGB(c.id,n).every(v=>Number.isInteger(v)&&v>=0&&v<=255));}}});
test('correction math and specified example',()=>{assert.equal(C.correctionFactor(75),.8);assert.equal(60*C.correctionFactor(75),48);assert.equal(C.correctionFactor(60),1);assert.equal(C.correctionFactor(20),3);assert.equal(C.correctionFactor(100),.6);assert.equal(C.correctionFactor(55).toFixed(3),'1.091');});
test('invalid densities rejected',()=>{for(const n of [0,19,101,NaN,Infinity,'60',null,undefined,60.5])assert.throws(()=>C.correctionFactor(n));});
test('profile round trip preserves timestamp, metadata, fine values, skips',()=>{const p=P.create(meta,[21,60,55,65,70,60,null]);assert.deepEqual(P.parse(JSON.stringify(p)),p);assert.equal(p.colors[6].correctionFactor,null);});
test('unsafe or malformed imports rejected without trusting stored coefficients',()=>{
const valid=P.create(meta,selections);for(const mutate of [p=>p.schemaVersion=2,p=>p.baselineDensity=50,p=>p.adjustedAt='bad',p=>p.colors[0].selectedDensity=0,p=>p.colors[0].correctionFactor=5,p=>p.colors[6].correctionFactor=1,p=>p.colors[0].id='green',p=>p.metadata.paper={},p=>p.method='other']){const p=structuredClone(valid);mutate(p);assert.throws(()=>P.parse(JSON.stringify(p)));}
for(const t of ['{','null','[]',' '.repeat(100001)])assert.throws(()=>P.parse(t));});
test('AI uses actual measured values, protects skipped colors and original pixels',()=>{const s=AI.generate(P.create(meta,selections));assert.ok(s.includes('赤：0.800'));assert.ok(s.includes('青：1.091'));assert.ok(s.includes('未測定（スキップ）：グレー'));assert.ok(!s.includes('グレー：1.000'));assert.ok(s.includes('ピクセル単位'));assert.ok(s.includes('透明度'));const none=AI.generate(P.create(meta,Array(7).fill(null)));assert.ok(none.includes('色補正は行わず'));});
