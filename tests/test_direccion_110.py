"""Regresión del montaje, los permisos y la lectura de VIDGEMSKILL 1.1.0."""
from copy import deepcopy
from fractions import Fraction as F
from hashlib import sha256
from math import ceil
from pathlib import Path
from tempfile import TemporaryDirectory
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
sys.path.insert(0, str(ASSETS))
from abrir import abrir_vg
from montaje import (auditar_vg, cierre_de_timing_vg, continuidad_de_planos_vg,
                     plan_medios_vg, comprobar_soporte_vg, fuentes_rig_vg, auditar_texturas_vg)


class Direccion(unittest.TestCase):
    def test_repertorio_y_ordenes(self):
        vista = (ROOT / "VIDGEMSKILL.md").read_text(encoding="utf-8")
        acciones = re.findall(r"^\| (AC\d\d) · ([^|]+)\|", vista, re.M)
        self.assertEqual([a for a, _ in acciones], [f"AC{i:02}" for i in range(1, 97)])
        self.assertTrue(all(re.search(r"\bR\d\d\b", v) for _, v in acciones))
        self.assertEqual(set(re.findall(r"\bR\d\d\b", str(acciones))), {f"R{i:02}" for i in range(1, 65)})
        self.assertEqual(re.findall(r"^\| (\d+c) \|", vista, re.M),
                         "9c 10c 11c 12c 13c 14c 16c 20c 22c 23c 24c 27c 31c 32c".split())
        anti = vista.split("## Cuadro anti-IA y humanización\n", 1)[1].split("\n## ", 1)[0]
        self.assertEqual(len(re.findall(r"^\| \d\d · ", anti, re.M)), 24)
        self.assertIn("orquestador profesional", vista[:1200])
        self.assertIn("El timing manda", vista[:2500])
        self.assertNotIn("Nunca generes imágenes.", vista)

    def test_limite_del_original_y_sello(self):
        original = (ROOT / "VIDGEMSKILL.md").read_bytes()
        cuerpo = original[:original.rindex(b"<!-- VG_FIN_SKILL ")]
        with TemporaryDirectory() as d:
            archivo = Path(d) / "VIDGEMSKILL.md"
            for n in (9_999_999, 10_000_000, 10_000_001):
                extra = n-len(original)
                previo = cuerpo + b"\n"*extra
                sello = b"<!-- VG_FIN_SKILL 1.1.3 SHA256 " + sha256(previo).hexdigest().encode() + b" -->\n"
                archivo.write_bytes(previo+sello)
                self.assertEqual(archivo.stat().st_size, n)
                if n <= 10_000_000:
                    self.assertEqual(abrir_vg(archivo)[2]["bytes"], n)
                else:
                    with self.assertRaisesRegex(ValueError, "Tamaño"):
                        abrir_vg(archivo)
            archivo.write_bytes(original[:-100] + b"x" + original[-99:])
            with self.assertRaisesRegex(ValueError, "Sello"):
                abrir_vg(archivo)

    def test_niveles_sin_cambiar_fuerza(self):
        self.assertEqual(plan_medios_vg({})["nivel_animacion"], "alto")
        for nivel in ["bajo", "medio", "alto", "máximo", "MAXIMO"]:
            r = plan_medios_vg(dict(nivel_animacion=nivel, actuacion="contenida"))
            self.assertEqual(r["nivel_animacion"], nivel.lower().replace("maximo", "máximo"))
            self.assertEqual(r["actuacion"], "contenida")
        for valor in ("3D", "", 100, False):
            with self.assertRaises(ValueError):
                plan_medios_vg(dict(nivel_animacion=valor))

    def test_permisos_y_continuacion(self):
        for red, ya, resultado in [
            ("comprobar",False,"comprobar"), ("requiere_permiso",False,"solicitar"),
            ("requiere_permiso",True,"pendiente"), ("disponible",True,"obligatoria"),
            ("parcial",False,"obligatoria"), ("denegada",True,"local"),
            ("sin_acceso",False,"local")
        ]:
            for veto in (None, "solo_adjuntos", "sin_internet", "sin_referencias"):
                r = plan_medios_vg(dict(red=red,permiso_ya_pedido=ya,**({veto:True} if veto else {})))
                self.assertEqual(r["busqueda"], "omitir" if veto else resultado)
                self.assertIs(r["preguntar_por_red"], not veto and resultado == "solicitar")
                self.assertIs(r["descargar_estudio"], not veto and resultado == "obligatoria")
                self.assertEqual(r["originales_en_escena"], [])
                self.assertFalse(r["generar_imagenes"] or r["nano_visible"])
        with self.assertRaises(ValueError):
            plan_medios_vg(dict(permiso_ya_pedido="false"))

    def test_documento_con_alcance(self):
        for cita in ["Muestra la foto real del levantamiento", "Incluye en pantalla la foto original",
                     "Show the actual photo on screen", "Mostre a foto original", "Покажи фото на экране"]:
            r = plan_medios_vg(dict(mezcla_explicita=True, orden_mezcla=cita))
            self.assertEqual(r["referencias"], "mezcla_acotada")
            self.assertFalse(r["generar_imagenes"])
        for cita in ["No muestres la foto real", "Usa mi foto real solo como referencia",
                     "Busca la imagen real como referencia", "Muestra la imagen del ejemplo en pantalla"]:
            with self.assertRaises(ValueError):
                plan_medios_vg(dict(mezcla_explicita=True, orden_mezcla=cita))

    def test_cine_y_estudio(self):
        orden = dict(nano_explicito=True,orden_nano="Crea diez imágenes con Nano Banana")
        base = plan_medios_vg(orden)
        self.assertTrue(base["generar_imagenes"])
        self.assertFalse(base["nano_visible"])
        muestra = dict(orden,nano_visible=True,orden_visible="Ponlas en la pantalla del cine")
        for cierre in ("sin_inserciones", "sin_generacion", "solo_adjuntos"):
            self.assertFalse(plan_medios_vg({**muestra,cierre:True})["nano_visible"])
        for cita in ("No uses Nano Banana", "Video sobre Nano Banana", "Haz un vídeo sobre Nano Banana",
                     "Él dice «usa Nano Banana»", "Nano Banana", "Recrea la escena"):
            with self.assertRaises(ValueError):
                plan_medios_vg(dict(orden,orden_nano=cita))
        with self.assertRaises(ValueError):
            plan_medios_vg(dict(muestra,orden_visible="Solo como referencia"))
        with self.assertRaises(ValueError):
            plan_medios_vg(dict(nano_visible=True))
        clips = [dict(id=str(i),inicio=10+i,fin=11+i,soporte="pantalla A",funcion=str(i),
                      evidencia="cuadro"+str(i),motor="Nano Banana",sha256=sha256(bytes([i])).hexdigest())
                 for i in range(10)]
        p = plan_medios_vg(dict(muestra,imagenes_nano=10,cuadros_nano=10))
        self.assertEqual(comprobar_soporte_vg(p,clips,25),dict(imagenes=10,cuadros=10))
        clips[0]["fin"]=15
        self.assertEqual(comprobar_soporte_vg(p,clips,25)["cuadros"],10)
        with self.assertRaises(ValueError):
            comprobar_soporte_vg(p,clips[:-1],25)
        with self.assertRaises(ValueError):
            comprobar_soporte_vg(base,clips,25)
        clips[-1]["sha256"]=clips[0]["sha256"]
        with self.assertRaises(ValueError):
            comprobar_soporte_vg(p,clips,25)

    def test_procedencia_y_revocacion(self):
        orden = dict(nano_explicito=True,orden_nano="Genera con Nano Banana una escena",
                     nano_visible=True,orden_visible="Muéstrala en el cine")
        g = [dict(id="r",clase="pieza",usa=[],control="respaldo",origen="rig"),
             dict(id="e",clase="nano",motor="Nano Banana",usa=[],origen="cine.png",region="pantalla"),
             dict(id="salida",clase="composicion",usa=["r","e"],origen="escena")]
        permiso = dict(id="e",motor="Nano Banana",region="pantalla",inicio=10,fin=20,
                       origen="cine.png",licencia="autorizada",cita=orden["orden_nano"],
                       cita_visible=orden["orden_visible"])
        def validar(plan, inicio=10,fin=20, p=permiso):
            return fuentes_rig_vg(g,"salida",(inicio,fin),["r"],[p],politica=plan)
        plan=plan_medios_vg(orden)
        self.assertEqual(validar(plan),["e","r","salida"])
        for par in [(9,20),(10,21)]:
            with self.assertRaises(ValueError):
                validar(plan,*par)
        with self.assertRaises(ValueError):
            validar(plan_medios_vg({}))
        with self.assertRaises(ValueError):
            validar(plan,p=dict(permiso,region="todo"))
        g[1]["clase"]="estudio"
        with self.assertRaises(ValueError):
            validar(plan)

    def test_variantes_locales_y_permisos_externos(self):
        for bajo,medio,alto,maximo in [
            ("BAJO","Medio","Alto","MÁXIMO"),("low","medium","high","maximum"),
            ("baixo","médio","alto","máximo"),("низкий","средний","высокий","максимальный")]:
            self.assertEqual([plan_medios_vg(dict(nivel_animacion=n))["nivel_animacion"]
                              for n in [bajo,medio,alto,maximo]],["bajo","medio","alto","máximo"])
        orden=dict(nano_explicito=True,orden_nano="Crea imágenes con Nano Banana",
                   nano_visible=True,orden_visible="Muéstralas en el cine")
        for red in ("denegada","sin_acceso","requiere_permiso"):
            self.assertFalse(plan_medios_vg(dict(orden,red=red))["generar_imagenes"])
        self.assertFalse(plan_medios_vg(dict(orden,sin_internet=True))["nano_visible"])
        self.assertTrue(plan_medios_vg(dict(orden,red="disponible"))["nano_visible"])
        self.assertTrue(plan_medios_vg(dict(orden,sin_internet=True,nano_usa_red=False))["nano_visible"])
        for orden_visible in ("Una pantalla", "No la muestres", "El personaje dice «ponla»", "Cine"):
            with self.assertRaises(ValueError):
                plan_medios_vg(dict(orden,orden_visible=orden_visible))

    def test_cambio_regreso_y_pausa(self):
        planos=[dict(id=str(f),inicio=f,fin=f+60) for f in range(0,180,60)]
        p=dict(meta=dict(fps=60,total_frames=180),planos=planos)
        def fila(i,ambiente,desde,hasta):
            return dict(id=str(i),ambiente=ambiente,encuadre="perfil",foco="mano",verbo="abrir",
                        estado_in=desde,estado_out=hasta,evidencia="mp4",control_local="asa",
                        respuesta="se separa",enlace="corte por eje")
        partitura=[fila(0,"tienda","cerrada","abierta"),fila(60,"interior","frío","vacío"),
                   fila(120,"salida","mira","parte")]
        self.assertEqual([s[1] for s in continuidad_de_planos_vg(p,partitura)],["abrir","cambiar","cambiar"])
        partitura[-1]=fila(120,"tienda","abierta","cerrada")
        with self.assertRaises(ValueError):
            continuidad_de_planos_vg(p,partitura)
        partitura[-1].update(retoma="0",motivo_regreso="verificar la junta",cambio_comprobable="se sella")
        self.assertEqual(continuidad_de_planos_vg(p,partitura)[2],("120","volver"))
        for campo,valor in [("estado_in","apagada"),("respuesta"," "),("motivo_regreso",""),
                            ("retoma","60"),("control_local",""),("estado_out","abierta")]:
            mod=deepcopy(partitura)
            mod[-1][campo]=valor
            with self.assertRaises(ValueError):
                continuidad_de_planos_vg(p,mod,nivel="máximo")
        partitura[2].update(estado_out="abierta",pausa_autorizada="la voz pide congelar la toma")
        self.assertEqual(len(continuidad_de_planos_vg(p,partitura)),3)
        planos[-1]["fin"]=179
        with self.assertRaises(ValueError):
            continuidad_de_planos_vg(p,partitura)


