// SPDX-License-Identifier: MIT
(function(){
'use strict';
const $=id=>document.getElementById(id), C=LCA, I=LCALocale, t=I.t;
let selections=Array(7).fill(null),index=0,profile=null,returnToResults=false;
function status(s){$('status').textContent=s;}
function show(id){for(const section of ['setup','adjust','result'])$(section).hidden=section!==id;}
function meta(){return {printer:$('printer').value.trim(),paper:$('paper').value.trim(),quality:$('quality').value.trim()};}
function rgb(id,n){return `rgb(${C.swatchRGB(id,n).join(',')})`;}
function focusTitle(id){$(id).tabIndex=-1;$(id).focus();}
function fine(){const n=Number($('fine-range').value);$('fine-value').textContent=n+I.percent;$('fine-patch').style.backgroundColor=rgb(C.COLORS[index].id,n);$('fine-text').textContent=t('{n}％を選ぶ',{n});}
function render(){
 show('adjust');const c=C.COLORS[index],name=I.color(c.id);
 $('progress').textContent=t('色 {n} / 7',{n:index+1});$('progress-bar').value=index+1;
 $('color-title').textContent=`${index+1}. `+t('{name}を見比べる',{name});$('back').disabled=index===0;$('swatches').replaceChildren();
 for(let n=20;n<=100;n+=5){const b=document.createElement('button');b.className='swatch'+(selections[index]===n?' selected':'');
 b.setAttribute('aria-label',t('{name} {n}％を選ぶ',{name,n}));b.setAttribute('aria-pressed',String(selections[index]===n));
 const patch=document.createElement('span');patch.className='patch';patch.style.backgroundColor=rgb(c.id,n);
 const label=document.createElement('strong');label.textContent=n+I.percent;b.append(patch,label);b.onclick=()=>pick(n);$('swatches').append(b);}
 $('fine').open=false;$('fine-range').value=selections[index]??60;fine();focusTitle('color-title');
}
function pick(n){selections[index]=n;status('');if(returnToResults){returnToResults=false;finish();}else if(index<6){index++;render();}else finish();}
function finish(){profile=LCAProfile.create(meta(),selections);results();}
function results(){
 show('result');const m=profile.metadata;
 $('result-meta').textContent=`${m.printer||t('プリンター名なし')} / ${t('用紙')}: ${m.paper||t('未記入')} / ${t('品質')}: ${m.quality||t('未記入')} / ${t('調整日時')}: ${new Date(profile.adjustedAt).toLocaleString(I.language==='ja'?'ja-JP':'en-GB')} / ${t('基準濃度')}: 60${I.percent}`;
 const count=profile.colors.filter(c=>c.selectedDensity!==null).length;
 $('result-notice').textContent=t('{count}/7色を測定しました。',{count})+' '+t(count<7?'スキップした色は未測定です。必要に応じて「選び直す」で追加できます。':'各色は「選び直す」で修正できます。')+' '+t('この結果は画像へ自動適用されません。');
 $('result-rows').replaceChildren();
 profile.colors.forEach((c,i)=>{const tr=document.createElement('tr'),name=document.createElement('td'),dot=document.createElement('span');dot.className='dot';dot.style.backgroundColor=rgb(c.id,60);name.append(dot,document.createTextNode(I.color(c.id)));tr.append(name);
 for(const text of [c.selectedDensity===null?t('スキップ'):c.selectedDensity+I.percent,c.correctionFactor===null?t('未測定'):c.correctionFactor.toFixed(3)]){const td=document.createElement('td');td.textContent=text;tr.append(td);}
 const td=document.createElement('td'),b=document.createElement('button');b.className='secondary';b.textContent=t('選び直す');b.setAttribute('aria-label',t('{name}を選び直す',{name:I.color(c.id)}));b.onclick=()=>{index=i;returnToResults=true;render();};td.append(b);tr.append(td);$('result-rows').append(tr);});
 $('ai-text').value=LCAAI.generate(profile,I.language);focusTitle('result');
}
function reset(){if(!confirm(t('調整結果をリセットします。必要な結果は先に保存してください。')))return;selections=Array(7).fill(null);profile=null;returnToResults=false;index=0;show('setup');status(t('新しい調整を始められます。印刷条件を確認してください。'));focusTitle('start');}
$('start').onclick=()=>{index=0;returnToResults=false;render();status('');};
$('back').onclick=()=>{if(index>0){index--;render();}};$('skip').onclick=()=>pick(null);$('restart').onclick=reset;$('new').onclick=reset;
$('fine-range').oninput=fine;$('fine-pick').onclick=()=>pick(Number($('fine-range').value));
$('save-json').onclick=()=>{LCAProfile.download(JSON.stringify(profile,null,2)+'\n','LazilyColorAdjust-profile.json','application/json;charset=utf-8');status(t('JSONの保存を開始しました。'));};
$('save-ai').onclick=()=>{LCAProfile.download($('ai-text').value,'LazilyColorAdjust-AI.txt','text/plain;charset=utf-8');status(t('テキストの保存を開始しました。'));};
$('copy-ai').onclick=async()=>{const ok=await LCAAI.copy($('ai-text').value);if(ok)status(t('AI用補正指示をコピーしました。'));else{$('ai-text').closest('details').open=true;$('ai-text').focus();$('ai-text').select();status(t('自動コピーできませんでした。選択された文章を Ctrl+C / Command+C でコピーするか、テキストで保存してください。'));}};
$('load-json').onchange=async e=>{const file=e.target.files[0];if(!file)return;try{
 if(file.size>100000)throw new Error('100KB以下のJSONファイルを選んでください。');
 const loaded=LCAProfile.parse(await file.text());if(profile||selections.some(n=>n!==null)){if(!confirm(t('現在の調整を、読み込んだ結果に置き換えますか？')))return;}
 profile=loaded;selections=loaded.colors.map(c=>c.selectedDensity);for(const key of ['printer','paper','quality'])$(key).value=loaded.metadata[key];returnToResults=false;results();status(t('保存した結果を読み込みました。'));
 }catch(err){status(t('読み込みできません：')+t(err.message));}finally{e.target.value='';}};
I.init();
document.addEventListener('lca-languagechange',()=>{status('');if(!$('adjust').hidden){const value=$('fine-range').value,open=$('fine').open;render();$('fine-range').value=value;$('fine').open=open;fine();}else if(!$('result').hidden)results();});
})();
