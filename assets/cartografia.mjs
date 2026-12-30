// Lectura única de TopoJSON y proyección determinista, sin red.
// Invocar con prepararMapaVG(topologia, { ...d3Geo, ...topojsonClient }).
export function prepararMapaVG(datos, api) {
  const {feature, geoMercator, geoEqualEarth, geoOrthographic, geoPath,
         geoDistance, geoContains, geoArea} = api
  const exige = (bien, causa) => { if (!bien) throw new Error(causa) }
  const par = p => Array.isArray(p) && p.length === 2 && p.every(Number.isFinite)
                  && Math.abs(p[0]) <= 180 && Math.abs(p[1]) <= 90
  exige(datos?.type === 'Topology' && datos.objects && datos.arcs?.length, 'Falta la topología')
  const local = !!datos.objects.provincias
  const leer = id => {
    exige(datos.objects[id], 'Falta la capa ' + id)
    return feature(datos, datos.objects[id])
  }
  const tierra = leer(local ? 'provincias' : 'paises')
  const regiones = new Map(tierra.features.map(p => [p.id, p]))
  exige(regiones.size === tierra.features.length && regiones.size === (local ? 11 : 258),
         'Cobertura de la edición incompleta')
  for (const p of regiones.values()) {
    const area = geoArea(p)
    exige(area > 0 && area < Math.PI * 2, 'Anillo vacío o invertido en ' + p.id)
  }
  const agua = local ? null : leer('lagos')
  const isla = local ? leer('islaReferencia') : null
  const litoral = local ? leer('litoralHuaral') : null
  const capitales = new Map(local ? leer('capitales').features.map(p =>
    [p.id, p.geometry.coordinates]) : [])
  for (const id of local ? ['1501', '0701', '1506'] : []) {
    const xy = capitales.get(id)
    exige(par(xy) && geoContains(regiones.get(id), xy), 'Capital fuera de su provincia ' + id)
  }
  function cuadro({ancho, alto, formato = local ? 'costa' : 'mundo', margen = 0,
                   centro = [0, 0], zoom = 1, foco = null} = {}) {
    exige([ancho, alto, margen, zoom].every(Number.isFinite) && margen >= 0 &&
      Math.min(ancho, alto) > 2 * margen && par(centro) && zoom >= 1, 'Cámara inválida')
    exige(local ? formato === 'costa' : ['mundo', 'globo'].includes(formato),
           'Escala incompatible con la fuente')
    exige(!foco || regiones.has(foco), 'Región desconocida')
    const globo = formato === 'globo'
    const esfera = {type:'Sphere'}
    let rect = [[margen, margen], [ancho - margen, alto - margen]]
    const proy = local ? geoMercator() : globo ? geoOrthographic() : geoEqualEarth()
    if (local) {
      const [o, s, e, n] = datos.vista
      const esquinas = [[o, s], [e, n]]
      proy.fitExtent(rect, {type:'MultiPoint', coordinates:esquinas})
      const [x0,y1] = proy(esquinas[0]), [x1,y0] = proy(esquinas[1])
      rect = [[x0, y0], [x1, y1]]
      const c = centro[0] === 0 && centro[1] === 0 ? proy.invert([ancho/2,alto/2]) : centro
      exige(c[0] >= o && c[0] <= e && c[1] >= s && c[1] <= n, 'Vista fuera del recorte costero')
      const [px,py] = proy(c)
      const [tx,ty] = proy.translate()
      const ajustar = (v,min,max) => Math.max(min,Math.min(max,v))
      const dx = ajustar(ancho/2-zoom*px, x1*(1-zoom), x0*(1-zoom))
      const dy = ajustar(alto/2-zoom*py, y1*(1-zoom), y0*(1-zoom))
      proy.scale(proy.scale()*zoom).translate([zoom*tx+dx, zoom*ty+dy])
    } else {
      if (globo) proy.rotate([-centro[0],-centro[1]]).clipAngle(90)
      else {
        exige(centro[1] === 0, 'El planisferio gira por longitud')
        proy.rotate([-centro[0],0])
      }
      proy.fitExtent(rect,esfera)
      proy.scale(proy.scale()*zoom)
    }
    proy.precision(0.15).clipExtent(rect)
    const [[izq,arriba],[der,abajo]] = rect
    function punto(xy) {
      exige(par(xy), 'Usa [longitud, latitud] en grados')
      if (globo && geoDistance(centro,xy) >= Math.PI/2) return null
      const [x,y] = proy(xy)
      if (!Number.isFinite(x+y) || x < izq || x > der || y < arriba || y > abajo) return null
      return [x,y]
    }
    function dibujar(ctx, {avance = 0, capital = null, costaHuaral = false} = {}) {
      exige(Number.isFinite(avance) && avance >= 0 && avance <= 1, 'Progreso inválido')
      exige(capital === null || capitales.has(capital), 'Falta una capital documentada')
      exige(!costaHuaral || local, 'El litoral requiere la vista regional')
      const pos = capital === null ? null : punto(capitales.get(capital))
      const trazo = geoPath(proy,ctx)
      const unidad = Math.min(der-izq,abajo-arriba)/500
      const capa = (obj,relleno,borde,grosor=1) => {
        ctx.beginPath()
        trazo(obj)
        if (relleno) { ctx.fillStyle = relleno; ctx.fill() }
        if (borde) { ctx.strokeStyle = borde; ctx.lineWidth = grosor*unidad; ctx.stroke() }
      }
      ctx.save()
      try {
        ctx.beginPath()
        ctx.rect(izq,arriba,der-izq,abajo-arriba)
        ctx.clip()
        ctx.lineJoin = 'round'
        ctx.lineCap = 'round'
        if (local) {
          ctx.fillStyle = '#123349'
          ctx.fillRect(izq,arriba,der-izq,abajo-arriba)
          ctx.save()
          ctx.translate(0,3*unidad)
          capa(tierra,'#081e2f',null)
          ctx.restore()
          capa(isla,'#d9ceae','#fff5d7',0.65)
        } else capa(esfera,'#123349','#668697',1.1)
        capa(tierra,'#e0d5b8','#968e7a',local ? 0.95 : 0.36)
        if (foco && avance>0) {
          ctx.save()
          ctx.globalAlpha *= avance
          capa(regiones.get(foco),'#ed994d','#fff1cf',local ? 1.6 : 0.7)
          ctx.restore()
        }
        if (agua) capa(agua,'#123349',null)
        if (costaHuaral && avance>0) {
          ctx.save()
          ctx.globalAlpha *= avance
          capa(litoral,null,'#623411',5)
          capa(litoral,null,'#ffe38c',2.6)
          ctx.restore()
        }
        if (pos && avance>0) {
          const [x,y] = pos
          const r = unidad*(3+3*avance)
          ctx.beginPath()
          ctx.arc(x,y,r,0,2*Math.PI)
          ctx.fillStyle='#812f1e'
          ctx.fill()
          ctx.lineWidth=unidad*1.8
          ctx.strokeStyle='#fff6df'
          ctx.stroke()
        }
      } finally { ctx.restore() }
      return pos
    }
    return {proy, rect, punto, dibujar}
  }
  return {cuadro, regiones, capitales, litoral, agua}
}