def reloj(fps, instantes, origen=F(0), voz=True):
    total=3*fps
    m=dict(meta=dict(total_frames=total,fps=fps,con_voz=voz),
           planos=[dict(id="plano",inicio=0,fin=total)],sync_events=[])
    palabras=[]
    lecturas=[]
    for i,t in enumerate(instantes):
        e=dict(id=str(i),clave="pieza."+str(i),plano_id="plano",frase_id="F",fin=total,
               segundo_maestro=t,prueba_visible="apoyo",senal="llegada")
        l=dict(id=str(i),primera_lectura=ceil(t*fps),anterior_limpio=True,evidencia_visual="mp4",
               clave=e["clave"])
        if voz:
            e.update(palabra="ahora",palabra_id="p"+str(i))
            palabras.append(dict(id=e["palabra_id"],frase_id="F",palabra="ahora",
                                 inicio=t,fin=min(F(total,fps),t+F(1,200))))
            l.update(palabra_id=e["palabra_id"],audio_pts=t+origen,evidencia_audio="pista")
        m["sync_events"].append(e)
        lecturas.append(l)
    return m,palabras,[origen+F(j,fps) for j in range(total)],lecturas


class Sincronia(unittest.TestCase):
    def test_primero_valido_y_extremos(self):
        for fps in (30,45,60):
            for voz in (True,False):
                origen=F(12,7)
                t=[F(0),F("1.205"),F(3*fps-1,fps)]
                plan,w,pts,obs=reloj(fps,t,origen,voz)
                verificar=lambda: cierre_de_timing_vg(plan,w,pts,obs,origen=origen)
                self.assertEqual([x["cuadro"] for x in verificar()],[0,ceil(t[1]*fps),3*fps-1])
                obs[1]["primera_lectura"]+=1
                self.assertTrue(auditar_vg(plan,w,pts,obs,origen=origen)[1]["revisar"])
                with self.assertRaisesRegex(ValueError,"primer PTS"):
                    verificar()
                obs[1]["primera_lectura"]-=2
                with self.assertRaises(ValueError):
                    verificar()
                obs[1]["primera_lectura"]+=1
                obs[-1]["anterior_limpio"]=False
                with self.assertRaises(ValueError):
                    verificar()

    def test_audio_final_y_deriva(self):
        p,w,pts,o=reloj(60,[F("1.205")])
        for instante,indice in [("1.210",73),("1.218",74)]:
            o[0].update(audio_pts=instante,primera_lectura=indice)
            self.assertEqual(cierre_de_timing_vg(p,w,pts,o)[0]["ideal"],indice)
        o[0].update(audio_pts="1.224")
        with self.assertRaisesRegex(ValueError,"realinear"):
            cierre_de_timing_vg(p,w,pts,o)
        o[0].update(audio_pts="1.218")
        pts[-1]+=F(1,600)
        with self.assertRaisesRegex(ValueError,"discontinuo"):
            cierre_de_timing_vg(p,w,pts,o)

    def test_contactos_y_dependencias(self):
        p,w,pts,o=reloj(60,[F("1.205"),F("1.205"),F("1.251")],voz=False)
        a,b,c=p["sync_events"]
        a["grupo"]=b["grupo"]="junta"
        c["predecesor"]="1"
        self.assertEqual(len(cierre_de_timing_vg(p,w,pts,o)),3)
        c["grupo"]="junta"
        with self.assertRaisesRegex(ValueError,"simultáneo"):
            cierre_de_timing_vg(p,w,pts,o)
        del c["grupo"]
        a["predecesor"]="2"
        with self.assertRaisesRegex(ValueError,"causa"):
            cierre_de_timing_vg(p,w,pts,o)

    def test_ajuste_de_una_textura(self):
        t=dict(id="letrero",inicio=0,fin=90,pieza="hoja",material="letras",
               espacio="uv",anclas=["A","B","C"],tolerancia_px=F(1,2))
        def muestra(i):
            return dict(f=i,defectos=[],evidencia="pasada UV",pieza=t["pieza"],
                        material=t["material"],espacio=t["espacio"],
                        puntos={"A":[i,0,i,0],"B":[i+5,0,i+5,0],"C":[i,6,i+0.3,6.4]})
        filas=[muestra(i) for i in range(90)]
        probar=lambda:auditar_texturas_vg([t],[dict(id=t["id"],cuadros=filas)],90)
        self.assertEqual(probar(),90)
        for i in (0,1,45,88,89):
            for cambio in [dict(defectos=["halo"]),dict(material="error"),dict(espacio="mundo"),
                           dict(f=i+1),dict(evidencia="")]:
                filas[i].update(cambio)
                with self.assertRaises(ValueError):
                    probar()
                filas[i]=muestra(i)
            for fuera in ([i,6,i+.301,6.4],[i+1,0,i+1,0],[i,0,i,0]):
                filas[i]["puntos"]["C"]=fuera
                with self.assertRaises(ValueError):
                    probar()
                filas[i]=muestra(i)
        filas.pop()
        with self.assertRaises(ValueError):
            probar()


if __name__ == "__main__":
    unittest.main()
