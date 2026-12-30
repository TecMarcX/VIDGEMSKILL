import {createRequire} from 'node:module'
import {writeFileSync} from 'node:fs'
import {strict as assert} from 'node:assert'
import {vinetasVG} from '../assets/vinetas.mjs'
const {createCanvas}=createRequire(import.meta.url)('@napi-rs/canvas')
const h={agente:30,ti:108,equipo:165,clic:240,error:261,incognita:319,nombre:373,fin:420}
const factor=process.argv[3]==='video'?2:1
const c=createCanvas(360*factor,640*factor)
const ctx=c.getContext('2d')
ctx.scale(.5*factor,.5*factor)
const story=createCanvas(1200,538)
const g=story.getContext('2d')
g.fillStyle='#0c0d0f'
g.fillRect(0,0,1200,538)
const cuadros=[64,118,211,279,352]
let anterior
const teclas=[]
for(let f=0;f<h.fin;f++){
  const {etapa,lectura}=vinetasVG(ctx,f,h)
  if(f>=h.agente&&f<h.ti)assert.equal(lectura.apunta,false)
  if(f===h.ti)assert.equal(lectura.apunta,true)
  if(f>=h.equipo&&f<h.incognita)assert.equal(lectura.error,f>=h.error)
  if(lectura.dedo){
    if(anterior){
      assert(Math.abs(lectura.dedo[0]-anterior.dedo[0])<27)
      if(lectura.cuenta!==anterior.cuenta){
        assert.equal(lectura.cuenta,1+anterior.cuenta)
        assert.equal(lectura.dedo[0],110+lectura.tecla*62)
        assert(lectura.pulso>.6)
        teclas.push(lectura.tecla)
      }
    }
    anterior=lectura
    if(f===h.clic)assert.deepEqual([lectura.tecla,lectura.pulso],[8,1])
  }
  if(f>=h.incognita)assert.equal(lectura.oculto,f<h.nombre)
  if(f>=h.nombre)assert.equal(etapa,'demostracion')
  if(cuadros.includes(f)){
    const x=cuadros.indexOf(f)*238
    g.drawImage(c,0,0,c.width,c.height,x+11,11,226,402)
    g.fillStyle='#ffb83e'
    g.font='bold 17px sans-serif'
    g.fillText(['EL AGENTE','POR TI','EL INTENTO','EL ERROR','LA INCÓGNITA'][cuadros.indexOf(f)],x+16,451)
    g.fillStyle='#dddde1'
    g.font='16px sans-serif'
    g.fillText(['Recibe la tarea','Señala a cámara','La tecla responde','Falla la operación','Reserva la identidad'][cuadros.indexOf(f)],x+16,481)
    g.font='13px monospace'
    g.fillStyle='#999ca8'
    g.fillText('F '+String(f).padStart(3,'0'),x+16,511)
  }
  if(factor===2&&!process.stdout.write(Buffer.from(ctx.getImageData(0,0,c.width,c.height).data)))
    await new Promise(done=>process.stdout.once('drain',done))
}
assert.deepEqual(teclas,[1,2,4,3,5,6])
assert.equal(vinetasVG(ctx,349,{...h,sinSimbolos:true}).etapa,'incognita')
assert.throws(()=>vinetasVG(ctx,h.fin,h),RangeError)
assert.throws(()=>vinetasVG(ctx,0,null),RangeError)
assert.throws(()=>vinetasVG(ctx,0,h,{}),RangeError)
let llamadas=[]
for(const f of [h.nombre-1,h.nombre,h.nombre+1]){
 const r=vinetasVG(ctx,f,h,(_,i)=>llamadas.push(i))
 assert.equal(r.etapa,f<h.nombre?'incognita':'identidad')
}
assert.deepEqual(llamadas,[373,374])
assert.throws(()=>vinetasVG(ctx,-1,h))
assert.throws(()=>vinetasVG(ctx,0,{...h,ti:h.error}))
if(process.argv[2]) writeFileSync(process.argv[2], story.toBuffer('image/png'))
console.error('OK · 420 cuadros, foco, bloqueo, dirección y reserva del frente')
