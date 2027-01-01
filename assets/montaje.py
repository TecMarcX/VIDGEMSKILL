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
    solicitada=flag("permiso_ya_pedido")
    nivel=ficha.get("nivel_animacion","alto")
    escala={"bajo":"bajo","low":"bajo","baixo":"bajo","низкий":"bajo",
            "medio":"medio","medium":"medio","médio":"medio","средний":"medio",
            "alto":"alto","high":"alto","высокий":"alto",
            "máximo":"máximo","maximo":"máximo","maximum":"máximo","максимальный":"máximo"}
    if not isinstance(nivel,str) or nivel.strip().casefold() not in escala:
        raise ValueError("Normaliza el nivel de animación")
    nivel=escala[nivel.strip().casefold()]
    red=ficha.get("red","comprobar")
    if red not in ("comprobar","disponible","parcial","sin_acceso","requiere_permiso","denegada"):
        raise ValueError("Estado de red no comprobado")
    buscar=("omitir" if not web else "local" if red in ("sin_acceso","denegada")
            else ("pendiente" if solicitada else "solicitar") if red=="requiere_permiso"
            else "comprobar" if red=="comprobar" else "obligatoria")
    cita=ficha.get("orden_mezcla")
    if mezcla and (not isinstance(cita,str) or not cita.strip()):
        raise ValueError("Falta la orden de mezcla del usuario")
    if mezcla or flag("nano_explicito"):
        import re, unicodedata
        # Salvaguarda de la cláusula interpretada. No concede permisos por palabras sueltas.
        def clausula(texto):
            if not isinstance(texto,str) or not texto.strip(): raise ValueError("Falta cláusula")
            return unicodedata.normalize("NFKC",texto).casefold().replace("’","'")
        veto=r"\b(no|sin|nunca|jamás|tampoco|evita|never|not|without|don't|dont|cannot|não|nao|sem|nem|не|нет|без|никогда)\b"
        ajena=r"""[«»“”„"]|(?:^|\s)'[^']+'|\b(dice|dijo|says?|disse|diz|говорит|ejemplo|example|exemplo|пример|diálogo|dialogue|cita|quote|цитата)\b"""
        solo=r"\b(s[oó]lo|apenas|only|solely|только)\b.*\b(referenc\w*|referênc\w*|estud\w*|study|образец|референс\w*)\b"
        def afirmar(c):
            t=clausula(c)
            if any(re.search(rx,t) for rx in (veto,ajena,solo)):
                raise ValueError("Atribuye la cláusula antes de dar permiso")
            return t
    if mezcla:
        t=afirmar(cita)
        soporte=r"\b(foto\w*|im[aá]ge\w*|captura\w*|fondo|l[aá]mina|original\w*|photo\w*|picture\w*|screenshot\w*|background|still|fundo|фото\w*|сним\w*|изображ\w*|фон\w*)\b"
        unir=r"\b(combin\w*|mezcl\w*|integr\w*|superp\w*|compon\w*|overlay\w*|composit\w*|mix\w*|blend\w*|mistur\w*|sobrepo\w*|junt\w*|налож\w*|совмест\w*)\b"
        capa=r"\b(encima|sobre|fondo|detrás|above|over|onto|background|fundo|cima|поверх|фон\w*)\b"
        rig=r"\b(anim\w*|rig\w*|movimiento|motion|movimento|аним\w*|движ\w*)\b"
        visible=r"\b(mu[eé]str\w*|pon(?:me|lo|la)?|inclu\w*|inserta\w*|mostrar|exhibe\w*|show|display|insert|mostr\w*|exib\w*|покаж\w*|встав\w*)\b"
        documental=re.search(visible,t) and re.search(r"\b(real\w*|original\w*|pantalla|archivo|screen|acervo|tela|экран\w*|архив\w*)\b",t)
        if (not re.search(soporte,t)
            or not (re.search(unir,t) or re.search(capa,t) and re.search(rig,t) or documental)):
            raise ValueError("Verifica la cláusula afirmativa de composición y su alcance")
    combinar=mezcla and not prohibido and estudio
    nano=flag("nano_explicito")
    pantalla=flag("nano_visible")
    if pantalla and not nano: raise ValueError("Falta la orden de Nano Banana")
    if nano:
        # Decisión sobre una cláusula ya atribuida al usuario, nunca el prompt bruto.
        orden=clausula(ficha.get("orden_nano"))
        crear=r"\b(?:g[eé]nera\w*|cr[eé]a\w*|recr[eé]a\w*|creates?|generate\w*|recreate\w*|haz(?:me|lo)?|dibuja\w*|ilustra\w*|make|render|draw|use|usa|utiliza|utilice|gere|crie|faça|созда\w*|сгенерир\w*)\b"
        if (any(re.search(rx,orden) for rx in (veto,ajena))
            or not re.search(r"\bnano[\s-]*banana\b",orden) or not re.search(crear,orden)
            or re.search(r"\b(?:sobre|about|acerca de|como|like|про|как)\s+nano[\s-]*banana\b",orden)):
            raise ValueError("Falta una petición de generación atribuible")
        if pantalla:
            mostrar=afirmar(ficha.get("orden_visible"))
            if not re.search(r"\b(pon\w*|inclu\w*|proy[eé]c\w*|mu[eé]str\w*|exhib\w*|inser\w*|situ\w*|coloca\w*|show|display|project\w*|mostr\w*|exib\w*|покаж\w*|встав\w*)\b",mostrar):
                raise ValueError("Falta una petición de exhibición")
    veta_crear=flag("sin_generacion")
    usa_red=flag("nano_usa_red",True)
    red_cerrada=flag("sin_internet") or red in ("sin_acceso","denegada","requiere_permiso")
    generar=nano and not limitada and not veta_crear and not (usa_red and red_cerrada)
    exhibir=generar and pantalla and not prohibido
    for k in ("imagenes_nano","cuadros_nano"):
        if k in ficha and (not nano or type(ficha[k]) is not int or ficha[k]<=0):
            raise ValueError("Revisa "+k)
    actuacion=ficha.get("actuacion","exagerada")
    if not isinstance(actuacion,str) or not actuacion.strip():
        raise ValueError("Normaliza la actuación")
    return dict(busqueda=buscar,preguntar_por_red=buscar=="solicitar",
                descargar_estudio=buscar=="obligatoria",nivel_animacion=nivel,
                nano_visible=exhibir,imagenes_nano=ficha.get("imagenes_nano"),
                cuadros_nano=ficha.get("cuadros_nano"),
                referencias="mezcla_acotada" if combinar else "estudio" if estudio else "ninguna",
                originales_en_escena=[],generar_imagenes=generar,render="animacion_por_codigo",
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
    """Plan de trabajo con cadencia nominal. El cierre utiliza los PTS medidos."""
    return _ventanas_vg(plan,palabras,None)

def _ventanas_vg(plan,palabras,reloj):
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
            if tipo!="inicio":
                _literal(e.get("motivo_ancla"))
            if tipo in ("inicio","fin"):
                _exige(m==_tiempo(t[tipo]),k+": instante verbal incorrecto")
            else:
                _exige(tipo=="fonema" and _tiempo(t["inicio"])<=m<_tiempo(t["fin"]) and
                        m in [_tiempo(v) for v in t.get("fonemas",[])],k+": falta verificar el fonema")
        else:
            _exige(not e.get("palabra_id") and not e.get("palabra"),k+": voz en tramo mudo")
            _literal(e.get("senal"))
        f0=ceil(m*fps) if reloj is None else bisect_left(reloj,m)
        fin=e["fin"]
        _exige(_indice(fin) and p["inicio"]<=f0<fin<=n,k+": corte, lectura o salida imposible")
        if fin>p["fin"]:
            _literal(e.get("continuidad"))
        ultimo_m=floor(m*fps+margen) if reloj is None else bisect_right(reloj,m+margen/fps)-1
        limite=min(fin-1,p["fin"]-1,ultimo_m)
        _exige(f0<=limite,k+": el reloj no permite esa precisión")
        if "entrada_enfasis" in e:
            apoyo=e["entrada_enfasis"]
            _exige(voz and e.get("tipo")=="texto" and isinstance(apoyo,dict),
                    k+": el apoyo excepcional solo acompaña a una palabra con voz")
            _literal(apoyo.get("apoyo"))
            _literal(apoyo.get("motivo"))
        prep=e.get("preparacion")
        if prep is not None:
            _exige(_indice(prep) and prep<f0,k+": preparación fuera de plano")
            lapso=(f0-prep)/fps if reloj is None else reloj[f0]-reloj[prep]
            _exige(lapso<=F(1,2),k+": entrada demasiado larga")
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
    filas=_ventanas_vg(plan,palabras,reloj)
    salida=[]
    for fila in filas:
        k=fila["id"]
        e,v=previstos[k],tabla[k]
        m=_tiempo(fila["segundo"])
        if voz:
            _exige(v.get("audio_pts") is not None,k+": PENDIENTE, falta medir la voz")
            a=_tiempo(v["audio_pts"])-base
            _literal(v.get("evidencia_audio"))
            _exige(v.get("palabra_id")==e["palabra_id"],k+": otra aparición oída")
        else:
            _exige(v.get("audio_pts") is None,k+": no corresponde una ancla de voz")
            a=m
        _exige(v.get("primera_lectura") is not None,k+": PENDIENTE, falta medir la primera lectura")
        j=v["primera_lectura"]
        _exige(_indice(j) and fila["ideal"]<=j<=fila["ultimo"],k+": ventana de lectura")
        _literal(v.get("evidencia_visual"))
        _exige(v.get("clave")==e["clave"],k+": estado observado distinto")
        _exige(v.get("anterior_limpio") is True,k+": adelanto visible o sin revisar")
        _exige(0<=a<n/fps and abs(a-m)<=margen/fps,k+": deriva de la mezcla")
        primero=bisect_left(reloj,a)
        ini=bisect_left(reloj,max(m,a))
        fin=bisect_right(reloj,min(m,a)+margen/fps)-1
        _exige(ini<=j<=fin,k+": imagen fuera de ambas anclas")
        if "preparacion" in e:
            _exige(v.get("preparacion_neutra") is True and 0<reloj[j]-reloj[e["preparacion"]]<=F(1,2),
                    k+": preparación reveladora o larga")
        _exige(("entrada_enfasis" in e)==("entrada_enfasis" in v),k+": apoyo no previsto o sin observar")
        if "entrada_enfasis" in e:
            apoyo=v["entrada_enfasis"]
            _exige(isinstance(apoyo,dict) and apoyo.get("neutra") is True and
                    apoyo.get("apoyo")==e["entrada_enfasis"]["apoyo"],k+": apoyo distinto o revelador")
            p,antes=apoyo.get("inicio"),apoyo.get("primera_vista")
            _exige(_indice(antes) and _indice(p) and antes<p<j and reloj[p]<min(m,a)
                    and max(m,a)-reloj[p]<=margen/fps and reloj[j]-reloj[p]<=F(1,2),
                    k+": apoyo nuevo o fuera de margen")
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
                           desvio_A=str(reloj[j]-a) if voz else None,primero_senal=primero,
                           revisar=j!=ini or primero!=ini or abs(a-m)>1/fps))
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

