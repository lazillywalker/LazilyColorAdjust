// SPDX-License-Identifier: MIT
/* Pure calculations; no DOM, network, or image mutation. */
(function(root){
'use strict';
const COLORS = Object.freeze([
{id:'red',name:'赤',rgb:[255,102,102]}, {id:'green',name:'緑',rgb:[102,255,102]},
{id:'blue',name:'青',rgb:[102,102,255]}, {id:'cyan',name:'シアン',rgb:[102,255,255]},
{id:'magenta',name:'マゼンタ',rgb:[255,102,255]}, {id:'yellow',name:'黄色',rgb:[255,255,102]},
{id:'gray',name:'グレー',rgb:[102,102,102]}
].map(c=>Object.freeze({...c,rgb:Object.freeze(c.rgb)})));
const BASELINE = 60;
function validateDensity(n){if(!Number.isInteger(n)||n<20||n>100)throw new Error('濃さは20〜100％の整数で指定してください。');return n;}
function correctionFactor(density){return BASELINE/validateDensity(density);}
function swatchRGB(id,density){validateDensity(density);const c=COLORS.find(c=>c.id===id);if(!c)throw new Error('未知の色です。');return c.rgb.map(v=>Math.round(255-(255-v)*density/BASELINE));}
const api=Object.freeze({COLORS,BASELINE,validateDensity,correctionFactor,swatchRGB});
root.LCA=api;if(typeof module!=='undefined')module.exports=api;
})(typeof globalThis!=='undefined'?globalThis:this);
