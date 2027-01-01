import assert from 'node:assert/strict'
import {hitoVG, empujeVG, bisagraVG, cadenaFlexibleVG, engraneVG, bielaVG} from '../assets/actuar.mjs'
const cerca=(a,b)=>assert.ok(Math.abs(a-b)<1e-8)
const dist=(p,q)=>Math.hypot(...p.map((x,i)=>x-q[i]))
let cantidad=0
for(const fps of [30,45,60]){
  const pts=Array.from({length:fps*3},(_,i)=>i*(720000/fps))
  const T=hitoVG(pts,57840*15,58080*15)
  assert.equal(T,Math.ceil(1.210*fps))
  assert.throws(()=>hitoVG(pts,57840*15,58080*15,0,T))
  assert.equal(hitoVG(pts,0,0),0)
  const tick=pts[1]
  assert.throws(()=>hitoVG(pts,tick+1,tick-1),/antes del maestro/)
  assert.throws(()=>hitoVG(pts,tick,2*tick+1),/Realinear/)
  assert.equal(hitoVG(pts,tick-1,tick+1),2)
  assert.equal(hitoVG(pts,tick,tick),1)
  assert.equal(hitoVG(pts,tick+1,tick+1),2)
  assert.throws(()=>hitoVG(pts,tick,tick,2),/Reencuadrar/)
  assert.equal(hitoVG([0,12006,23997],12001,12002,0,3,12000),1)
  assert.equal(hitoVG(pts,pts.at(-1),pts.at(-1)),pts.length-1)
  const paso={pre:fps,T,apertura:T+Math.round(.4*fps),soltar:fps*2,fin:Math.round(2.8*fps),
              umbral:8,recorrido:76,peso:1.2}
  const origen=f=>[50+4*Math.cos(f/fps),60]
  const angulo=f=>Math.PI*.72*Math.sin(5*f/fps)
  const largos=[19,17,12,9,6]
  const muestra=f=>{
    const etapa=empujeVG(f,paso)
    const pieza=bisagraVG({eje:[-80,-60,460],ancho:140,alto:120,espesor:10,
                           angulo:etapa.avance*Math.PI/180,focal:500,centro:[300,400]})
    const cola=cadenaFlexibleVG(f,origen,angulo,largos,fps*.04,.38)
    const ruedas=engraneVG([0,0],80,24,18,angulo(f))
    const motor=bielaVG(ruedas.b.giro,18,62)
    return {etapa,pieza,cola,ruedas,motor}
  }
  const muestras=pts.map((_,f)=>muestra(f))
  assert.equal(muestras[paso.soltar-1].etapa.avance,paso.recorrido)
  assert.equal(muestras[paso.soltar].etapa.avance,paso.recorrido-paso.umbral)
  assert.ok(muestras[paso.soltar+1].etapa.avance<muestras[paso.soltar].etapa.avance)
  for(const [f,{etapa,pieza,cola,ruedas,motor}] of muestras.entries()){
    assert.equal(etapa.avance===0,f<T || f>=paso.fin)
    if(f===T)assert.equal(etapa.avance,paso.umbral)
    assert.deepEqual(cola[0],origen(f))
    for(const [i,largo] of largos.entries())cerca(dist(cola[i],cola[i+1]),largo)
    cerca(dist(pieza.mundo(0,0),pieza.mundo(1,0)),140)
    cerca(dist(pieza.mundo(1,1),pieza.mundo(1,0)),120)
    cerca(dist(pieza.mundo(0,1),pieza.mundo(0,1,10)),10)
    assert.deepEqual(pieza.uv(0,0),muestras[0].pieza.uv(0,0))
    assert.ok(pieza.visibles.some(p=>p.cara==='frente'))
    for(const [u,v] of [[.1,.16],[.33,.6],[.8,.72],[.85,.25]]){
      const [x,y]=pieza.uv(u,v)
      const a=etapa.avance*Math.PI/180
      const r=(x-300)/500
      const local=(80+460*r)/(Math.cos(a)-r*Math.sin(a))
      cerca(local/140,u)
      cerca(((y-400)*(460+local*Math.sin(a))/500+60)/120,v)
    }
    cerca(dist(ruedas.a.centro,ruedas.b.centro),ruedas.a.radio+ruedas.b.radio)
    cerca(ruedas.a.giro*24+(ruedas.b.giro-Math.PI)*18, Math.PI)
    cerca(dist(motor.munon,motor.piston),62)
    cantidad++
  }
  for(const f of [T+1,0,paso.soltar,T,pts.length-1,T-1]){
    const actual=muestra(f)
    assert.deepEqual(actual.pieza.visibles,muestras[f].pieza.visibles)
    assert.deepEqual(actual.cola,muestras[f].cola)
  }
}
assert.throws(()=>bielaVG(0,2,1))
assert.throws(()=>engraneVG([0,0],0,1,2,0))
assert.throws(()=>bisagraVG({eje:[0,0,-1],ancho:2,alto:3,espesor:1,angulo:0,focal:1,centro:[0,0]}))
console.log('OK ·',cantidad,'poses y',cantidad*4,'anclas de material, a 30, 45 y 60 fps')