def fuentes_rig_vg(nodos,salida,intervalo,actores,permisos=(),*,politica=None):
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
        _exige(clase in ("pieza","material","efecto","composicion","original","nano"),
               k+": fuente de estudio, generada o sin clasificar")
        _literal(n.get("origen"))
        deps=n.get("usa")
        _exige(type(deps) is list and (clase!="composicion" or deps),k+": faltan entradas")
        if clase in ("original","nano"):
            if clase=="nano": _exige(politica is not None,k+": falta verificar la orden vigente")
            if politica is not None:
                permitido=(politica.get("nano_visible") is True and politica.get("generar_imagenes") is True if clase=="nano"
                           else politica.get("referencias")=="mezcla_acotada")
                _exige(permitido,k+": permiso revocado o fuera de alcance")
            r=autorizados.get(k)
            _exige(r and r.get("origen")==n["origen"] and
                   _indice(r.get("inicio")) and _indice(r.get("fin")) and
                   r["inicio"]<=a<b<=r["fin"],k+": original fuera de permiso")
            for campo in ("cita","licencia","region"):
                _literal(r.get(campo))
            if clase=="original":
                r0=plan_medios_vg(dict(mezcla_explicita=True,orden_mezcla=r["cita"]))
                _exige(r0["referencias"]=="mezcla_acotada",k+": mezcla sin autorizar")
            else:
                _exige(n.get("motor")=="Nano Banana" and r.get("motor")=="Nano Banana",
                       k+": motor sin acreditar")
                r0=plan_medios_vg(dict(nano_explicito=True,orden_nano=r["cita"],
                    nano_visible=True,orden_visible=r.get("cita_visible")))
                _exige(r0["nano_visible"] and not deps,k+": inserción generada inválida")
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

