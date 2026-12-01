const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { chromium } = require(process.env.HAGO_PLAYWRIGHT || 'playwright');

const root = path.resolve(__dirname, '..');
const target = process.env.HAGO_URL || pathToFileURL(path.join(root, 'dist/index.html')).href;
const baseline = process.env.HAGO_BASELINE;
const resultFile=process.env.HAGO_QA_RESULT||'results.json';
const routes = ['about', 'help', 'contact', 'safety', 'policy/terms', 'policy/privacy',
 'policy/children', 'policy/community', 'policy/bullying', 'policy/cookies', 'law-enforcement'];
const channels = ['apple','google','apk','xiaomi','oppo','vivo','huawei'];
const errors = [];
const output = [];
const selectors = ['#site-header .brand','.header-tools .language','.header-tools .recharge',
 '.header-tools .header-download','#menu-toggle','#hello .hero-media-video','.screen-nav',
 '#mobile-home-downloads','.compact-footer','#hello .desktop-downloads .download-module',
 '#site-footer','.page-intro','.about-values','.contact-layout','#contact-form','#faq-search'];

let loadId=0;
function url(base, language, route) {
 const result = new URL(base);
 result.searchParams.set('lang', language); result.searchParams.set('qa',String(++loadId));
 result.hash = '/'+route;
 return result.href;
}

async function measure(page, additional = []) {
 return page.evaluate(items => Object.fromEntries(items.flatMap(selector => {
  const node = document.querySelector(selector);
  if (!node?.getClientRects().length) return [];
  const { x, y, width, height } = node.getBoundingClientRect();
  return [[selector,[x,y,width,height].map(n=>Math.round(n*100)/100)]];
 })), [...selectors, ...additional]);
}

async function ready(page, address) {
 await page.goto(address,{waitUntil:'domcontentloaded'});
 await page.evaluate(() => document.fonts.ready);
 await page.waitForTimeout(90);
}

