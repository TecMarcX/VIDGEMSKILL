import {prepararMapaVG} from '../assets/cartografia.mjs'
import {createRequire} from 'node:module'
import {readFileSync,writeFileSync} from 'node:fs'
import assert from 'node:assert/strict'
const resolver = createRequire(import.meta.url)
const d3 = await import(resolver.resolve('d3-geo'))
const topo = resolver('topojson-client')
const api = {...d3,...topo}
const leer = nombre => JSON.parse(readFileSync(new URL('../assets/geo/'+nombre+'.json',import.meta.url)))
const paises = leer('mundo'), local = leer('lima')
const mundo = prepararMapaVG(paises,api), costa = prepararMapaVG(local,api)
assert.equal(mundo.regiones.size,258)
assert.equal(mundo.agua.features.length,46)
assert.equal(costa.regiones.size,11)
assert.equal(costa.capitales.size,3)
assert.equal(costa.litoral.geometry.coordinates.length,1296)
const area = d3.geoArea(topo.feature(paises,paises.objects.paises))/(4*Math.PI)
assert.ok(area>0.28 && area<0.30)
for(const [id,p] of [['PER',[-77.03,-12.05]],['JPN',[139.69,35.69]],['AUS',[150,-33]],
                     ['BRA',[-47.88,-15.80]],['KEN',[36.82,-1.29]],['CAN',[-75.7,45.42]]]){
  assert.ok(d3.geoContains(mundo.regiones.get(id),p), id)
}
for(const [id,p] of costa.capitales){
  assert.equal(costa.regiones.has(id),true)
  const dentro = [...costa.regiones].filter(([,g])=>d3.geoContains(g,p))
  assert.deepEqual(dentro.map(d=>d[0]),[id])
  assert.ok(p[0] < -77 && p[0] > -77.3)
  assert.ok(p[1] < -11.4 && p[1] > -12.1)
}
const op = {ancho:1080,alto:1920,margen:64}
const voz = costa.cuadro(op)
const lima = voz.punto(costa.capitales.get('1501'))
const callao = voz.punto(costa.capitales.get('0701'))
const huaral = voz.punto(costa.capitales.get('1506'))
assert.ok(callao[0]<lima[0] && huaral[1]<callao[1] && huaral[1]<lima[1])
assert.throws(()=>voz.punto([-12,-120]))
assert.throws(()=>costa.cuadro({...op,centro:[-60,-20]}))
assert.throws(()=>mundo.cuadro({...op,foco:'inventado'}))
assert.throws(()=>mundo.cuadro({...op,formato:'costa'}))
for(const [id,p] of costa.capitales) {
  for(let f=0;f<=60;f++) {
    const c = costa.cuadro({...op,centro:p,zoom:1+f*4/60,foco:id})
    assert.ok(c.punto(p))
    assert.ok(d3.geoDistance(p,c.proy.invert(c.punto(p)))<1e-9)
  }
}
const p = [-77,-12]
for(const giro of [0,30,89,91,135,180]) {
  const c = mundo.cuadro({...op,formato:'globo',centro:[p[0]+giro,0]})
  assert.equal(!!c.punto(p),giro<90)
}
if(process.argv[2]) {
  const {createCanvas}=resolver('@napi-rs/canvas')
  const canvas=createCanvas(1300,800), ctx=canvas.getContext('2d')
  ctx.fillStyle='#071a2b'
  ctx.fillRect(0,0,1300,800)
  for (const [origen,ancho,alto,x,y,camara,config] of [
    [mundo,840,415,0,0,{foco:'PER'},{avance:1}],
    [mundo,415,380,0,415,{formato:'globo',centro:[-79,-14],foco:'PER'},{avance:1}],
    [costa,415,380,420,415,{centro:costa.capitales.get('0701'),zoom:3.8,foco:'0701'},{avance:1,capital:'0701'}],
    [costa,455,790,840,5,{foco:'1506'},{avance:1,capital:'1506',costaHuaral:true}],
  ]) {
    ctx.save()
    ctx.translate(x,y)
    const render=origen.cuadro({ancho,alto,margen:9,...camara})
    const pin=render.dibujar(ctx,config)
    if(config.capital)assert.deepEqual(pin,render.punto(costa.capitales.get(config.capital)))
    ctx.restore()
  }
  writeFileSync(process.argv[2],canvas.toBuffer('image/png'))
}
console.log('OK · Geometría, orientación, superficie, 183 encuadres de costa, hemisferio y marcadores')