def cierre_de_timing_vg(plan,palabras,pts,observado,*,origen=0,error_pts=0):
    """Control final estricto. La ventana de diagnóstico no es un presupuesto de retraso."""
    fps,n,_,voz=_reloj(plan)
    _exige(plan["meta"].get("render")!="copiar_video","Copia de video, verificar paridad del original")
    vistos=list(observado)
    filas=auditar_vg(plan,palabras,pts,vistos,origen=origen,error_pts=error_pts)
    tabla=_unicos(vistos)
    prev=_unicos(plan["sync_events"])
    por_id={r["id"]:r for r in filas}
    # Una malla de PTS redondeados puede desplazar la primera presentación permitida.
    reloj=[_tiempo(t)-_tiempo(origen) for t in pts]
    for r in filas:
        k=r["id"]
        v=tabla[k]
        e=prev[k]
        f=r["cuadro"]
        if voz:
            _exige(abs(_tiempo(v["audio_pts"])-_tiempo(origen)-_tiempo(e["segundo_maestro"]))<=1/fps
                    and r["primero_senal"]==r["ideal"],k+": realinear la mezcla con el maestro")
        _exige(not r["revisar"] and f==r["ideal"],k+": reconstruir en el primer PTS compartido")
        if "predecesor" in e:
            anterior=e["predecesor"]
            _exige(anterior in por_id and por_id[anterior]["cuadro"]<f,k+": consecuencia antes de su causa")
        if "grupo" in e:
            _literal(e["grupo"])
        # El propio sujeto puede continuar en otra cámara siempre que conserve el ID y el estado.
        _exige(reloj[f]<_tiempo(e["fin"])/fps,k+": primera lectura fuera de tramo")
    grupos={}
    for k,e in prev.items():
        if "grupo" not in e: continue
        a=por_id[k]["cuadro"]
        _exige(grupos.setdefault(e["grupo"],a)==a,k+": contacto simultáneo dividido")
    return filas


