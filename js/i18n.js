// SPDX-License-Identifier: MIT
(function(root){'use strict';
const EN={
  "紙の色に、画面を合わせる。": "Bring screen and print closer together.",
  "印刷した色に近い見本を選んで、プリンターごとの補正の目安を作ります。": "Choose the on-screen swatches closest to your print to create a simple correction profile.",
  "01 基準色を印刷": "01 Print the reference",
  "02 7色を見比べる": "02 Compare 7 colors",
  "03 結果を保存": "03 Save your results",
  "まず、基準色を印刷します": "Start by printing the reference sheet",
  "A4・縦のPDFを開き、これから使う用紙・印刷品質・プリンター設定で印刷してください。": "Open the A4 portrait PDF. Use the same paper, quality, and printer settings you plan to use for your photos.",
  "基準色PDFを開く ↗": "Open reference PDF ↗",
  "用紙に色が出ていることを確かめてから、調整を始めてください。同じ照明の下で紙と画面を見比べます。": "Check that the sheet printed in color. Compare paper and screen under the same lighting.",
  "プリンター名（任意）": "Printer name (optional)",
  "用紙の種類": "Paper type",
  "印刷品質": "Print quality",
  "例：リビングのプリンター": "e.g. Home printer",
  "例：普通紙": "e.g. Plain paper",
  "例：標準": "e.g. Standard",
  "印刷できたので、調整する →": "The sheet is printed — start →",
  "最初からやり直す": "Start over",
  "調整の進捗": "Calibration progress",
  "印刷された色に最も近い色をクリックしてください。": "Click the color closest to the printed color.",
  "クリックすると次の色へ進みます。数字は色の濃さの目安です。印刷した同じ番号の色と比べてください。": "A click advances to the next color. Numbers indicate density. Compare the matching color number on your printed sheet.",
  "近い色が見つからないとき：1％刻みで選ぶ": "Need a closer match? Adjust in 1% steps",
  "見比べる濃さ": "Density to compare",
  "← 前の色に戻る": "← Previous color",
  "判別が難しいのでスキップ →": "Hard to tell — skip →",
  "調整結果": "Your calibration results",
  "色": "Color",
  "選んだ濃さ": "Selected density",
  "補正係数": "Correction factor",
  "見直す": "Review",
  "結果をJSONで保存": "Save profile as JSON",
  "AI用補正指示をコピー": "Copy AI correction instructions",
  "指示をテキストで保存": "Save instructions as text",
  "AI用補正指示を確認・手動コピー": "View or manually copy AI instructions",
  "AI用補正指示": "AI correction instructions",
  "新しく調整する": "New calibration",
  "保存した結果を開く": "Open a saved profile",
  "以前保存したJSONから結果を確認できます。": "Load a previously saved JSON profile to review the results.",
  "JSONを読み込む": "Load JSON",
  "目視による、簡易的な補正です。": "This is a simple visual adjustment.",
  "測色器やICCプロファイルによる厳密な色管理とは異なります。このアプリは補正係数を算出するもので、画像やOS・プリンタードライバーの設定は変更しません。画像や個人情報を外部に送信しません。": "This is not precise color management with a measuring device or ICC profile. This app calculates correction factors; it does not change images, OS settings, or printer drivers. Images and personal information are not sent anywhere.",
  "ローカルで、気軽に色合わせ。": "Simple color matching, locally.",
  "0.2.0 · オフライン": "0.2.0 · Offline",
  "色 {n} / 7": "Color {n} / 7",
  "{name}を見比べる": "Compare {name}",
  "{name} {n}％を選ぶ": "Choose {name} {n}%",
  "{n}％を選ぶ": "Choose {n}%",
  "プリンター名なし": "Unnamed printer",
  "未記入": "Not specified",
  "用紙": "Paper",
  "品質": "Quality",
  "調整日時": "Calibrated",
  "基準濃度": "Reference density",
  "{count}/7色を測定しました。": "{count}/7 colors measured.",
  "スキップした色は未測定です。必要に応じて「選び直す」で追加できます。": "Skipped colors are unmeasured. Use “Choose again” to add a measurement.",
  "各色は「選び直す」で修正できます。": "Use “Choose again” to revise any color.",
  "この結果は画像へ自動適用されません。": "These results are not automatically applied to an image.",
  "スキップ": "Skipped",
  "未測定": "Unmeasured",
  "選び直す": "Choose again",
  "{name}を選び直す": "Choose {name} again",
  "調整結果をリセットします。必要な結果は先に保存してください。": "Reset the calibration? Save any results you need first.",
  "新しい調整を始められます。印刷条件を確認してください。": "Ready for a new calibration. Check your print settings.",
  "JSONの保存を開始しました。": "JSON download started.",
  "テキストの保存を開始しました。": "Text download started.",
  "AI用補正指示をコピーしました。": "AI correction instructions copied.",
  "自動コピーできませんでした。選択された文章を Ctrl+C / Command+C でコピーするか、テキストで保存してください。": "Automatic copy failed. Copy the selected text with Ctrl+C / Command+C, or save it as a text file.",
  "100KB以下のJSONファイルを選んでください。": "Choose a JSON file of 100 KB or less.",
  "現在の調整を、読み込んだ結果に置き換えますか？": "Replace the current calibration with this saved profile?",
  "保存した結果を読み込みました。": "Saved profile loaded.",
  "読み込みできません：": "Could not load: ",
  "印刷条件の形式が正しくありません。": "Invalid print settings.",
  "7色分の選択結果が必要です。": "Seven color selections are required.",
  "JSONのサイズが大きすぎます。": "The JSON file is too large.",
  "JSONファイルを読み取れませんでした。": "Could not read the JSON file.",
  "対応していない補正ファイルです。": "Unsupported correction profile.",
  "調整日時が正しくありません。": "Invalid calibration date.",
  "色の情報が重複または不足しています。": "Color entries are missing or duplicated.",
  "補正係数と選択濃度が一致しません。": "Correction factors do not match the selected densities.",
  "濃さは20〜100％の整数で指定してください。": "Density must be an integer from 20 to 100%.",
  "未知の色です。": "Unknown color."
};
const names={red:'Red',green:'Green',blue:'Blue',cyan:'Cyan',magenta:'Magenta',yellow:'Yellow',gray:'Gray'};
let language='ja';const staticTexts=[],staticAttributes=[];
function t(key,values={}){const template=language==='en'?(EN[key]??key):key;return template.replace(/\{(\w+)\}/g,(_,k)=>String(values[k]??'{'+k+'}'));}
function color(id){return language==='en'?names[id]:root.LCA.COLORS.find(c=>c.id===id).name;}
function setLanguage(value,notify=true){language=value==='ja'?'ja':'en';document.documentElement.lang=language;document.getElementById('language').value=language;
for(const item of staticTexts)if(item.node.isConnected)item.node.nodeValue=item.prefix+t(item.source)+item.suffix;
for(const item of staticAttributes)item.node.setAttribute(item.attribute,t(item.source));
for(const link of document.querySelectorAll('[data-reference-pdf]'))link.href=language==='en'?'pdf/color_test_A4_en.pdf':'pdf/color_test_A4.pdf';
try{localStorage.setItem('lca-language',language);}catch{}
if(notify)document.dispatchEvent(new Event('lca-languagechange'));}
function init(){const walk=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let node;while((node=walk.nextNode())){if(node.parentElement.closest('script,style,.locale-switch'))continue;const raw=node.nodeValue,source=raw.trim();if(Object.hasOwn(EN,source))staticTexts.push({node,source,prefix:raw.slice(0,raw.indexOf(source)),suffix:raw.slice(raw.indexOf(source)+source.length)});}
for(const node of document.querySelectorAll('[placeholder],[aria-label]'))for(const attribute of ['placeholder','aria-label']){const source=node.getAttribute(attribute);if(Object.hasOwn(EN,source))staticAttributes.push({node,attribute,source});}
let preferred;try{preferred=localStorage.getItem('lca-language');}catch{}
const requested=new URLSearchParams(location.search).get('lang');setLanguage(['ja','en'].includes(requested)?requested:['ja','en'].includes(preferred)?preferred:navigator.language?.startsWith('ja')?'ja':'en',false);
document.getElementById('language').onchange=e=>setLanguage(e.target.value);}
root.LCALocale={t,color,init,setLanguage,get language(){return language;},get percent(){return language==='ja'?'％':'%';}};
})(globalThis);
