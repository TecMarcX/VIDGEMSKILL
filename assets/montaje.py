"""Adaptador de TIMELINE_MANIFEST. No observa una película ni certifica el QA visual.
Conserva tiempos exactos en la planificación y coteja registros externos en presentación.
"""
from fractions import Fraction as F
from math import ceil, floor
from bisect import bisect_left, bisect_right
import hashlib
import json
import re
import unicodedata

def _exige(condicion, causa):
    if not condicion:
        raise ValueError(causa)

def _tiempo(x):
    try:
        _exige(type(x) in (int,float,str,F), "Tiempo sin tipo numérico")
        return F(str(x))
    except (ValueError,ZeroDivisionError,OverflowError) as e:
        raise ValueError("Tiempo ilegible") from e

def _indice(x):
    return type(x) is int and x >= 0

def _literal(x):
    _exige(isinstance(x,str) and x.strip(), "Falta un identificador o literal")
    return unicodedata.normalize("NFC",x.strip())

def _unicos(filas):
    tabla={}
    for f in filas:
        _exige(isinstance(f,dict), "Se esperaba una fila")
        clave=_literal(f.get("id"))
        _exige(clave not in tabla and clave==f["id"], "ID repetido o sin normalizar: "+clave)
        tabla[clave]=f
    return tabla

def leer_json_vg(texto):
    def pares(filas):
        r={}
        for k,v in filas:
            _exige(k not in r, "Clave JSON repetida: "+k)
            r[k]=v
        return r
    def invalido(s):
        raise ValueError("Constante inválida: "+s)
    return json.loads(texto,object_pairs_hook=pares,parse_float=F,parse_constant=invalido)

def plan_medios_vg(ficha):
    """Para órdenes de video ya interpretadas, nunca inferir permisos de una cita."""
    def flag(k,base=False):
        v=ficha.get(k,base)
        if type(v) is not bool: raise ValueError(k+" debe ser booleano")
        return v
    mezcla=flag("mezcla_explicita")
    prohibido=flag("sin_inserciones")
    limitada=flag("solo_adjuntos")
    estudio=not flag("sin_referencias")
    web=not flag("sin_internet") and not limitada and estudio
    red=ficha.get("red","comprobar")
    if red not in ("comprobar","disponible","parcial","sin_acceso"):
        raise ValueError("Estado de red no comprobado")
    buscar=("omitir" if not web else "local" if red=="sin_acceso"
            else "comprobar" if red=="comprobar" else "obligatoria")
    cita=ficha.get("orden_mezcla")
    if mezcla and (not isinstance(cita,str) or not cita.strip()):
        raise ValueError("Falta la orden de mezcla del usuario")
    if mezcla:
        import re, unicodedata
        # Salvaguarda de la cláusula interpretada. No concede permisos por palabras sueltas.
        t=unicodedata.normalize("NFKC",cita).casefold().replace("’","'")
        veto=r"\b(no|sin|nunca|jamás|tampoco|evita|never|not|without|don't|dont|cannot|não|nao|sem|nem|не|нет|без|никогда)\b"
        ajena=r"""[«»“”„"]|(?:^|\s)'[^']+'|\b(dice|dijo|says?|disse|diz|говорит|ejemplo|example|exemplo|пример|diálogo|dialogue|cita|quote|цитата)\b"""
        solo=r"\b(s[oó]lo|apenas|only|solely|только)\b.*\b(referenc\w*|referênc\w*|estud\w*|study|образец|референс\w*)\b"
        soporte=r"\b(foto\w*|im[aá]ge\w*|captura\w*|fondo|l[aá]mina|original\w*|photo\w*|picture\w*|screenshot\w*|background|still|fundo|фото\w*|сним\w*|изображ\w*|фон\w*)\b"
        unir=r"\b(combin\w*|mezcl\w*|integr\w*|superp\w*|compon\w*|overlay\w*|composit\w*|mix\w*|blend\w*|mistur\w*|sobrepo\w*|junt\w*|налож\w*|совмест\w*)\b"
        capa=r"\b(encima|sobre|fondo|detrás|above|over|onto|background|fundo|cima|поверх|фон\w*)\b"
        rig=r"\b(anim\w*|rig\w*|movimiento|motion|movimento|аним\w*|движ\w*)\b"
        if (any(re.search(rx,t) for rx in (veto,ajena,solo)) or not re.search(soporte,t)
            or not (re.search(unir,t) or re.search(capa,t) and re.search(rig,t))):
            raise ValueError("Verifica la cláusula afirmativa de composición y su alcance")
    combinar=mezcla and not prohibido and estudio
    actuacion=ficha.get("actuacion","exagerada")
    if not isinstance(actuacion,str) or not actuacion.strip():
        raise ValueError("Normaliza la actuación")
    return dict(busqueda=buscar,preguntar_por_red=False,
                referencias="mezcla_acotada" if combinar else "estudio" if estudio else "ninguna",
                originales_en_escena=[],generar_imagenes=False,render="animacion_por_codigo",
                actuacion=actuacion.strip())

