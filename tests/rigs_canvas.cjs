// Ejecuta en Chromium aislado y sin solicitar imágenes ni red.
const {chromium}=require('playwright-core');
const fs=require('node:fs'), path=require('node:path');
const assert=require('node:assert/strict');
const code=fs.readFileSync(path.join(__dirname,'../assets/animar.mjs'),'utf8');
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME_BIN});
 try{
  const page=await browser.newPage({viewport:{width:1000,height:640}});
  await page.route("**/*",r=>r.abort());
  await page.setContent('<style>*{margin:0}body{background:#0b1016;display:grid;grid-template-columns:1fr 1fr}canvas{width:500px;height:320px}</style>');
  const log=await page.evaluate(async source=>{
    const url=URL.createObjectURL(new Blob([source],{type:"text/javascript"}));
    const {prensa,pintarPrensa}=await import(url);
    URL.revokeObjectURL(url);
    const c=document.createElement('canvas');
    c.width=1080;c.height=1920;
    const ctx=c.getContext('2d',{willReadFrequently:true});
    const check=(a,m)=>{if(!a)throw new Error(m)};
    for(const t of [[0,0,1,2,3],[-1,5,6,7,8],[0,1,2,3],[0,1,,3,4],[0,1.5,2,3,4]]){
      let fallo=false;
      try{prensa(0,t)}catch{fallo=true}
      check(fallo,'se aceptaron marcas inválidas');
    }
    const results=[];
    for(const fps of [30,45,60]){
      const t=[0,.5,.9,1.3,1.8].map(x=>Math.ceil(x*fps-1e-8));
      const fin=t[4];
      const values=[];
      for(let f=0;f<=fin;f++){
        ctx.resetTransform();ctx.clearRect(0,0,1080,1920);ctx.translate(540,960);
        const p=pintarPrensa(ctx,f,t);
        const u=ctx.getTransform();
        check(u.a===1&&u.d===1&&u.e===540&&u.f===960,'fuga de transformación');
        check(Math.abs(p.rx*p.ry-8064)<1e-8&&p.izq===-p.der&&p.hueco>=0,'contacto');
        check(p.contacto===(t[1]<=f&&f<=t[3]),'fase');
        const col=(x,y,w,h)=>ctx.getImageData(x,y,w,h).data;
        const h=col(0,960,1080,1), v=col(540,760,1,400);
        const goma=(b,i)=>b[i]>172&&b[i]-b[i+2]>75;
        const mordaza=(b,i)=>b[i]>204&&b[i+1]>210&&b[i+2]>209;
        const samples=(b,fn)=>{
          const xs=[];
          for(let i=0;i<b.length;i+=4)if(fn(b,i))xs.push(i/4);
          check(xs.length>0,"no se detecta la pieza");
          return xs;
        };
        const x=samples(h,goma),y=samples(v,goma), borde=samples(h,mordaza);
        const g0=540-x[0],g1=x.at(-1)-539, y0=200-y[0];
        const l=539-Math.max(...borde.filter(n=>n<540));
        const r=Math.min(...borde.filter(n=>n>=540))-540;
        check(Math.abs(g0-p.rx)<2&&Math.abs(g1-p.rx)<2&&Math.abs(y0-p.ry)<2,'goma '+[f,g0,g1,y0,p.rx,p.ry]);
        check(Math.abs(l-p.der)<2&&Math.abs(r-p.der)<2,'guía '+[f,l,r,p.der]);
        check(Math.abs(l-r)<=1&&Math.abs(g0-g1)<=1,'asimetría visible');
        values.push([f,l,r,g0,g1,y0]);
        if(fps===60&&[0,30,54,90].includes(f)){
          const dest=document.body.appendChild(document.createElement('canvas'));
          dest.width=1000;dest.height=640;
          dest.getContext('2d').drawImage(c,40,640,1000,640,0,0,1000,640);
        }
      }
      const ventana=Math.ceil(fps/2);
      for(let a=0;a+ventana<=values.length;a++){
        let medidas=values.slice(a,a+ventana).map(v=>v[1]);
        check(Math.max(...medidas)-Math.min(...medidas)>2,"acción congelada");
      }
      for(let f=fin;f>=0;--f)check(Math.abs(values[f][2]-prensa(f,t).der)<2,'orden no reproducible');
      results.push({fps,cuadros:values.length,minimo:values[t[2]],contacto:values[t[1]],salida:values[fin]});
    }
    return results;
  },code);
  assert.equal(log.length,3);
  if(process.argv[2])await page.screenshot({path:process.argv[2]});
  console.log(JSON.stringify(log));
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