def continuidad_de_planos_vg(plan,partitura,nivel="alto"):
    """Contrasta decisiones de escena declaradas. La forma, el sentido y el montaje se miran aparte."""
    fps,n,_,_=_reloj(plan)
    _exige(nivel in ("bajo","medio","alto","máximo"),"Nivel desconocido")
    planos=_unicos(plan["planos"])
    filas=_unicos(partitura)
    _exige(filas.keys()==planos.keys() and planos,"Partitura sin correspondencia")
    ultima={}
    anterior=None
    resultados=[]
    cursor=0
    for k,p in planos.items():
        _exige(_indice(p["inicio"]) and _indice(p["fin"]) and p["inicio"]==cursor<p["fin"]<=n,
               k+": discontinuidad temporal")
        cursor=p["fin"]
        r=filas[k]
        for c in ("ambiente","encuadre","foco","verbo","estado_in","estado_out","evidencia"):
            _literal(r.get(c))
        sitio=r["ambiente"]
        if anterior is None: operacion="abrir"
        elif sitio==anterior["ambiente"]:
            operacion="mantener"
            if r["encuadre"]==anterior["encuadre"]:
                _literal(r.get("razon_continuidad"))
        elif sitio in ultima:
            operacion="volver"
            _exige(r.get("retoma")==ultima[sitio]["id"],k+": retorno sin ancla de continuidad")
            _literal(r.get("motivo_regreso"))
            _literal(r.get("cambio_comprobable"))
            anterior_sitio=ultima[sitio]["estado_out"]
            if r["estado_in"]!=anterior_sitio: _literal(r.get("elipsis"))
        else:
            operacion="cambiar"
        if operacion in ("cambiar","volver"): _literal(r.get("enlace"))
        if r.get("pausa_autorizada") is not None:
            _literal(r["pausa_autorizada"])
        else:
            _exige(r["estado_in"]!=r["estado_out"] or r.get("ciclo_comprobado") is True,
                   k+": acción sin consecuencia ni ciclo medido")
            _literal(r.get("control_local"))
            if "respuesta" in r:
                _literal(r["respuesta"])
            elif nivel in ("alto","máximo"):
                _literal(r.get("razon_gesto_unico"))
        resultados.append((k,operacion))
        ultima[sitio]=r
        anterior=r
    _exige(cursor==n,"Falta el final")
    return resultados