def _reloj(plan):
    meta=plan["meta"]
    fps=_tiempo(meta["fps"])
    n=meta["total_frames"]
    _exige(fps>0 and _indice(n) and n>0,"Reloj no válido")
    # Al copiar vídeo aprobado se conserva la frecuencia fuente. Un plan antiguo
    # sin técnica solo permite comprobar sus tiempos, nunca certificar la técnica.
    if meta.get("render")!="copiar_video":
        tasas={"2D":30,"2.5D":60,"3D":45,"2D+3D":45,"MID":45}
        planos=plan.get("planos",[])
        tipados=[p["tecnica"] for p in planos if "tecnica" in p]
        if tipados or "tecnica" in meta:
            _exige((not tipados or len(tipados)==len(planos)) and all(t in tasas for t in tipados),
                    "Técnica incompleta o desconocida")
            r={tasas[t] for t in tipados}
            global_=tasas.get(meta.get("tecnica"))
            base=45 if 45 in r else 60 if 60 in r else 30 if r else global_
            _exige(fps==base and ("tecnica" not in meta or global_==base),"Reloj distinto de la técnica")
    if "cierre" in meta:
        c=meta["cierre"]
        _exige(_indice(c["total_frames"]) and c["total_frames"]==n and _tiempo(c["fps"])==fps
                and _indice(c["ultimo"]) and c["ultimo"]==n-1 and _tiempo(c["duracion_s"])==n/fps
                and ceil(_tiempo(c["fin_s"])*fps)==n,"Cierre de otro montaje")
    margen=meta.get("margen",2)
    _exige(_indice(margen) and margen<=2,"Margen excesivo")
    voz=meta.get("con_voz",True)
    _exige(type(voz) is bool,"Falta indicar el uso de voz")
    return fps,n,margen,voz

def primer_cierre_vg(ruta,candidatos,*,con_voz=True):
    """Elige entre finales medidos en segundos. No estima habla ni acredita el MP4."""
    fps=_tiempo(ruta["fps"])
    _exige(fps>0 and type(con_voz) is bool,"Reloj de cierre")
    def limite(k):
        v=ruta.get(k)
        if v is None: return None
        q=_tiempo(v)
        _exige(q>0,"Límite inválido")
        return q
    a,b=limite("minimo_s"),limite("maximo_s")
    _exige(a is None or b is None or a<=b,"Intervalo invertido")
    if a==b and a is not None:
        _exige((a*fps).denominator==1,"Duración exacta fuera de la cuadrícula")
    opciones=[]
    for clave,c in _unicos(candidatos).items():
        _literal(c.get("evidencia"))
        # Un final que aún debe algo al guion no cuenta como cierre.
        if c.get("falta") is not None:
            _literal(c["falta"])
            continue
        partes={k:_tiempo(c.get(k)) for k in ("accion","resultado","pausa","efecto")}
        _exige(min(partes.values())>=0 and min(partes["accion"],partes["resultado"])>0,
                "Faltan acción o consecuencia")
        if con_voz:
            voz=_tiempo(c.get("voz"))
            _exige(voz>0,"Falta la voz ensamblada")
            partes["voz"]=voz+F(7,20)
        else:
            _exige(c.get("voz") is None,"Voz imprevista")
        t=max(partes.values())
        n=ceil(t*fps)
        if (a is None or t>=a) and (b is None or n/fps<=b):
            opciones.append((t,clave,n))
    _exige(opciones,"PENDIENTE: ajustar la explicación y volver a medir sin recorte ni relleno")
    t,clave,n=min(opciones)
    return dict(id=clave,fin_s=str(t),fps=str(fps),total_frames=n,ultimo=n-1,duracion_s=str(n/fps))

