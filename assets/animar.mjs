// Módulo ES. La escena recibe el fotograma absoluto. No usa reloj del navegador.
function exigir(b,m) { if(!b) throw new RangeError(m); }
const real = Number.isFinite;
const punto = a => Array.isArray(a) && a.length===2 && a.every(real);
const radio = (a,b) => Math.hypot(a[0]-b[0],a[1]-b[1]);
const lim = (x,a,b) => Math.max(a,Math.min(x,b));
const mezclar = (a,b,u) => a.map((x,i)=>x+(b[i]-x)*u);
const sumar = (a,b) => a.map((x,i)=>x+b[i]);
const restar = (a,b) => a.map((x,i)=>x-b[i]);
const por = (a,k) => a.map(x=>x*k);
export function progreso(f,a,b) {
  exigir([f,a,b].every(Number.isInteger)&&a>=0&&b>a, "Intervalo de avance inválido");
  const u=lim((f-a)/(b-a),0,1);
  return u*u*u*(10+u*(-15+6*u));
}
export function recorrido(controles,pasos=160) {
  exigir(Array.isArray(controles)&&controles.length===4&&controles.every(punto),"Usa cuatro puntos XY");
  exigir(Number.isInteger(pasos)&&pasos>=8&&pasos<=4096,"Subdivisión fuera de intervalo");
  const [a,b,c,d]=controles.map(p=>p.slice());
  const curva=t=>{
    const x=mezclar(a,b,t), y=mezclar(b,c,t), z=mezclar(c,d,t);
    return mezclar(mezclar(x,y,t),mezclar(y,z,t),t);
  };
  const s=[0];
  let previo=a;
  for(let j=1;j<=pasos;j++){
    const p=curva(j/pasos);
    s.push(s[j-1]+radio(previo,p));
    previo=p;
  }
  const total=s[pasos];
  exigir(total>1e-6,"Ruta sin desplazamiento");
  return fraccion=>{
    exigir(real(fraccion),"Falta progreso");
    if(fraccion<=0)return a.slice();
    if(fraccion>=1)return d.slice();
    const t=fraccion*total;
    let lo=0,hi=pasos;
    while(lo+1<hi){
      const j=(lo+hi)>>1;
      if(s[j]<t)lo=j;else hi=j;
    }
    const k=(t-s[lo])/Math.max(1e-12,s[hi]-s[lo]);
    return curva((lo+lim(k,0,1))/pasos);
  };
}
export function pieEnVuelo(f,despegue,apoyo,pieA,pieB,elevacion) {
  exigir([pieA,pieB].every(punto)&&real(elevacion)&&elevacion>=0,"Define el suelo y la altura");
  const t=progreso(f,despegue,apoyo);
  const p=mezclar(pieA,pieB,t);
  // Eje Y positivo hacia abajo. Posición y derivada nula en ambos apoyos estáticos.
  return [p[0],p[1]-elevacion*16*t*t*(1-t)*(1-t)];
}
export function brazoPlano(hombro,agarre,offset,brazo,antebrazo,lado) {
  exigir([hombro,agarre,offset].every(punto)&&[brazo,antebrazo].every(x=>real(x)&&x>0),"Huesos o ancla inválidos");
  exigir(lado===-1||lado===1,"Elige el polo, no lo cambies durante el agarre");
  const mano=restar(agarre,offset);
  const d=radio(hombro,mano);
  exigir(d>Math.abs(brazo-antebrazo)+1e-6&&d<brazo+antebrazo-1e-6,"Reubica torso o apoyo, alcance singular");
  const u=por(restar(mano,hombro),1/d);
  const x=(brazo*brazo-antebrazo*antebrazo+d*d)/(2*d);
  const y=lado*Math.sqrt(Math.max(0,brazo*brazo-x*x));
  const codo=sumar(hombro,sumar(por(u,x),por([-u[1],u[0]],y)));
  return {hombro:hombro.slice(),codo,mano,puntoEnObjeto:sumar(mano,offset)};
}
export function cadenaCabello(raices,largos,orientacion,fps,retardo=.12,limite=.22) {
  // Entradas en coordenadas del mismo plano físico, ángulos en radianes.
  exigir(Array.isArray(raices)&&raices.length&&raices.every(punto),"Faltan raíces en espacio craneal");
  exigir(Array.isArray(largos)&&largos.length&&largos.every(x=>real(x)&&x>0),"Faltan longitudes");
  exigir(Array.isArray(orientacion)&&orientacion.length===raices.length&&orientacion.every(real),"Reloj de cabeza incompleto");
  exigir(real(fps)&&fps>0&&real(retardo)&&retardo>=0&&real(limite)&&limite>=0,"Retardo físico inválido");
  const arcos=orientacion.map((a,i)=>{
    const b=i?orientacion[i-1]:a;
    return Math.atan2(Math.sin(a-b),Math.cos(a-b));
  });
  const rot=[orientacion[0]];
  for(let i=1;i<arcos.length;i++)rot.push(rot[i-1]+arcos[i]);
  const long=largos.reduce((a,b)=>a+b,0);
  return raices.map((p,f)=>{
    const out=[p.slice()];
    let previo=p,acu=0;
    for(const l of largos){
      const tr=acu/long;
      acu+=l;
      const a=Math.max(0,f-retardo*fps*tr);
      const j=Math.floor(a);
      const antiguo=rot[j]+(rot[Math.min(f,j+1)]-rot[j])*(a-j);
      const ang=rot[f]+lim(antiguo-rot[f],-limite*tr,limite*tr);
      previo=sumar(previo,[Math.sin(ang)*l,Math.cos(ang)*l]);
      out.push(previo);
    }
    return out;
  });
}
export function marcoLente(caja,seguro,aumento,margen) {
  exigir([caja,seguro].every(c=>Array.isArray(c)&&c.length===4&&c.every(real)&&c[2]>c[0]&&c[3]>c[1]),"Usa cajas [x0,y0,x1,y1]");
  exigir(real(aumento)&&aumento>1&&real(margen)&&margen>0,"Aumento o margen insuficiente");
  const [x0,y0,x1,y1]=caja,[a,b,c,d]=seguro;
  // La diagonal incluye los cuatro extremos de la palabra, acentos y descendentes.
  const centro=[(x0+x1)/2,(y0+y1)/2];
  const r=Math.ceil(aumento*Math.hypot(x1-x0,y1-y0)/2+margen);
  const espacio=Math.min(centro[0]-a,c-centro[0],centro[1]-b,d-centro[1]);
  exigir(espacio>=r,"Reencuadra el soporte o usa detalle rectangular de la palabra completa");
  return {centro,radio:r,aumento,caja:caja.slice(),margen};
}
export function lupaEnCanvas(ctx,soporte,marco,voz,registro) {
  // Componer píxeles del MISMO frame ya pintado a la resolución del destino.
  exigir(ctx&&soporte&&soporte!==ctx.canvas&&soporte.width===ctx.canvas.width&&soporte.height===ctx.canvas.height,"Copia independiente del soporte a resolución final");
  exigir(voz&&registro&&voz.id&&voz.id===registro.id&&voz.frame===registro.frame&&
    Number.isInteger(voz.frame)&&voz.frame>=0&&typeof voz.literal==="string"&&voz.literal.trim()&&
    voz.literal.normalize("NFC")===registro.literal.normalize("NFC"),"La voz y el fragmento ampliado no coinciden");
  const {centro:[x,y],radio:r,aumento:g,margen}=marco;
  exigir(marco.caja.length===4&&marco.caja.every((v,i)=>v===registro.caja[i]),"La caja de tinta se movió");
  exigir(x-r>=0&&y-r>=0&&x+r<=soporte.width&&y+r<=soporte.height,"Lupa fuera del lienzo");
  ctx.save();
  try {
    ctx.setTransform(1,0,0,1,0,0);
    ctx.globalAlpha=1;
    ctx.globalCompositeOperation="source-over";
    ctx.shadowColor="transparent";
    ctx.filter="none";
    ctx.beginPath();
    ctx.arc(x,y,r,0,2*Math.PI);
    ctx.clip();
    ctx.imageSmoothingEnabled=true;
    ctx.imageSmoothingQuality="high";
    ctx.drawImage(soporte,x-r/g,y-r/g,2*r/g,2*r/g,x-r,y-r,2*r,2*r);
    ctx.lineWidth=Math.min(margen,5);
    ctx.strokeStyle="#e4c47f";
    ctx.stroke();
  } finally { ctx.restore(); }
}
export function lineaDeInteres(elemento,caja,recorridoX,recorridoY) {
  // Conserva el punto de interés en la zona segura al mover el plano completo.
  exigir([elemento,recorridoX,recorridoY].every(punto)&&caja.length===4&&caja.every(real),"Datos de cámara inválidos");
  const [x,y]=elemento,[l,t,r,b]=caja;
  const ax=Math.max(l-x,recorridoX[0]),bx=Math.min(r-x,recorridoX[1]);
  const ay=Math.max(t-y,recorridoY[0]),by=Math.min(b-y,recorridoY[1]);
  exigir(ax<=bx&&ay<=by,"Replantea escala y corte, la cámara no alcanza la zona segura");
  return ([dx,dy])=>{
    exigir(real(dx)&&real(dy),"Desplazamiento ilegible");
    return [lim(dx,ax,bx),lim(dy,ay,by)];
  };
}