def comprobar_soporte_vg(politica,tomas,total):
    """Los fotogramas visibles se cuentan por unión de intervalos, no por capa."""
    _exige(_indice(total) and total>0,"Longitud incorrecta")
    _exige(politica.get("generar_imagenes") is True and politica.get("nano_visible") is True,
           "Inserción Nano Banana no autorizada")
    elementos=_unicos(tomas)
    _exige(elementos,"Falta el material solicitado")
    originales=set()
    tramos=[]
    for k,t in elementos.items():
        a,b=t["inicio"],t["fin"]
        _exige(_indice(a) and _indice(b) and a<b<=total,k+": ventana inválida")
        _literal(t.get("soporte"))
        _literal(t.get("funcion"))
        _literal(t.get("evidencia"))
        _exige(t.get("motor")=="Nano Banana",k+": motor distinto")
        h=_literal(t.get("sha256"))
        _exige(re.fullmatch("[0-9a-f]{64}",h),k+": huella inválida")
        originales.add(h)
        tramos.append((a,b))
    cubiertos=fin=0
    for a,b in sorted(tramos):
        cubiertos+=max(0,b-max(a,fin))
        fin=max(fin,b)
    for clave,num in (("imagenes_nano",len(originales)),("cuadros_nano",cubiertos)):
        if politica.get(clave) is not None:
            _exige(politica[clave]==num,clave+": cantidad distinta de la pedida")
    return dict(imagenes=len(originales),cuadros=cubiertos)