def ventanas_vg(plan,palabras):
    """Vista calculada del plan. No escribe, redondea ni realinea el audio."""
    fps,n,margen,voz=_reloj(plan)
    planos=_unicos(plan["planos"])
    hitos=_unicos(plan["sync_events"])
    tokens=_unicos(palabras)
    _exige(hitos and planos,"Faltan planos o hitos")
    _exige(voz==bool(tokens),"Comprueba las palabras o la señal muda")
    ultimo=0
    for p in planos.values():
        a,b=p["inicio"],p["fin"]
        _exige(_indice(a) and _indice(b) and a==ultimo<b<=n,p["id"]+": hueco o solape en el corte base")
        ultimo=b
    _exige(ultimo==n,"Cobertura incompleta")
    for r in tokens.values():
        a,b=map(_tiempo,(r["inicio"],r["fin"]))
        _exige(0<=a<b<=n/fps,r["id"]+": palabra fuera del maestro")
        _literal(r["palabra"])
    filas=[]
    for k,e in hitos.items():
        p=planos.get(e.get("plano_id"))
        _exige(p is not None,k+": falta el plano")
        for campo in ("frase_id","clave","prueba_visible"):
            _literal(e.get(campo))
        m=_tiempo(e["segundo_maestro"])
        _exige(0<=m<n/fps,k+": fuera del vídeo")
        if voz:
            t=tokens.get(e.get("palabra_id"))
            _exige(t and _literal(t["palabra"])==_literal(e.get("palabra")),k+": palabra u ocurrencia distinta")
            _exige(t["frase_id"]==e["frase_id"],k+": otra frase")
            if "hablante" in t:
                _exige(e.get("hablante")==t["hablante"], k+": otra voz")
            tipo=e.get("ancla","inicio")
            if tipo in ("inicio","fin"):
                _exige(m==_tiempo(t[tipo]),k+": instante verbal incorrecto")
            else:
                _exige(tipo=="fonema" and _tiempo(t["inicio"])<=m<_tiempo(t["fin"]) and
                        m in [_tiempo(v) for v in t.get("fonemas",[])],k+": falta verificar el fonema")
        else:
            _exige(not e.get("palabra_id") and not e.get("palabra"),k+": voz en tramo mudo")
            _literal(e.get("senal"))
        f0=ceil(m*fps)
        fin=e["fin"]
        _exige(_indice(fin) and p["inicio"]<=f0<fin<=n,k+": corte, lectura o salida imposible")
        if fin>p["fin"]:
            _literal(e.get("continuidad"))
        limite=min(fin-1,p["fin"]-1,floor(m*fps+margen))
        _exige(f0<=limite,k+": el reloj no permite esa precisión")
        prep=e.get("preparacion")
        if prep is not None:
            _exige(_indice(prep) and 0<=prep<f0 and f0-prep<=fps/2,k+": entrada demasiado larga")
            _literal(e.get("apoyo_previo"))
        filas.append(dict(id=k,plano=p["id"],ideal=f0,ultimo=limite,fin=fin,clave=e["clave"],
                          frase=e["frase_id"],segundo=str(m),prueba_visible=e["prueba_visible"]))
    return sorted(filas,key=lambda r:(r["ideal"],r["id"]))

