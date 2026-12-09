// SPDX-License-Identifier: MIT
(function(root){'use strict';
const C=root.LCA || require('./calibration.js');
function metadata(m){const out={};for(const key of ['printer','paper','quality']){if(typeof m?.[key]!=='string'||m[key].length>200)throw new Error('印刷条件の形式が正しくありません。');out[key]=m[key];}return out;}
function create(meta,selections,date=new Date().toISOString()){
if(!Array.isArray(selections)||selections.length!==7)throw new Error('7色分の選択結果が必要です。');
return {app:'LazilyColorAdjust',version:'0.2.0',schemaVersion:1,method:'linear-density-ratio-v1',colorSpace:'sRGB',baselineDensity:60,adjustedAt:date,metadata:metadata(meta),colors:C.COLORS.map((c,i)=>({id:c.id,name:c.name,selectedDensity:selections[i]===null?null:C.validateDensity(selections[i]),correctionFactor:selections[i]===null?null:C.correctionFactor(selections[i])}))};}
function parse(text){if(typeof text!=='string'||text.length>100000)throw new Error('JSONのサイズが大きすぎます。');let p;try{p=JSON.parse(text);}catch{throw new Error('JSONファイルを読み取れませんでした。');}
if(p?.app!=='LazilyColorAdjust'||p.schemaVersion!==1||p.method!=='linear-density-ratio-v1'||p.colorSpace!=='sRGB'||p.baselineDensity!==60||!Array.isArray(p.colors)||p.colors.length!==7)throw new Error('対応していない補正ファイルです。');
if(typeof p.adjustedAt!=='string'||!/^\d{4}-\d{2}-\d{2}T/.test(p.adjustedAt)||!Number.isFinite(Date.parse(p.adjustedAt)))throw new Error('調整日時が正しくありません。');
const selections=C.COLORS.map(c=>{const matches=p.colors.filter(x=>x?.id===c.id);if(matches.length!==1)throw new Error('色の情報が重複または不足しています。');return matches[0].selectedDensity;});
const canonical=create(p.metadata,selections,p.adjustedAt);
for(const c of canonical.colors){const original=p.colors.find(x=>x.id===c.id);if(c.correctionFactor===null?original.correctionFactor!==null:typeof original.correctionFactor!=='number'||Math.abs(c.correctionFactor-original.correctionFactor)>0.000001)throw new Error('補正係数と選択濃度が一致しません。');}
return canonical;}
function download(text,name,type){const url=URL.createObjectURL(new Blob([text],{type}));const a=document.createElement('a');a.href=url;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);}
const api={create,parse,download};root.LCAProfile=api;if(typeof module!=='undefined')module.exports=api;
})(typeof globalThis!=='undefined'?globalThis:this);
