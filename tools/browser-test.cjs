// Optional smoke test. Provide Playwright through NODE_PATH or a parent directory.
const {chromium}=require('playwright'),path=require('node:path'),assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url');
(async()=>{
 const base=pathToFileURL(path.join(__dirname,'..','index.html')).href;
 const b=await chromium.launch({channel:'msedge',headless:true,args:['--disable-gpu','--disable-crash-reporter','--disable-breakpad'],timeout:12000});
 try{
 for(const width of [1400,390]){
 const p=await b.newPage({viewport:{width,height:900}}),err=[];
 p.on('pageerror',e=>err.push(e.message));
 await p.goto(base);await p.waitForSelector('#graph',{timeout:5000});
 if(process.env.EIE_PREVIEW)await p.screenshot({path:path.join(process.env.EIE_PREVIEW,'page'+width+'.png')});
 assert.equal(await p.locator('#list a').count(),21);
 if(width<800)await p.click('#menu');
 await p.selectOption('#type','file');assert.equal(await p.locator('#list a').count(),6);
 await p.selectOption('#type','project');assert.equal(await p.locator('#list a').count(),2);
 await p.selectOption('#type','');
 await p.fill('#search','check_trace.py');assert.equal(await p.locator('#list a').count(),1);
 await p.fill('#search','眼图');assert.equal(await p.locator('#list a').count(),1);
 await p.locator('#list a').first().click();await p.waitForSelector('h2:text("眼图")',{timeout:5000});
 for(const [id,n] of [['rf',6],['comm',8]])for(let i=0;i<n;i++){
 await p.goto(base+'#'+id+'/'+i);
 await p.waitForFunction(([id,i])=>document.querySelector('#tabs a.on')?.getAttribute('href')==='#'+id+'/'+i,[id,i],{timeout:4000});
 assert(await p.evaluate(()=>document.body.scrollWidth<=innerWidth+1));
 const val=await p.inputValue('#range');
 await p.locator('#range').evaluate(el=>{el.value=el.max;el.dispatchEvent(new Event('input'))});
 await p.click('#reset');assert.equal(await p.inputValue('#range'),val);
 }
 await p.goto(base+'#analog/0');await p.waitForSelector('h1:text("模拟电子技术")',{timeout:4000});
 assert.equal(await p.locator('#graph').count(),0);
 await p.goto(base+'#vending/0');await p.waitForSelector('a[download="cases.csv"]');
 assert.equal(await p.locator('.download a').count(),2);
 assert(await p.evaluate(()=>document.body.scrollWidth<=innerWidth+1));
 assert.deepEqual(err,[]);await p.close();console.log(width,'ok');
 }
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