def auditar_texturas_vg(tomas,observadas,total):
    """Cada fila describe una superficie visible en un tramo continuo [inicio,fin)."""
    _exige(_indice(total) and total>0,"Duración inválida")
    plan=_unicos(tomas)
    visto=_unicos(observadas)
    _exige(plan and plan.keys()==visto.keys(),"Faltan superficies o sobran copias")
    conteo=0
    for k,t in plan.items():
        a,b=t["inicio"],t["fin"]
        _exige(_indice(a) and _indice(b) and a<b<=total,k+": intervalo inválido")
        limite=_tiempo(t["tolerancia_px"])
        _exige(0<=limite<=1,k+": tolerancia sin calibrar")
        identidad=tuple(_literal(t.get(c)) for c in ("material","pieza","espacio"))
        _exige(identidad[2] in ("local","uv","mundo","proyector"),k+": espacio desconocido")
        anclas=t.get("anclas")
        _exige(isinstance(anclas,list) and len(anclas)>=3 and len(set(anclas))==len(anclas),
               k+": usa tres anclas distintas como mínimo")
        for i in anclas: _literal(i)
        filas=visto[k]["cuadros"]
        _exige(len(filas)==b-a,k+": cobertura incompleta")
        for f,o in enumerate(filas,a):
            _exige(_indice(o["f"]) and o["f"]==f and o.get("defectos")==[],
                   k+": defecto o cuadro omitido en "+str(f))
            _exige(tuple(o.get(c) for c in ("material","pieza","espacio"))==identidad,
                   k+": sustitución de material o cambio de soporte")
            _literal(o.get("evidencia"))
            medidas=o["puntos"]
            _exige(set(medidas)==set(anclas),k+": faltan anclas")
            proyectadas=[]
            for v in medidas.values():
                # Proyección independiente esperada y centro observado en el render diagnóstico.
                _exige(len(v)==4,k+": faltan coordenadas")
                x,y,u,w=map(_tiempo,v)
                proyectadas.append((x,y))
                _exige((x-u)**2+(y-w)**2<=limite**2,k+": textura deslizante en "+str(f))
            _exige(len(set(proyectadas))==len(anclas),k+": anclas superpuestas")
            x0,y0=proyectadas[0]
            x1,y1=proyectadas[1]
            _exige(any((x-x0)*(y1-y0)!=(y-y0)*(x1-x0) for x,y in proyectadas[2:]),
                   k+": anclas colineales, cambiar región de prueba")
            conteo+=1
    return conteo


