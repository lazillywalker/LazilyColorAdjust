const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const assert=require('node:assert/strict');
const path=require('node:path');const fs=require('node:fs/promises');const {pathToFileURL}=require('node:url');
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME_BIN||undefined,args:['--no-sandbox']});
 try{
  const context=await browser.newContext({offline:true,locale:'en-US',acceptDownloads:true});const page=await context.newPage();const errors=[],external=[];
  page.on('pageerror',e=>errors.push(e.message));page.on('request',r=>{if(/^https?:/.test(r.url()))external.push(r.url());});page.on('dialog',d=>d.accept());
  const url=pathToFileURL(path.resolve(__dirname,'../index.html')).href;
  await page.goto(url);assert.equal(await page.locator('html').getAttribute('lang'),'en');assert.equal(await page.locator('#start').innerText(),'The sheet is printed — start →');
  assert.ok((await page.locator('[data-reference-pdf]').getAttribute('href')).endsWith('color_test_A4_en.pdf'));
  assert.equal(await page.locator('#printer').getAttribute('placeholder'),'e.g. Home printer');
  const qa=process.env.QA_DIR;if(qa){await fs.mkdir(qa,{recursive:true});await page.screenshot({path:path.join(qa,'english-setup.png'),fullPage:true});}
  await page.locator('#printer').fill('My printer');await page.locator('#paper').fill('Plain paper');await page.locator('#quality').fill('Standard');await page.locator('#start').click();
  await page.getByRole('button',{name:'Choose Red 75%',exact:true}).click();assert.equal(await page.locator('#progress').innerText(),'Color 2 / 7');
  await page.locator('#fine summary').click();await page.locator('#fine-range').fill('61');
  await page.locator('#language').selectOption('ja');assert.equal(await page.locator('#fine-range').inputValue(),'61');assert.ok(await page.locator('#fine').getAttribute('open')!==null);
  await page.locator('#language').selectOption('en');assert.equal(await page.locator('#fine-range').inputValue(),'61');
  await page.locator('#back').click();assert.equal(await page.locator('.swatch.selected').innerText(),'75%');await page.getByRole('button',{name:'Choose Red 75%',exact:true}).click();
  for(const color of ['Green','Blue','Cyan','Magenta','Yellow','Gray'])await page.getByRole('button',{name:`Choose ${color} 60%`,exact:true}).click();
  const date=await page.evaluate(()=>document.querySelector('#result-meta').textContent);
  assert.ok((await page.locator('#ai-text').inputValue()).includes('- Red: 0.800'));assert.ok(!(await page.locator('#result').innerText()).match(/[\u3040-\u9fff]/));
  if(qa)await page.screenshot({path:path.join(qa,'english-result.png'),fullPage:true});
  const dPromise=page.waitForEvent('download');await page.locator('#save-json').click();const d=await dPromise;const json=await fs.readFile(await d.path(),'utf8');const data=JSON.parse(json);assert.equal(data.colors[0].correctionFactor,.8);
  await page.locator('#language').selectOption('ja');assert.ok((await page.locator('#ai-text').inputValue()).includes('赤：0.800'));
  await page.locator('#language').selectOption('en');assert.equal(await page.locator('#result-meta').innerText(),date);
  await page.locator('#load-json').setInputFiles({name:'old-profile.json',mimeType:'application/json',buffer:Buffer.from(json.replace('"version": "0.2.0"','"version": "0.1.0"'))});
  await page.waitForFunction(()=>document.querySelector('#status').textContent==='Saved profile loaded.');assert.ok((await page.locator('#result-meta').innerText()).includes('My printer'));
  await page.locator('#load-json').setInputFiles({name:'bad.json',mimeType:'application/json',buffer:Buffer.from('{')});await page.waitForFunction(()=>document.querySelector('#status').textContent==='Could not load: Could not read the JSON file.');
  await page.reload();assert.equal(await page.locator('html').getAttribute('lang'),'en');
  await page.setViewportSize({width:375,height:812});await page.locator('#start').click();assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
  if(qa)await page.screenshot({path:path.join(qa,'english-mobile.png'),fullPage:true});
  await page.goto(url+'?lang=ja');assert.equal(await page.locator('html').getAttribute('lang'),'ja');assert.equal(await page.locator('#start').innerText(),'印刷できたので、調整する →');
  assert.deepEqual(errors,[]);assert.deepEqual(external,[]);
  console.log('PASS bilingual: English default, Japanese/English switching preserves selections/fine controls/timestamp, localized AI/errors/PDF link, old JSON, persistence, English mobile, offline');
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