async function run() {
 const browser = await chromium.launch({executablePath: process.env.HAGO_CHROME,headless:true});
 try {
 for (const [width,height] of [[1440,900],[390,844]]) {
  const context = await browser.newContext({viewport:{width,height},reducedMotion:"reduce"});
  const page = await context.newPage();
  page.on('pageerror',e=>errors.push(e.message));
  page.on('response',response=>{if(response.status()>=400&&response.url().startsWith(new URL(target).origin)) errors.push(response.status()+' '+response.url());});
  const reference = baseline && await context.newPage();
  if(reference) await reference.route('**/*.mp4',route=>route.abort());
  for (const lang of ['en','id','hi','zh']) {
   const entry = {width,height,lang,diffs:{}, textIssues:{}};
   output.push(entry); console.log(width,height,lang);
   async function audit(route, additional = []) {
    await ready(page,url(target,lang,route));
    const issues = await page.locator('html').getAttribute('data-alignment-issues');
    if(issues&&issues!=='[]')entry.textIssues[route]=JSON.parse(issues);
    if(!reference)return;
    await ready(reference,url(baseline,lang,route));
    const first=await measure(page,additional), second=await measure(reference,additional);
    const deltas=Object.fromEntries(Object.keys(first).filter(k=>second[k]).map(k=>
     [k,first[k].map((v,i)=>Math.round((v-second[k][i])*100)/100)]).filter(([,d])=>d.some(x=>Math.abs(x)>1)));
    if(Object.keys(deltas).length)entry.diffs[route]=deltas;
   }
   await audit('home',['.app-identity','#download-dock-slot','.screen-nav [data-slide="1"]','.screen-nav [data-slide="5"]']);
   const hero=await page.locator('#hello .hero-media-video').boundingBox();
   assert(Math.abs(hero.width/hero.height-(width>680?16/9:9/16))<.01);
   assert.equal(await page.locator('video').count(),0);
   assert.equal(await page.locator('.home-slide[id] img.scene-artwork[src*="placeholder-feature"]').count(),5);
   assert.equal(await page.locator('#language').inputValue(),lang);
   if(lang==='zh') await page.screenshot({path:path.join(root,'qa',width+'-home.png'),animations:'disabled'});
   await page.locator('#language').selectOption(lang==='en'?'zh':'en');
   assert.equal(await page.locator('html').getAttribute('lang'),lang==='en'?'zh-CN':'en');
   await ready(page,url(target,lang,'home'));
   const store=page.locator(width>680?'#hello .desktop-downloads':'#mobile-home-downloads');
   await store.locator('[data-action="more-downloads"]').click();
   const dialog=page.locator('[role=dialog]');
   assert.deepEqual(await dialog.locator('[data-channel]').evaluateAll(nodes=>nodes.map(n=>n.dataset.channel)),channels.slice(3));
   await dialog.locator('[data-channel=xiaomi]').click();
   assert(await page.locator('#toast').textContent());
   await page.keyboard.press('Escape');
   assert.equal(await dialog.count(),0);
   await page.evaluate(()=>{window.open=(address)=>{window.lastDestination=address;};});
   await store.locator('[data-channel=apple]').click();
   assert.match(await page.evaluate(()=>window.lastDestination),/id1400667917/);
   await store.locator('[data-channel=google]').click();
   assert.match(await page.evaluate(()=>window.lastDestination),/com\.yy\.hiyo/);
   await store.locator('[data-channel=apk]').click();
   assert.match(await page.evaluate(()=>window.lastDestination),/o-static\.ihago\.net.*\.apk/);
   assert.match(await page.locator('.header-tools .recharge').getAttribute('href'),/^https:\/\/www\.ihago\.net\/a\/recharge\//);
   for(const id of ['voice','live','pk','games','creator']){
    const index=['voice','live','pk','games','creator'].indexOf(id)+1;
    await page.locator('[data-slide="'+index+'"]').click();
    await page.waitForTimeout(90);
    const sceneArt=page.locator('#'+id+' .scene-artwork');
    assert.equal(await sceneArt.evaluate(img=>img.naturalWidth+':'+img.naturalHeight),'720:1280');
    if(lang==='zh'&&id==='voice') await page.screenshot({path:path.join(root,'qa',width+'-feature.png'),animations:'disabled'});
    if(reference){
     await reference.locator('[data-slide="'+index+'"]').click();
     await reference.waitForTimeout(90);
     const extra=['#'+id+' .scene-visual','#'+id+' .scene-artwork','#'+id+' .desktop-downloads .download-module'];
     const a=await measure(page,extra),b=await measure(reference,extra);
     const diffs=Object.fromEntries(extra.filter(k=>a[k]&&b[k]).map(k=>
      [k,a[k].map((v,i)=>Math.round((v-b[k][i])*100)/100)]).filter(([,d])=>d.some(x=>Math.abs(x)>1)));
     if(Object.keys(diffs).length)entry.diffs[id]=diffs;
    }
   }
   for(const route of routes){
    await audit(route);
    assert(await page.locator('main h1').first().textContent());
    if(['policy/terms','policy/privacy','policy/children'].includes(route)){
     assert((await page.locator('.legal-article').textContent()).length>1000);
     assert.equal(await page.locator('.legal-article').getAttribute('lang'),lang==='zh'?'en':lang);
    }
    if(route==='help'){
     const search=page.locator('#faq-search');
     await search.fill('zzzzzzzz');
     assert.match(await page.locator('#faq-count').textContent(),/^0/);
     await search.clear();
     assert.match(await page.locator('#faq-count').textContent(),/^9/);
    }
    if(route==='contact'){
     const form=page.locator('#contact-form');
     assert(!(await form.evaluate(node=>node.checkValidity())));
     await form.locator('input[type=email]').fill('test@example.com');
     await form.locator('input:not([type]),input[type=text]').first().fill('Review');
     await form.locator('select').selectOption({index:1});
     await form.locator('textarea').fill('This message only checks the browser validation.');
     await form.locator('input[type=checkbox]').check();
     assert(await form.evaluate(node=>node.checkValidity()));
     await form.locator('[type=submit]').click();
     assert(await page.locator('#form-result').innerText());
    }
    if(route==='policy/cookies'){
     await page.locator('main [data-action=cookies]').click();
     assert.equal(await dialog.count(),1);
     await dialog.locator('[data-action=cookie-save]').click();
     assert.equal(await dialog.count(),0);
     assert(await page.evaluate(()=>localStorage.getItem('hago-preview-cookies')));
    }
   }
  }
  await context.close();
 }
 }finally{
  fs.writeFileSync(path.join(root,'qa/'+resultFile),JSON.stringify({target,baseline,errors,output},null,2));
  await browser.close();
 }
 assert.deepEqual(errors,[]);
}
run().catch(error=>{console.error(error);process.exitCode=1;});