def revisar_vinetas_vg(plan,palabras,pts,observado,unidades,evidencias,mov,*,verificar_mov,
                       nivel="alto",origen=0,error_pts=0):
    """Cruza el desglose del relato con reloj, presencia en pantalla y controles MOV.
    Los datos se miden sobre la misma exportación. Esta función no interpreta píxeles.
    """
    fps,n,_,voz=_reloj(plan)
    _exige(nivel in ("bajo","medio","alto","máximo"),"Nivel de viñetas")
    palabras=list(palabras)
    filas=cierre_de_timing_vg(plan,palabras,pts,observado,origen=origen,error_pts=error_pts)
    tiempos={r["id"]:r["cuadro"] for r in filas}
    eventos=_unicos(plan["sync_events"])
    partes=_unicos(unidades)
    visto=_unicos(evidencias)
    _exige(partes and partes.keys()==visto.keys(),"Falta una viñeta o hay material sin idea")
    guion=_unicos(palabras)
    atribuidas=set()
    asignados=set()
    formas=set()
    principal=bytearray(n)
    referencias={}
    clases={"personaje","objeto","mecanismo","interfaz","comparacion","entorno","ruta",
            "seccion","dato","reaccion","revelacion","transformacion","prueba"}
    actividad=list(mov["actividad"])
    avances=list(mov["progresos"])
    rastros=mov["rastros"]
    controles=mov["plan_local"]
    pausas=list(mov.get("quietudes_autorizadas",[]))
    _exige(callable(verificar_mov) and rastros and controles,"Faltan mediciones de movimiento")
    for a,b,cita in pausas:
        _exige(_indice(a) and _indice(b) and a<b<=n,"Intervalo de pausa")
        _literal(cita)
        principal[a:b]=b"\x01"*(b-a)
    cambios=set()
    for f,r in avances:
        _exige(_indice(f) and f<n and r in rastros,"Avance sin rastro local")
        cambios.add((f,r))
    _exige(len(cambios)==len(avances),"Doble conteo de un avance")
    duenos={}
    hitos_dva=list(mov.get("hitos_dva",()))
    lectura_dva={h:(f,r) for h,f,_,_,_,_,r in hitos_dva}
    _exige(len(lectura_dva)==len(hitos_dva),"Hito DVA duplicado")
    for k,u in partes.items():
        v=visto[k]
        _literal(u.get("idea"))
        _literal(v.get("evidencia"))
        ids=u["palabras"]
        _exige(isinstance(ids,list) and (bool(ids)==voz), k+": palabras del guion")
        for w in ids:
            _exige(w in guion and w not in atribuidas,k+": palabra repetida o ajena")
            atribuidas.add(w)
        hitos=u["hitos"]
        _exige(isinstance(hitos,list) and hitos and len(hitos)==len(set(hitos)),k+": hitos de la idea")
        _exige(set(hitos)==set(v["aparece"]) and set(hitos)<=tiempos.keys(),
               k+": falta la primera lectura de la idea")
        _exige(u["clase"] in clases,k+": efecto sin representación gráfica")
        firma=tuple(_literal(u.get(s)) for s in ("grafico","verbo","receptor","antes","despues"))
        _exige(firma[3]!=firma[4],k+": no hay cambio de estado")
        _exige(firma==tuple(v.get(s) for s in ("grafico","verbo","receptor","antes","despues")),
               k+": el resultado observado no explica el encargo")
        if firma in formas:
            _literal(u.get("motivo_repeticion"))
            _literal(v.get("diferencia_visible"))
        formas.add(firma)
        intervalos=[]
        for a,b in v["presencia"]:
            _exige(_indice(a) and _indice(b) and a<b<=n,k+": visibilidad inválida")
            principal[a:b]=b"\x01"*(b-a)
            intervalos.append((a,b))
        _exige(intervalos,k+": plano vacío")
        _exige(isinstance(v["rastros"],list) and v["rastros"],k+": figura sin acción")
        for r in v["rastros"]:
            _exige(r in rastros and r not in duenos,k+": rastro ajeno o reutilizado")
            duenos[r]=k
        _exige(any(rastros[r][0]==firma[0] for r in v["rastros"]),
               k+": ningún rastro pertenece al gráfico principal")
        for h in hitos:
            _exige(h not in asignados,k+": hito duplicado")
            asignados.add(h)
            f,r=v["aparece"][h]
            _exige(h not in lectura_dva or lectura_dva[h]==(f,r),k+": rastro DVA distinto o a destiempo")
            _exige(_indice(f) and f==tiempos[h] and (f,r) in cambios and duenos.get(r)==k,
                   k+": acción local ausente o a destiempo")
            if voz: _exige(eventos[h]["palabra_id"] in ids,k+": palabra de otra viñeta")
            _exige(any(a<=f<b for a,b in intervalos),k+": hito invisible")
            if (f,r) in referencias:
                grupo=eventos[h].get("grupo")
                _exige(grupo and grupo==eventos[referencias[f,r]].get("grupo"),
                       k+": dos novedades comparten un gesto sin simultaneidad comprobada")
            referencias[f,r]=h
        if nivel in ("alto","máximo"):
            if len(v["rastros"])==1:
                _literal(u.get("motivo_gesto_unico"))
            else:
                _literal(v.get("enlace_visible"))
    _exige(atribuidas==guion.keys(),"Frase del monólogo sin representación")
    _exige(asignados==eventos.keys(),"Falta una idea del montaje")
    _exige(duenos.keys()==rastros.keys(),"Acción ajena al guion")
    if 0 in principal: raise ValueError("Cuadro sin viñeta en "+str(principal.index(0)))
    for a,b,r in actividad:
        _exige(r in duenos and _indice(a) and _indice(b) and a<b<=n,"Actividad sin viñeta")
        _exige(any(i<=a<b<=j for i,j in visto[duenos[r]]["presencia"]),
               r+": movimiento contabilizado fuera de pantalla")
    res=verificar_mov(fps,n,actividad,avances,pausas,rastros=rastros,
                      hitos_dva=hitos_dva,plan_local=controles)
    _exige(res["estado"]=="PASS","Actividad insuficiente o sin prueba "+str(res.get("fallos",[])))
    return dict(unidades=len(partes),hitos=len(asignados),palabras=len(atribuidas),
                representaciones_distintas=len(formas),avances=len(cambios),cuadros=n)
