// Ensayo 2.5D de gesto, intento, bloqueo e incógnita. No carga imágenes.
// El contexto 2D usa unidades 720 × 1280. Los hitos son índices absolutos.
export function vinetasVG(c,f,h,pintarFrente=null) {
  const orden=['agente','ti','equipo','clic','error','incognita','nombre','fin']
  if(!h||pintarFrente!==null&&typeof pintarFrente!=='function'||!Number.isInteger(f)||f<0||f>=h.fin||
    orden.some((k,i)=>!Number.isInteger(h[k])||h[k]<0||i&&h[k]<=h[orden[i-1]]))
    throw new RangeError('Orden o cuadro de viñetas')
  const entre=(a,b)=>{
    const t=Math.min(1,Math.max(0,(f-a)/(b-a)))
    return t*t*(3-2*t)
  }
  const oro='#ffb83e', oscuro='#14161b', marfil='#f4f2e8', gris='#92969c', rojo='#ff543f'
  const envolver=(x,y,r,esc,dibujar)=>{
    c.save()
    try{c.translate(x,y); c.rotate(r); c.scale(esc,esc); dibujar()}finally{c.restore()}
  }
  const degradado=(x,y,u,v,...tonos)=>{
    const g=c.createLinearGradient(x,y,u,v)
    tonos.forEach((t,i)=>g.addColorStop(i/(tonos.length-1),t))
    return g
  }
  const caja=(x,y,w,a,r,color)=>{
    c.beginPath(); c.roundRect(x,y,w,a,r); c.fillStyle=color; c.fill()
  }
  const oval=(x,y,rx,ry,color)=>{
    c.beginPath(); c.ellipse(x,y,rx,ry,0,0,Math.PI*2); c.fillStyle=color; c.fill()
  }
  const tramo=(ax,ay,bx,by,radio,tono)=>{
    c.beginPath(); c.moveTo(ax,ay); c.lineTo(bx,by)
    c.lineWidth=radio*2; c.strokeStyle=tono; c.stroke()
  }
  const junta=(x,y,r)=>{
    oval(x,y,r,r,oscuro); oval(x,y,r*.73,r*.73,gris)
    oval(x,y,r*.46,r*.46,'#43474d'); oval(x-r*.18,y-r*.2,r*.14,r*.14,marfil)
  }
  const brazo=(a,b,r)=>{
    tramo(...a,...b,r+6,oscuro)
    tramo(...a,...b,r,gris)
    tramo(a[0]-3,a[1]-4,b[0]-3,b[1]-4,r-5,marfil)
    junta(...a,r+8)
  }
  let etapa,lectura
  c.save()
  try {
    c.lineJoin='round'; c.lineCap='round'
    c.fillStyle=degradado(0,0,720,1250,'#34383d','#17191d','#101115')
    c.fillRect(0,0,720,1280)
    if(f<h.equipo) {
      etapa=f<h.agente?'pregunta':f<h.ti?'agente':'destinatario'
      const a=entre(0,Math.max(1,h.agente))
      const u=entre(h.agente,h.ti)
      const q=entre(h.ti,h.equipo)
      const llega=f>=h.ti
      const apunta=entre(h.agente+(h.ti-h.agente)*.68,h.ti)
      const carga=Math.sin(Math.PI*u)
      const salida=entre(h.ti+(h.equipo-h.ti)*.52,h.equipo)
      const g=apunta*(1-salida)
      const suelo=1045
      oval(366,suelo,171+28*a,22,'#090a0d')
      const y=660+(1-a)*107+21*carga-7*Math.sin(q*Math.PI)
      const x=353-28*carga+14*q
      for(const lado of [-1,1]){
        const pie=x+lado*83
        brazo([x+lado*61,y+135],[pie,suelo-39],32)
        caja(pie-56,suelo-59,112,57,24,gris)
        caja(pie-55,suelo-64,110,53,26,marfil)
        caja(pie-53,suelo-14,106,15,7,oscuro)
      }
      const mat=degradado(x-117,y-95,x+95,y+192,'#ffffff','#d6d7d3','#8b8e96')
      caja(x-123,y-87,246,267,82,oscuro)
      caja(x-116,y-84,232,253,78,mat)
      caja(x-63,y+12,126,53,26,oscuro)
      for(let i=0;i<3;i++) caja(x-46+34*i,y+25,25,26,9,u*3+q>=i?oro:'#575860')
      caja(x-66,y-118,132,52,24,'#454952')
      const cabeza=y-222-14*a+13*Math.sin(u*Math.PI)
      envolver(x,cabeza,-.12*(1-u)+.025*Math.sin(q*Math.PI*2),1,()=>{
        caja(-181,-117,362,248,96,oscuro)
        caja(-174,-114,348,234,91,degradado(-121,-113,87,121,'#fffefa','#d4d3cf','#81878c'))
        caja(-147,-82,291,174,69,oscuro)
        caja(-138,-74,274,154,61,degradado(-20,-71,10,77,'#292d32','#101114'))
        for(const s of [-1,1]){
          const dx=s*55+18*(1-u)-8*q
          const alto=25+8*u-12*(1-a)
          oval(dx,0,15,alto,oro)
          tramo(dx-18,-45-s*7*(1-u),dx+18,-46+s*7*(1-u),5,marfil)
        }
        tramo(-16,46,16,44+4*q,4,'#d9d9d9')
      })
      const manoL=[x-178+18*u,y+96-58*carga]
      brazo([x-111,y-30],[x-186,y+54],26)
      brazo([x-186,y+54],manoL,25)
      caja(manoL[0]-24,manoL[1]-14,150,102,16,oscuro)
      caja(manoL[0]-19,manoL[1]-12,140,91,13,oro)
      for(let i=0;i<3;i++)tramo(manoL[0]+7,manoL[1]+12+i*20,manoL[0]+79-i*10,manoL[1]+12+i*20,5,'#654019')
      for(let i=0;i<3;i++)oval(manoL[0]-12,manoL[1]+18+18*i,25,10,marfil)
      const codo=[x+171+32*carga,y+66-53*g]
      const mano=[x+207-136*g,y+138-230*g-92*carga]
      brazo([x+108,y-26],codo,29)
      brazo(codo,mano,33+10*g)
      const giro=.42*(1-g)
      envolver(...mano,giro,.84+.86*g,()=>{
        caja(-54,-34,110,98,38,oscuro)
        caja(-49,-31,98,87,34,degradado(-35,-27,42,52,marfil,gris))
        for(let i=0;i<3;i++){
          const yy=2+i*16
          tramo(-6,yy,38-i*3,yy,10,oscuro)
          tramo(-5,yy-2,37-i*3,yy-2,7,marfil)
        }
        tramo(-38,23,-27,-6,12,oscuro)
        tramo(-39,20,-29,-8,9,marfil)
        const acento=llega?1-salida:0
        const punta=[-15-11*g+8*acento,-29-21*g+29*acento]
        tramo(-13,-4,...punta,15,oscuro)
        tramo(-13,-4,...punta,11,marfil)
        oval(...punta,15+11*acento,16+10*acento,oscuro)
        oval(...punta,12+10*acento,13+9*acento,degradado(-29,-40,0,0,'#fff8da',oro))
      })
      if(f<h.agente) {
        // Encuadre previo de la mirada. Una oclusión neutra oculta el cuerpo.
        const borde=cabeza+67+49*a
        caja(-100,borde,920,1280,34,degradado(0,borde,0,borde+440,'#4f5359','#21242a'))
        caja(294,borde+27,126,11,6,'#1a1b20')
      }
      lectura={mano,codo,apunta:llega&&salida<.2}
    } else if(f<h.incognita) {
      etapa=f<h.clic?'intento':f<h.error?'orden':'bloqueo'
      const t=entre(h.equipo,h.clic), busca=entre(h.clic,h.error), e=entre(h.error,h.incognita)
      caja(0,870,720,430,0,degradado(0,870,0,1250,'#505157','#22242a'))
      oval(360,901,251,26,'#1a1b20')
      caja(306,692,108,200,22,gris); caja(205,867,310,35,17,'#b8bbc2')
      caja(48,288,624,493,44,'#090b10')
      caja(48,275,624,487,44,degradado(48,275,645,769,'#edeae2','#777d87'))
      caja(62,289,596,450,32,'#1a1e23')
      caja(87,317,546,55,17,'#30343b')
      for(let i=0;i<3;i++)oval(123+25*i,345,6,6,i===0?oro:gris)
      const error=f>=h.error
      const xx=127+(error?12*Math.sin(e*15)*(1-e)**3:0)
      caja(xx,439,466,122,25,error?rojo:'#565b64')
      caja(xx+6,445,454,110,21,'#24282f')
      // Seis pulsaciones con entrega en el fondo de carrera. La séptima confirma.
      const secuencia=[1,2,4,3,5,6,8]
      const pasos=6*Math.min(1,(f-h.equipo)/(h.clic-h.equipo))
      const k=Math.floor(pasos), fase=pasos-k
      const tecla=secuencia[k], siguiente=secuencia[Math.min(k+1,6)]
      const arco=Math.min(1,Math.max(0,(fase-.4)/.6))
      const pos=tecla+(siguiente-tecla)*arco*arco*(3-2*arco)
      const levantar=28*Math.sin(Math.PI*arco)**2
      const pulso=k===6?Math.max(0,1-4*busca)
        :fase<.4?Math.sin(Math.PI*fase/.4)**2:k===5&&fase>.88?Math.sin(Math.PI*(fase-.88)/.24)**2:0
      const cuenta=Math.min(6,k+Number(fase>=.2))
      for(let j=0;j<cuenta;j++)caja(xx+33+j*43,481,26,37,8,marfil)
      caja(xx+34+cuenta*43,474,4,54,2,oro)
      if(error){
        oval(xx+408,500,32,32,rojo)
        tramo(xx+398,490,xx+418,510,4,oscuro)
        tramo(xx+418,490,xx+398,510,4,oscuro)
      }
      const abajo=15*Math.sin(Math.PI*busca)
      caja(408,610,183,74,21,'#7c531b')
      caja(408,595+abajo,183,74,21,error?'#646970':oro)
      tramo(470,632+abajo,528,632+abajo,5,oscuro)
      tramo(511,616+abajo,528,632+abajo,5,oscuro)
      tramo(511,648+abajo,528,632+abajo,5,oscuro)
      const cx=212+284*t-61*e,cy=530+110*t-123*e
      c.beginPath();c.moveTo(cx,cy);c.lineTo(cx+10,cy+52);c.lineTo(cx+23,cy+35)
      c.lineTo(cx+47,cy+31);c.closePath();c.fillStyle=marfil;c.fill();c.strokeStyle=oscuro;c.lineWidth=3;c.stroke()
      caja(67,942,586,176,29,'#101116')
      for(let fila=0;fila<3;fila++)for(let j=0;j<9;j++) {
        const x=85+j*62, y=954+fila*50
        const accion=fila===1&&j===(arco>.5?siguiente:tecla)
        caja(x,y,51,46,10,'#666973')
        caja(x,y+(accion?10*pulso:0),51,35,9,j===8&&fila===1?oro:marfil)
      }
      // Una sola trayectoria de entrada, contacto de la tecla y retirada.
      const dedo=[110+pos*62,1011+10*pulso-levantar+121*e]
      tramo(dedo[0]+41,1305,dedo[0]+10,dedo[1]+99,46,oscuro)
      tramo(dedo[0]+41,1305,dedo[0]+10,dedo[1]+99,39,gris)
      caja(dedo[0]-32,dedo[1]+54,115,135,42,marfil)
      tramo(dedo[0],dedo[1]+74,...dedo,20,oscuro)
      tramo(dedo[0],dedo[1]+75,...dedo,15,marfil)
      for(let i=0;i<3;i++)tramo(dedo[0]+29+i*20,dedo[1]+75,dedo[0]+30+i*20,dedo[1]+39+i*13,10,'#d5d4cd')
      lectura={error,tecla:arco>.5?siguiente:tecla,pulso,dedo,cuenta}
    } else {
      const oculto=f<h.nombre
      etapa=oculto?'incognita':pintarFrente?'identidad':'demostracion'
      const u=entre(h.incognita,h.nombre), v=entre(h.nombre,h.fin)
      const a=1-(1-u)**3
      const escala=.76+.24*a+.052*Math.sin(v*Math.PI*2)*(1-v)
      const y=630+87*(1-a)-29*Math.sin(v*Math.PI)
      oval(360,945,155+36*a,19,'#090b10')
      envolver(360,y,-.17*(1-a),escala,()=>{
        caja(-210,-174,420,420,99,gris)
        caja(-210,-210,420,420,99,'#07080a')
        if(oculto&&h.sinSimbolos) {
          // El canto de una tapa sellada sustituye a la interrogación.
          const ay=-99+155*u
          caja(-180,ay,360,8,4,gris)
          caja(-175,ay+8,350,8,4,'#191b1f')
        } else if(oculto) {
          envolver(0,0,.1*Math.sin(2*Math.PI*u),1,()=>{
            c.beginPath();c.moveTo(-65,-60)
            c.bezierCurveTo(-61,-165,101,-139,65,-45)
            c.bezierCurveTo(49,-7,1,-23,1,35)
            c.strokeStyle=marfil;c.lineWidth=38;c.stroke()
            oval(1,108,22,22,marfil)
          })
        } else if(pintarFrente) {
          c.beginPath();c.roundRect(-210,-210,420,420,99);c.clip()
          pintarFrente(c,f)
        } else {
          // Sin identidad comprobada, pasar a la demostración de la tarea.
          caja(-210,-210,420,420,99,'#282c31')
          for(let i=0;i<3;i++){
            const t=Math.max(0,Math.min(1,v*4-i))
            caja(-151,-100+i*78,302,40,12,'#474b53')
            caja(-151,-100+i*78,80+t*202,40,12,marfil)
          }
        }
      })
      lectura={oculto,escala,y}
    }
  } finally { c.restore() }
  return {etapa,lectura}
}