def auditar_vg(plan,palabras,pts,observado,origen=0,error_pts=0):
    """Cruza la primera lectura por ID con PTS y la mezcla realmente oída.
    origen se aplica por igual a los PTS de imagen y a los instantes de audio.
    """
    fps,n,margen,voz=_reloj(plan)
    base=_tiempo(origen)
    tol=_tiempo(error_pts)
    _exige(0<=tol<1/(2*fps),"Cuantización de PTS indebida")
    _exige(len(pts)==n,"Faltan o sobran fotogramas decodificados")
    reloj=[_tiempo(t)-base for t in pts]
    for j,t in enumerate(reloj):
        _exige(abs(t-j/fps)<=tol and (not j or reloj[j-1]<t),f"PTS discontinuo en {j}")
    tabla=_unicos(observado)
    previstos=_unicos(plan["sync_events"])
    _exige(tabla.keys()==previstos.keys(),"Cobertura distinta de los hitos")
    filas=ventanas_vg(plan,palabras)
    salida=[]
    for fila in filas:
        k=fila["id"]
        e,v=previstos[k],tabla[k]
        m=_tiempo(fila["segundo"])
        if voz:
            a=_tiempo(v["audio_pts"])-base
            _literal(v.get("evidencia_audio"))
            _exige(v.get("palabra_id")==e["palabra_id"],k+": otra aparición oída")
        else:
            _exige(v.get("audio_pts") is None,k+": no corresponde una ancla de voz")
            a=m
        j=v["primera_lectura"]
        _exige(_indice(j) and fila["ideal"]<=j<=fila["ultimo"],k+": ventana de lectura")
        _literal(v.get("evidencia_visual"))
        _exige(v.get("clave")==e["clave"],k+": estado observado distinto")
        _exige(v.get("anterior_limpio") is True,k+": adelanto visible o sin revisar")
        _exige(0<=a<n/fps and abs(a-m)<=margen/fps,k+": deriva de la mezcla")
        ini=bisect_left(reloj,max(m,a))
        fin=bisect_right(reloj,min(m,a)+margen/fps)-1
        _exige(ini<=j<=fin,k+": imagen fuera de ambas anclas")
        if "preparacion" in e:
            _exige(v.get("preparacion_neutra") is True and reloj[j]-reloj[e["preparacion"]]<=F(1,2),
                    k+": preparación reveladora o larga")
        if "sfx" in e:
            s=v.get("efecto")
            _exige(isinstance(s,dict) and s.get("objetivo")==e["sfx"]["objetivo"], k+": objeto sonoro incorrecto")
            _literal(s.get("evidencia"))
            f=s["inicio_visible"]
            tipo=e["sfx"].get("tipo")
            _literal(s["objetivo"])
            _exige(tipo in ("pasada","corte","contacto","detalle") and
                   (tipo not in ("contacto","corte") or f==j) and
                   (tipo!="pasada" or (_indice(f) and fila["fin"]-f>=2)),
                   k+": causa o instante del efecto incorrectos")
            _exige(_indice(f) and f<=j and 0<=_tiempo(s["ataque_pts"])-base-reloj[f]<=1/fps,
                    k+": ataque desfasado del inicio visible")
            acento=_tiempo(s["acento_pts"])-base
            _exige(_tiempo(s["ataque_pts"])-base<=acento<fila["fin"]/fps and
                    abs(acento-reloj[j])<=1/fps,k+": acento desfasado")
        else:
            _exige(not v.get("efecto"),k+": efecto sin causa")
        salida.append(dict(id=k,cuadro=j,ideal=ini,desvio_M=str(reloj[j]-m),
                           desvio_A=str(reloj[j]-a) if voz else None,revisar=j!=ini))
    return salida

