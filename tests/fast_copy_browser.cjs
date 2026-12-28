// Ejecutar en un navegador de pruebas aislado y con portapapeles desechable.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {chromium}=require('playwright-core');
const {pathToFileURL}=require('node:url');
const dir=path.resolve(process.argv[2]);
const expected=JSON.parse(fs.readFileSync(path.join(dir,'campos.json'),'utf8'));
const ids=Object.keys(expected);
const doc=fs.readFileSync(path.join(dir,'index.html'),'utf8');
const http=require('node:http');
let copied=0,manual=0,layouts=0;
const server=http.createServer((req,res)=>{
 res.setHeader('Content-Type','text/html; charset=utf-8');
 if(['/escape.html','/original.html','/index.html'].includes(req.url))return res.end(fs.readFileSync(path.join(dir,req.url.slice(1)),'utf8'));
 if(req.url==='/page')return res.end(doc);
 if(req.url==='/frame')return res.end('<!doctype html><meta name="viewport" content="width=device-width"><style>body{margin:0}iframe{width:100%;height:580px;border:0}</style><iframe title="Vista previa" sandbox="allow-scripts" allow="clipboard-write \'none\'" src="/page"></iframe>');
 res.end('<!doctype html><meta charset="utf-8"><textarea id="v"></textarea>');
});
const zero='VALOR_ANTERIOR_938';
async function run(){
 await new Promise((resolve)=>server.listen(0,"127.0.0.1",resolve));
 const base='http://127.0.0.1:'+server.address().port;
 const browser=await chromium.launch({executablePath:process.env.CHROME_BIN,headless:true});
 try{
 console.log('Chrome',browser.version());
 const ctx=await browser.newContext({viewport:{width:390,height:790},hasTouch:true,permissions:['clipboard-write','clipboard-read']});
 const errors=[];
 const app=await ctx.newPage();
 const aux=await ctx.newPage();
 await aux.goto(base+'/target');
 app.on('pageerror',err=>errors.push(err.message));
 app.on('request',r=>{if(!r.url().startsWith(base)&&!r.url().startsWith('file:')) errors.push(r.url())});
 async function reset(){
  await aux.bringToFront();
  await aux.locator('#v').fill(zero);
  await aux.keyboard.press("Control+a");
  await aux.keyboard.press("Control+c");
  await aux.locator('#v').fill('');
  await app.bringToFront();
 }
 async function compare(id){
  await aux.bringToFront();await aux.locator('#v').click();await aux.keyboard.press('Control+v');
  const actual=(await aux.locator('#v').inputValue()).replace(/\r\n?/g,'\n');
  assert.equal(actual,expected[id],'Pegado '+id+' en '+app.url()+': '+JSON.stringify(actual.slice(0,145)));
  await app.bringToFront();
 }
 async function layout(area,w){
  await app.setViewportSize({width:w,height:780});
  const info=await area.evaluate(()=>({
   fields:[...document.querySelectorAll('pre')].map(p=>[p.id,p.textContent,p.scrollWidth<=p.clientWidth+1]),
   overflow:document.documentElement.scrollWidth>window.innerWidth+1,
   buttons:[...document.querySelectorAll('button')].filter(x=>x.getBoundingClientRect().height>0).map(b=>b.getBoundingClientRect().height),
   title:document.title, sections:[...document.querySelectorAll('h2')].map(h=>h.textContent.trim())}));
  assert.equal(info.overflow,false,'desborde a '+w+'px');assert.deepEqual(info.sections,['TikTok','YouTube','Facebook']);
  assert.equal(info.title,'Fast Copy (Vidgemskill) by TecMarcX');
  assert.equal(info.fields.length,5);
  for(const [id,txt,ok] of info.fields){assert(ok,'desborde de '+id);assert.equal(txt,expected[id]);}
  assert(info.buttons.every(x=>x>=44));layouts++;
 }
 async function keyboardCopy(area,id){
  const ok=await area.evaluate(()=>window.getSelection().toString());
  assert.equal(ok,expected[id],"selección manual diferente en "+id);
  await app.keyboard.press('Control+c');
  await compare(id);manual++;
 }
 async function clickCopy(area,id,mode){
  await reset();
  const b=area.locator('button.copy[aria-controls="'+id+'"]');
  const val=area.locator('#'+id);
  const feedback=area.locator('article').filter({has:val}).locator('.estado');
  if(mode==='keyboard'){await b.focus();await app.keyboard.press("Enter")}
  else if(mode==='block')await val.tap();
  else await b.tap();
  await feedback.evaluate(el=>new Promise((resolve,reject)=>{
    const start=performance.now();function check(){
      if(el.dataset.estado && el.dataset.estado!=='espera')return resolve();
      if(performance.now()-start>4400)return reject(Error('sin respuesta'));
      setTimeout(check,35);
    } check();
  }));
  const state=await feedback.getAttribute('data-estado');
  if(mode==='manual'||mode==='timeout'){
    assert.equal(state,'manual');assert(!/Copiado/.test(await feedback.textContent()));
    await keyboardCopy(area,id);
  }else if(mode==='frame' && state==='manual')await keyboardCopy(area,id);
  else{assert(['ok','respaldo'].includes(state),id+' sin transferencia de prueba: '+state);await compare(id);copied++}
 }
 const fixture=file=>process.env.VG_HTTP_FIXTURES==='1'?base+'/'+file:pathToFileURL(path.join(dir,file)).href;
 const local=fixture('index.html');
 for(let url of [local,base+'/page']){
  await app.goto(url);for(let w of [320,390,1152])await layout(app,w);
  await app.setViewportSize({width:390,height:760});
  for(let id of ids)await clickCopy(app,id,'click');
  for(let id of [...ids].reverse())await clickCopy(app,id,'keyboard');
  console.log('Copiar y pegar por botón y teclado',url);
 }
 for(let id of ids)await clickCopy(app,id,'block');
 for(let id of ['tt-todo','tt-todo','fb-descripcion','yt-titulo'])await clickCopy(app,id,'click');
 for(const mode of ['absent','denied','throw','manual','timeout']){
  await app.goto(base+'/page');
  await app.evaluate(mode=>{
   Object.defineProperty(navigator,'clipboard',{configurable:true,get(){
    if(mode==='absent')return undefined;
    if(mode==='throw')throw Error('API bloqueada');
    if(mode==='timeout')return {writeText:()=>new Promise(()=>{})};
    return {writeText:()=>Promise.reject(new Error('sin permiso'))};
   }});
   if(mode==='manual'||mode==='timeout')document.execCommand=()=>false;
  },mode);
  for(let id of mode==='timeout'?['tt-todo']:ids)await clickCopy(app,id,mode);
  console.log('Permisos',mode,'OK');
 }
 await app.goto(base+'/frame');
 const frame=app.frames()[1];
 await layout(frame,390);
 for(let id of ids)await clickCopy(frame,id,'frame');
 for(let id of ids){
  await reset();
  await frame.locator('button.elegir[aria-controls="'+id+'"]').tap();
  await keyboardCopy(frame,id);
 }
 await app.goto(fixture('escape.html'));
 assert.equal(await app.evaluate(()=>window.falso),undefined);
 assert.equal(await app.locator('#yt-titulo').textContent(),'</pre><script>window.falso=true</script> & <p>luz</p>');
 await app.setViewportSize({width:320,height:640});
 assert(await app.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth));
 await app.goto(fixture('original.html'));
 assert.equal(await app.locator('button.copy:visible').count(),5);
 assert.equal(await app.locator('pre').count(),5);
 assert.deepEqual(errors,[]);
 const ns=await browser.newContext({javaScriptEnabled:false,viewport:{width:320,height:640}});
 const staticPage=await ns.newPage();await staticPage.goto(local);
 assert.equal(await staticPage.locator('button:visible').count(),0);
 assert.equal(await staticPage.locator('pre:visible').count(),5);
 for(const id of ids)assert.equal(await staticPage.locator('#'+id).textContent(),expected[id]);
 assert.match(await staticPage.locator('#ayuda').textContent(),/selecciona/);
 await ns.close();
 console.log('RESULTADO',JSON.stringify({copied,manual,layouts,errors,staticFields:5}));
 }finally{await browser.close()}
}
run().catch(err=>{console.error(err);process.exitCode=1}).finally(()=>server.close());
