// Los tiempos de esta función son enteros con la misma unidad y el mismo origen.
// Por ejemplo, ticks a 720000 Hz representan 30/45/60 fps y 48000 muestras/s.
export function hitoVG(pts, maestro, oido, desde=0, hasta=pts.length, pasoTicks=null) {
  if (![maestro,oido,desde,hasta].every(Number.isSafeInteger) ||
      desde<0 || desde>=hasta || hasta>pts.length) throw Error('Intervalo del hito')
  // En CFR exacto se puede deducir el paso. Si los PTS están cuantizados, pasa el nominal.
  const paso=pasoTicks ?? (pts.length>1 ? pts[1]-pts[0] : null)
  if (paso!==null && (!Number.isSafeInteger(paso) || paso<=0 ||
      Math.abs(maestro-oido)>paso)) throw Error('Realinear la mezcla con el maestro')
  if (paso===null && maestro!==oido) throw Error('Falta el intervalo en ticks')
  const instante=oido
  let i=0, j=pts.length
  while(i<j) {
    const m=Math.floor((i+j)/2)
    if(!Number.isSafeInteger(pts[m])) throw Error('PTS sin escala entera')
    if(pts[m]<instante) i=m+1
    else j=m
  }
  if(i<desde || i>=hasta) throw Error('Reencuadrar el hito')
  if (pts[i]<maestro) throw Error('La voz cruzó un cuadro antes del maestro')
  if (paso!==null && pts[i]-Math.min(maestro,oido)>2*paso)
    throw Error('Presentación fuera del margen')
  return i
}

function faseVG(f,a,b) {
  if(![f,a,b].every(Number.isSafeInteger) || a<0 || b<=a || f<0)
    throw Error('Tramo sin duración o índices inválidos')
  const t=Math.max(0,Math.min(1,(f-a)/(b-a)))
  return t*t*t*(10+t*(-15+6*t))
}

// La distancia recorrida depende de la velocidad en pantalla. Solo el último
// tramo de aproximación es neutro. El primer desplazamiento legible ocurre en T.
export function empujeVG(f,{pre,T,apertura,soltar,fin,recorrido,umbral,peso=1}) {
  if(!(pre<T && T<apertura && apertura<soltar && soltar<fin) ||
     ![recorrido,umbral,peso].every(Number.isFinite) ||
     !(recorrido>umbral && umbral>0 && peso>0)) throw Error('Falta espacio entre contactos')
  const acercar=faseVG(f,pre,T)
  const abrir=faseVG(f,T,apertura)
  const cerrar=faseVG(f,soltar,fin)
  const avance=f<T ? 0 : f<soltar ? umbral+(recorrido-umbral)*abrir
                                  : (recorrido-umbral)*(1-cerrar)
  const carga=acercar*(1-cerrar)
  const holgura=1-abrir
  return {avance,carga,esfuerzo:carga*(1+holgura)*peso,contacto:f>=T&&f<soltar}
}

// Cinemática de una pieza rígida de espesor real con eje vertical por su lado
// izquierdo. La profundidad Z aumenta hacia el fondo. Medidas en unidades de escena.
export function bisagraVG({eje,ancho,alto,espesor,angulo,focal,centro}) {
  if(!Array.isArray(eje) || eje.length!==3 || !Array.isArray(centro) || centro.length!==2 ||
     ![...eje,...centro,ancho,alto,espesor,angulo,focal].every(Number.isFinite) ||
     Math.min(ancho,alto,espesor,focal)<=0) throw Error('Dimensiones de bisagra')
  const cos=Math.cos(angulo), sin=Math.sin(angulo)
  const mundo=(u,v,z=0)=>{
    if(![u,v,z].every(Number.isFinite)) throw Error('Ancla de material')
    return [eje[0]+ancho*u*cos-z*sin,eje[1]+alto*v,eje[2]+ancho*u*sin+z*cos]
  }
  const uv=(u,v,z=0)=>{
    const [x,y,d]=mundo(u,v,z)
    if(d<=0) throw Error('La pieza cruza el plano del observador')
    return [centro[0]+focal*x/d,centro[1]+focal*y/d]
  }
  const frente=[[0,0],[1,0],[1,1],[0,1]]
  const caras=[...frente.map(([u,v])=>[u,v,0]),...frente.map(([u,v])=>[u,v,espesor])]
  const puntos=caras.map(c=>uv(...c))
  const ids=[[0,1,2,3],[7,6,5,4],[4,5,1,0],[1,5,6,2],[2,6,7,3],[3,7,4,0]]
  const nombres=['frente','dorso','arriba','derecha','abajo','izquierda']
  const visibles=[]
  for(let i=0;i<ids.length;i++){
    const p=ids[i].map(j=>puntos[j])
    const area=p.reduce((a,[x,y],j)=>a+x*p[(j+1)%4][1]-y*p[(j+1)%4][0],0)
    if(area>1e-7) visibles.push({cara:nombres[i],puntos:p})
  }
  return {mundo,uv,visibles}
}

// Una cadena plana interpreta la inercia de una correa, una cinta o una manga.
// Cada segmento conserva longitud. El historial procede de la misma trayectoria
// determinista de entrada y permite evaluar los cuadros en cualquier orden.
export function cadenaFlexibleVG(f,origen,orientacion,largos,retraso,desvio) {
  if(!Number.isInteger(f) || f<0 || !Array.isArray(largos) || !largos.length ||
      !largos.every(l=>Number.isFinite(l)&&l>0) || !Number.isFinite(retraso) ||
      retraso<0 || !Number.isFinite(desvio) || desvio<0 || desvio>Math.PI/2)
    throw Error('Parámetros de cadena')
  const puntos=[origen(f)]
  if(puntos[0].length!==2 || !puntos[0].every(Number.isFinite)) throw Error('Raíz inválida')
  let a=orientacion(f)
  for(const [i,l] of largos.entries()){
    const pasado=Math.max(0,f-(i+1)*retraso)
    const d=orientacion(pasado)-a
    if(!Number.isFinite(d)) throw Error('Orientación no finita')
    const arco=Math.atan2(Math.sin(d),Math.cos(d))
    a+=Math.max(-desvio,Math.min(desvio,arco))
    const [x,y]=puntos[i]
    puntos.push([x+l*Math.cos(a),y+l*Math.sin(a)])
  }
  return puntos
}

// Dos ruedas dentadas externas con el mismo módulo y centros calculados.
// El ángulo de cada rueda se mide desde la línea de centros, con un diente en cero.
export function engraneVG(centro,radioPaso,dientesA,dientesB,giro) {
  if(centro.length!==2 || ![...centro,radioPaso,giro].every(Number.isFinite) ||
     radioPaso<=0 || ![dientesA,dientesB].every(n=>Number.isInteger(n)&&n>=3))
    throw Error('Transmisión inválida')
  const rb=radioPaso*dientesB/dientesA
  const contacto=[centro[0]+radioPaso,centro[1]]
  const fase=Math.PI+Math.PI/dientesB
  return {a:{centro:[...centro],radio:radioPaso,giro},
          b:{centro:[contacto[0]+rb,centro[1]],radio:rb,giro:fase-giro*dientesA/dientesB},
          contacto}
}

export function bielaVG(angulo,radio,longitud) {
  if(![angulo,radio,longitud].every(Number.isFinite) || !(longitud>radio && radio>0))
    throw Error('Longitud de la biela')
  const x=radio*Math.cos(angulo),y=radio*Math.sin(angulo)
  return {munon:[x,y],piston:[x+Math.sqrt(longitud*longitud-y*y),0]}
}