def colocar_foley_vg(marca,fps,primera_accion,impacto,fin):
    """Alinea una fuente PCM con el impacto, con silencio previo a la acción.
    Los intervalos de destino y de lectura son semiabiertos en muestras.
    """
    r=_tiempo(fps)
    hz,n,a=(marca[k] for k in ("hz","muestras","ancla"))
    _exige(all(_indice(x) for x in (hz,n,a,primera_accion,impacto,fin)) and
            r>0 and hz>0 and a<n and primera_accion<=impacto<fin,"Marca de foley imposible")
    t=ceil(impacto*hz/r)
    corte=ceil(primera_accion*hz/r)
    arranque=t-a
    i=max(0,corte-arranque)
    j=min(n,ceil(fin*hz/r)-arranque)
    _exige(i<=a<j,"Ancla recortada")
    return dict(fuente=[i,j],destino=[arranque+i,arranque+j],muestra_impacto=t,
                revisar_entrada=i>0,revisar_cola=j<n)

def vigencia_vg(manifiesto,hash_archivo,pases):
    """Invalida expedientes desfasados. El contenido se inspecciona en Q0–Q8."""
    _,n,_,_=_reloj(manifiesto)
    _exige(re.fullmatch("[0-9a-f]{64}",hash_archivo) and
            manifiesto["meta"].get("sha256_mp4")==hash_archivo,"Cambio de candidato")
    controles=_unicos(pases)
    _exige(set(controles)==set("ABCDE"),"Falta un pase independiente")
    firmas=set()
    for k,f in controles.items():
        _exige(f.get("sha256_mp4")==hash_archivo and f.get("estado")=="PASS",k+": pase de otra revisión o pendiente")
        _exige(isinstance(f.get("evidencia"),str) and f["evidencia"].strip(),k+": informe vacío")
        sello=hashlib.sha256(f["evidencia"].strip().encode("utf-8")).hexdigest()
        _exige(sello not in firmas,k+": informe clonado")
        firmas.add(sello)
        fin=0
        for desde,hasta in sorted(f["tramos"]):
            _exige(_indice(desde) and _indice(hasta) and desde<=fin and desde<hasta<=n,k+": cobertura discontinua")
            fin=max(fin,hasta)
        _exige(fin==n,k+": revisión truncada")
    return sorted(firmas)

def fuentes_rig_vg(nodos,salida,intervalo,actores,permisos=()):
    """Comprueba las dependencias reales del tramo. No observa el MP4."""
    a,b=intervalo
    _exige(_indice(a) and _indice(b) and a<b,"Intervalo de fuentes")
    grafo=_unicos(nodos)
    autorizados=_unicos(permisos)
    vistos=set()
    camino=set()
    def visitar(k):
        k=_literal(k)
        if k in vistos: return
        _exige(k in grafo and k not in camino,k+": dependencia ausente o ciclo")
        camino.add(k)
        n=grafo[k]
        clase=n.get("clase")
        _exige(clase in ("pieza","material","efecto","composicion","original"),
               k+": fuente de estudio, generada o sin clasificar")
        _literal(n.get("origen"))
        deps=n.get("usa")
        _exige(type(deps) is list and (clase!="composicion" or deps),k+": faltan entradas")
        if clase=="original":
            r=autorizados.get(k)
            _exige(r and r.get("origen")==n["origen"] and
                   _indice(r.get("inicio")) and _indice(r.get("fin")) and
                   r["inicio"]<=a<b<=r["fin"],k+": original fuera de permiso")
            for campo in ("cita","licencia","region"):
                _literal(r.get(campo))
            plan_medios_vg(dict(mezcla_explicita=True,orden_mezcla=r["cita"]))
            _exige(r["region"]==n.get("region"),k+": otra region")
        for d in deps: visitar(d)
        vistos.add(k)
        camino.remove(k)
    visitar(salida)
    _exige(type(actores) is list and actores,"Falta la pieza que realiza el verbo")
    for k in actores:
        _exige(k in vistos and grafo[k]["clase"]=="pieza",k+": sin modelo en salida")
        _literal(grafo[k].get("control"))
    return sorted(vistos)
