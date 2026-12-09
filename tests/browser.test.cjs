// Development verification only: PLAYWRIGHT_MODULE may point to an installed playwright.
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const assert=require('node:assert/strict');
const path=require('node:path');
const fs=require('node:fs/promises');
const {pathToFileURL}=require('node:url');
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME_BIN||undefined,args:['--no-sandbox']});
 try{
 const context=await browser.newContext({offline:true,acceptDownloads:true,locale:'ja-JP'});
 const page=await context.newPage();const errors=[],external=[];
 page.on('pageerror',e=>errors.push(e.message));page.on('request',r=>{if(/^https?:/.test(r.url()))external.push(r.url());});
 page.on('dialog',d=>d.accept());
 await page.goto(pathToFileURL(path.resolve(__dirname,'../index.html')).href);
 assert.equal(await page.title(),'LazilyColorAdjust');
 await page.locator('#printer').fill('テストプリンター');await page.locator('#paper').fill('普通紙');await page.locator('#quality').fill('標準');
 const qa=process.env.QA_DIR;if(qa){await fs.mkdir(qa,{recursive:true});await page.screenshot({path:path.join(qa,'setup.png'),fullPage:true});}
 await page.locator('#start').click();assert.equal(await page.locator('.swatch').count(),17);
 await page.getByRole('button',{name:'赤 75％を選ぶ',exact:true}).click();
 await page.locator('#back').click();assert.equal(await page.locator('.swatch.selected').innerText(),'75％');
 await page.getByRole('button',{name:'赤 75％を選ぶ',exact:true}).click();
 await page.locator('#skip').click();
 await page.locator('#fine summary').click();await page.locator('#fine-range').fill('55');await page.locator('#fine-pick').click();
 if(qa)await page.screenshot({path:path.join(qa,'adjust.png'),fullPage:true});
 for(const name of ['シアン 65％を選ぶ','マゼンタ 70％を選ぶ','黄色 60％を選ぶ','グレー 65％を選ぶ'])await page.getByRole('button',{name,exact:true}).click();
 assert.equal(await page.locator('#result-rows tr').count(),7);assert.ok((await page.locator('#result').innerText()).includes('0.800'));
 assert.ok((await page.locator('#ai-text').inputValue()).includes('未測定（スキップ）：緑'));
 await page.getByRole('button',{name:'緑を選び直す',exact:true}).click();await page.getByRole('button',{name:'緑 60％を選ぶ',exact:true}).click();
 assert.ok((await page.locator('#result-notice').innerText()).startsWith('7/7'));
 if(qa)await page.screenshot({path:path.join(qa,'result.png'),fullPage:true});
 const downloaded=page.waitForEvent('download');await page.locator('#save-json').click();const d=await downloaded;const content=await fs.readFile(await d.path(),'utf8');const data=JSON.parse(content);assert.equal(data.colors[0].correctionFactor,.8);assert.equal(data.colors[2].selectedDensity,55);
 const txtDownload=page.waitForEvent('download');await page.locator('#save-ai').click();const txt=await txtDownload;assert.ok((await fs.readFile(await txt.path(),'utf8')).includes('赤：0.800'));
 await page.locator('#new').click();assert.equal(await page.locator('#setup').isVisible(),true);
 await page.locator('#load-json').setInputFiles({name:'profile.json',mimeType:'application/json',buffer:Buffer.from(content)});
 assert.equal(await page.locator('#result').isVisible(),true);assert.equal(await page.locator('#printer').inputValue(),'テストプリンター');assert.ok((await page.locator('#result-meta').innerText()).includes('テストプリンター'));
 await page.locator('#load-json').setInputFiles({name:'bad.json',mimeType:'application/json',buffer:Buffer.from('{')});await page.waitForFunction(()=>document.querySelector('#status').textContent.includes('読み込みできません'));assert.equal(await page.locator('#result').isVisible(),true);
 // Exercise both copy failure fallback and copy success UI without depending on a host clipboard.
 await page.evaluate(()=>{Object.defineProperty(navigator,'clipboard',{value:undefined,configurable:true});document.execCommand=()=>false;});
 await page.locator('#copy-ai').click();await page.waitForFunction(()=>document.querySelector('#status').textContent.includes('自動コピーできません'));assert.equal(await page.locator('#ai-text').isVisible(),true);
 await page.evaluate(()=>{document.execCommand=()=>true;});await page.locator('#copy-ai').click();await page.waitForFunction(()=>document.querySelector('#status').textContent.includes('コピーしました'));
 await page.setViewportSize({width:375,height:812});await page.locator('#new').click();await page.locator('#start').click();assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
 if(qa)await page.screenshot({path:path.join(qa,'mobile.png'),fullPage:true});
 await page.locator('#restart').click();assert.equal(await page.locator('#setup').isVisible(),true);
 await page.locator('#start').click();for(let i=0;i<7;i++)await page.locator('#skip').click();assert.ok((await page.locator('#ai-text').inputValue()).includes('色補正は行わず'));
 assert.deepEqual(errors,[]);assert.deepEqual(external,[]);
 console.log('PASS: offline file://, 17 swatches, navigation, fine selection, skip, review, JSON/TXT downloads, round-trip, malformed import, clipboard fallback UI, mobile layout, reset, all-skipped, no network or JS errors');
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
