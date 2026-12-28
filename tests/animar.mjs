import assert from "node:assert/strict";
import {progreso,recorrido,pieEnVuelo,brazoPlano,cadenaCabello,marcoLente,lineaDeInteres} from "../assets/animar.mjs";
const d=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
const cerca=(x,y)=>assert(Math.abs(x-y)<1e-7);
for (const fps of [30,45,60]){
  const total=fps*4, radio=[18,22,22,20,18,15],mano=[12,5];
  const cabeza=Array.from({length:total},(_,f)=>[131+3*Math.sin(f/fps*4),75+6*Math.cos(f/fps)]);
  const rot=cabeza.map((_,f)=>Math.atan2(Math.sin(f/fps),Math.cos(f/fps)));
  const pelo=cadenaCabello(cabeza,radio,rot,fps);
  const ruta=recorrido([[40,110],[43,78],[105,63],[92,90]]);
  const vuela=f=>pieEnVuelo(f,10,10+fps,[25,300],[64,300],28);
  for(let f=0;f<total;f++){
    const u=progreso(f,0,total-1),objetivo=ruta(u),h=[40,58];
    const r=brazoPlano(h,objetivo,mano,49,48,-1);
    cerca(d(r.hombro,r.codo),49);cerca(d(r.mano,r.codo),48);
    cerca(d(r.puntoEnObjeto,objetivo),0);cerca(d(pelo[f][0],cabeza[f]),0);
    radio.forEach((v,j)=>cerca(d(pelo[f][j],pelo[f][j+1]),v));
    if(f<=10)assert.deepEqual(vuela(f),[25,300]);
    else if(f>=10+fps)assert.deepEqual(vuela(f),[64,300]);
    else assert(vuela(f)[1]<300);
  }
}
assert.throws(()=>brazoPlano([0,0],[40,0],[0,0],20,20,1));
assert.throws(()=>recorrido([[1,0],[1,0],[1,0],[1,0]]));
assert.throws(()=>marcoLente([0,1,4,16],[0,0,300,180],2,8));
const caja=[360,847,720,934], m=marcoLente(caja,[68,188,1012,1700],2,12);
for(const x of [360,720])for(const y of [847,934])assert(d([x,y],m.centro)*2+12<=m.radio);
assert.deepEqual(lineaDeInteres([4,8],[10,10,50,20],[0,90],[0,15])([1,18]),[6,12]);
console.log("30/45/60 fps · 540 cuadros de apoyos, agarre y cadena posterior verificados");
