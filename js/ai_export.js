// SPDX-License-Identifier: MIT
(function(root){'use strict';
function generate(profile){const measured=profile.colors.filter(c=>c.selectedDensity!==null);const skipped=profile.colors.filter(c=>c.selectedDensity===null);return `添付画像を印刷用に色補正してください。

以下はプリンターの印刷結果を目視測定して算出した簡易補正係数です。
${measured.length?measured.map(c=>`- ${c.name}：${c.correctionFactor.toFixed(3)}`).join('\n'):'- 測定済みの色はありません。色補正は行わず、再測定を案内してください。'}
${skipped.length?'\n未測定（スキップ）：'+skipped.map(c=>c.name).join('、')+'。未測定の色の係数を推測しないでください。\n':''}
基準濃度は60％です。補正係数 = 60 ÷ 選択された濃度。
これは線形近似による簡易補正で、ICCプロファイルではありません。

画像生成による描き直しは行わず、Pythonなどを使用したピクセル単位の画像処理によって補正してください。
元画像の構図、文字、縦横比、解像度、透明度を維持してください。

7色の補正係数はRGB各チャンネルにそのまま乗算できる値ではありません。混合色への補正方法は別途検証が必要です。採用する混合色の補正方法と仮定、色域外の処理を説明してください。未測定の色を含む場合は、その扱いと制限も説明してください。色管理情報の扱いを説明し、元画像を保持したうえで、補正後の画像をファイルとして出力してください。`;}
async function copy(text){if(root.navigator?.clipboard?.writeText){try{await navigator.clipboard.writeText(text);return true;}catch{ /* file:// fallback */ }}const area=document.createElement('textarea');area.value=text;area.style.position='fixed';area.style.left='-9999px';document.body.append(area);area.select();let ok=false;try{ok=document.execCommand('copy');}catch{}finally{area.remove();}return ok;}
const api={generate,copy};root.LCAAI=api;if(typeof module!=='undefined')module.exports=api;
})(typeof globalThis!=='undefined'?globalThis:this);
