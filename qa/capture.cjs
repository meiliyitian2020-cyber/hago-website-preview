const assert=require('node:assert/strict');
const path=require('node:path');
const { chromium }=require(process.env.HAGO_PLAYWRIGHT||'playwright');
const base=process.env.HAGO_URL||'https://meiliyitian2020-cyber.github.io/hago-website-preview/';
const output=__dirname;
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.HAGO_CHROME});
 try{
  for(const [width,height] of [[1440,900],[390,844]]){
   const context=await browser.newContext({viewport:{width,height},reducedMotion:'reduce'});
   const page=await context.newPage();
   const errors=[];
   page.on('pageerror',error=>errors.push(error.message));
   const response=await page.goto(base+'?lang=zh&review=20261201#/home');
   assert.equal(response.status(),200);
   await page.evaluate(()=>document.fonts.ready);
   await page.locator('.home-stage[data-screen="0"]').waitFor();
   assert.match(await page.title(),/^Hago/);
   assert(await page.locator('#hello .hero-loop-freeze').evaluate(image=>image.complete&&image.naturalWidth>0));
   assert(await page.locator('#site-header .brand img').evaluate(image=>image.complete&&image.naturalWidth>0));
   await page.screenshot({path:path.join(output,width+'-home.png')});
   await page.locator('[data-slide="1"]').click();
   await page.locator('#voice.is-active').waitFor();
   await page.screenshot({path:path.join(output,width+'-feature.png')});
   assert.deepEqual(errors,[]);
   assert.deepEqual(await context.cookies(),[]);
   console.log(width+'×'+height, response.status(),page.url(),errors);
   await context.close();
  }
 }finally{await browser.close();}
})().catch(error=>{console.error(error);process.exitCode=1;});
