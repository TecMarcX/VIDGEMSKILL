"""Dos lecturas simuladas de fichas normalizadas, más regresiones de los controles del MD.

Los PTS de este módulo son sintéticos. La prueba sobre un MP4 real va en test_export.py.
"""
import ast
from copy import deepcopy
from fractions import Fraction
from math import ceil
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "assets"))
from montaje import (auditar_vg, fuentes_rig_vg, plan_medios_vg, primer_cierre_vg,
                     ventanas_vg)

TEXTO = (ROOT / "assets/LECTURA.txt").read_text(encoding="utf-8")
FUNCIONES = {
    "ruta_produccion_vg", "primer_cuadro_permitido", "verifica_frase",
    "verifica_timing_inmediato", "verifica_enlaces_rig", "barre_enlaces_vg",
    "verifica_iconos", "verifica_movimiento_grafico", "cruza_mov_dva",
    "verifica_composicion", "fps_fijos", "verifica_guion_3d", "verifica_ancla",
    "cuadro_global", "verifica_timing_final_pts", "verifica_dva",
}
vistas = set()
for bloque in re.findall(r"^```python\n(.*?)^```$", TEXTO, re.M | re.S):
    for nodo in ast.parse(bloque).body:
        if isinstance(nodo, ast.FunctionDef) and nodo.name in FUNCIONES:
            if nodo.name in vistas:
                raise ValueError("Definición ambigua de " + nodo.name)
            vistas.add(nodo.name)
            exec(compile(ast.Module(body=[nodo], type_ignores=[]), nodo.name, "exec"))
if vistas != FUNCIONES:
    raise ValueError(FUNCIONES - vistas)

F = Fraction
TEMA = "Un vídeo sobre qué carajo es GitHub"
TONO = "Chill, lisuriento y cuestionador"
GITHUB = [
    ("rama", "dos punteros conservan el mismo commit"),
    ("commit", "avanza la rama de trabajo y la base permanece"),
    ("propuesta", "se abre la comparación de cambios sin integrar"),
    ("revisión", "la revisión apunta al cambio y la base no avanza"),
    ("integrar", "la base incorpora el cambio y se ve el resultado"),
]
VUELO = [
    ("sube", "los rotores elevan la nave y se separa la sombra del tren"),
    ("mantiene", "los rotores siguen actuando durante el vuelo estacionario"),
    ("aterriza", "vuelve el tren al suelo y la sombra se reúne con las patas"),
]


def final(clave, t, **cambios):
    t = F(t)
    registro = dict(id=clave, evidencia="Medición sintética " + clave,
                    voz=t-F(7, 20), accion=t-F(1, 4), resultado=t,
                    pausa=0, efecto=0)
    return {**registro, **cambios}


def linea(ruta, cierre, acciones):
    """Reconstruir el reloj y las ocurrencias a partir de la segunda lectura."""
    fps, n = ruta["fps"], cierre["total_frames"]
    pts = [F(i, fps) for i in range(n)]
    eventos, palabras, observaciones = [], [], []
    for i, (verbo, consecuencia) in enumerate(acciones):
        f = (i*n)//len(acciones) + fps if i+1 < len(acciones) else n-fps
        # La voz de prueba cae entre cuadros. La salida siempre es exclusiva.
        m, a = F(4*f-3, 4*fps), F(4*f-1, 4*fps)
        k = str(i)
        palabras.append(dict(id=k, palabra=verbo, frase_id=k, inicio=m, fin=m+F(2, 5)))
        eventos.append(dict(id=k, plano_id="demo", frase_id=k, palabra_id=k, palabra=verbo,
                            segundo_maestro=m, clave=verbo, prueba_visible=consecuencia,
                            fin=n if i+1 == len(acciones) else (i+1)*n//len(acciones)))
        observaciones.append(dict(id=k, palabra_id=k, clave=verbo, primera_lectura=f,
                                  anterior_limpio=True, audio_pts=a,
                                  evidencia_visual="simulación " + consecuencia,
                                  evidencia_audio="ancla sintética " + k))
    plan = dict(meta=dict(fps=fps, total_frames=n, tecnica=ruta["tecnica"], cierre=cierre),
                planos=[dict(id="demo", inicio=0, fin=n, tecnica=ruta["tecnica"])],
                sync_events=eventos)
    return plan, palabras, pts, observaciones


class LecturasSimuladas(unittest.TestCase):
    def test_primer_cierre_y_relectura_completa(self):
        # Helium simulado interpreta los campos. Neon simulado comprueba los PTS.
        for tema, tono, acciones, tecnica, fps, casos in [
            (TEMA, TONO, GITHUB, None, 60, [(60, 60), (60, 63), (90, 90), (90, 91),
                                           (90, 100), (90, 110), (90, 112)]),
            ("¿Cómo voló Ingenuity en Marte?", "Curioso y preciso", VUELO, "MID", 45,
             [(60, 60), (90, 91)]),
        ]:
            for minimo, fin in casos:
                with self.subTest(tema=tema, minimo=minimo, fin=fin):
                    ficha = dict(tema=tema, tono=tono, marca="TecMarcX", minimo_s=minimo,
                                 volumen=tecnica, red="disponible", sin_sculta=tecnica == "MID")
                    r = ruta_produccion_vg(ficha)
                    self.assertEqual((r["marca"], r["tono"], r["fps"], r["tecnica"]),
                                     ("TecMarcX", tono, fps, tecnica or "2.5D"))
                    self.assertEqual((r["objetivo_s"], r["maximo_s"]), (minimo, None))
                    self.assertEqual(r["actuacion"], "exagerada")
                    self.assertFalse(r["preguntas"] or r["generar_imagenes"])
                    self.assertNotIn("sculta", r["motores"])
                    corto = final("antes", minimo-F(1, fps))
                    sin_resultado = dict(id="pendiente", evidencia="gesto en curso",
                                         falta=acciones[-1][1])
                    with self.assertRaises(ValueError):
                        primer_cierre_vg(r, [corto, sin_resultado])
                    opciones = [final("sobrante", fin+4), corto, sin_resultado, final("cierre", fin)]
                    c = primer_cierre_vg(r, opciones)
                    self.assertEqual(c, primer_cierre_vg(r, reversed(opciones)))
                    self.assertEqual((c["id"], c["ultimo"], c["total_frames"]),
                                     ("cierre", fps*fin-1, fps*fin))
                    plan, palabras, pts, obs = linea(r, c, acciones)
                    ids = [o["primera_lectura"] for o in obs]
                    self.assertEqual([f["ideal"] for f in ventanas_vg(plan, palabras)], ids)
                    self.assertEqual([f["cuadro"] for f in auditar_vg(plan, palabras, pts, obs)], ids)
                    for indice in (0, len(pts)//2, len(pts)-1):
                        copia = pts.copy()
                        copia[indice] += F(1, fps)
                        with self.assertRaisesRegex(ValueError, "PTS"):
                            auditar_vg(plan, palabras, copia, obs)
                    for paso in (-1, 2):
                        erroneo = deepcopy(obs)
                        erroneo[-1]["primera_lectura"] += paso
                        with self.assertRaises(ValueError):
                            auditar_vg(plan, palabras, pts, erroneo)
                    for campo in ("total_frames", "ultimo", "fin_s", "duracion_s", "fps"):
                        roto = deepcopy(plan)
                        roto["meta"]["cierre"][campo] = 1
                        with self.assertRaisesRegex(ValueError, "Cierre"):
                            ventanas_vg(roto, palabras)

    def test_cierre_no_suma_silencios_ni_apura_una_pausa(self):
        for fps in (30, 45, 60):
            r = dict(fps=fps, minimo_s=90)
            for parte in ("accion", "resultado", "pausa", "efecto", "voz"):
                fin = F(91001, 1000)
                t = fin-F(7, 20) if parte == "voz" else fin
                c = primer_cierre_vg(r, [final("a", 90, **{parte: t})])
                self.assertEqual((F(c["fin_s"]), c["total_frames"]), (fin, fps*91+1))
            # El redondeo a CFR no convierte una idea que acabó antes de N en un cierre suficiente.
            with self.assertRaises(ValueError):
                primer_cierre_vg(r, [final("x", 90-F(1, 3*fps))])
            with self.assertRaises(ValueError):
                primer_cierre_vg(r, [final("x", 90, accion=None)])
            sin_voz = final("mudo", 90, voz=None)
            self.assertEqual(primer_cierre_vg(r, [sin_voz], con_voz=False)["total_frames"], fps*90)
            with self.assertRaises(ValueError):
                primer_cierre_vg(r, [sin_voz])
            with self.assertRaises(ValueError):
                primer_cierre_vg(r, [final("x", 90)], con_voz=False)

    def test_ventanas_de_accion_en_todo_el_reloj_simulado(self):
        """Señales de laboratorio. El patrón de muestreo no es una cuota de acciones del guion."""
        from itertools import cycle
        from random import Random
        tramos = [
            ("git", "puntero", "nace la rama", "entrada"),
            ("editor", "línea", "se edita en la copia", "transformacion"),
            ("git", "puntero", "se confirma el cambio", "accion_local"),
            ("solicitud", "diferencia", "se revisan los cambios", "comparacion"),
            ("git", "base", "se integra la propuesta", "resultado"),
        ]
        vuelo = [
            ("nave", "rotor", "sube de régimen", "accion_local"),
            ("terreno", "sombra", "se separa del tren", "respuesta"),
            ("nave", "rotor", "mantiene la sustentación", "accion_local"),
            ("nave", "patas", "asiento", "contacto"),
        ]
        for fps, segundos, fases in [(60,60,tramos), (60,90,tramos), (45,91,vuelo)]:
            n = fps*segundos
            generador = Random(n)
            secuencia = cycle(fases)
            plan, medidas, observados, progresos, actividad = {}, {}, [], [], []
            a = 0
            while a < n:
                # Cada rastro imita una posición local ya estabilizada respecto de la cámara.
                b = min(n, a + generador.randint(fps//2, fps-3))
                if n-b < 3:
                    b = n
                objeto, pieza, fase, clase = next(secuencia)
                k, f = "medida-" + str(a), (a+b)//2
                plan[k] = (a,b,objeto,pieza,fase,clase)
                serie = {j:100*((j-a)/(b-a-1))**2 for j in range(a,b)}
                medidas[k] = (objeto,pieza,fase,clase,serie,.1)
                actividad.append((a,b,k))
                progresos.append((f,k))
                observados.append((str(a),f,objeto,pieza,fase,clase,k))
                a = b
            registro = {h[0]:h[2:6] for h in observados}
            control = verifica_dva(fps,n,[(0,n)],registro,observados,{h[0] for h in fases})
            self.assertEqual(control["hitos_observados"], len(observados))
            def medir():
                return verifica_movimiento_grafico(fps,n,actividad,progresos,rastros=medidas,
                                                  hitos_dva=observados,plan_local=plan)
            self.assertEqual(medir()["estado"], "PASS")
            for i in [0, len(actividad)//2, -1]:
                x, y, clave = actividad[i]
                valores = medidas[clave][-2]
                activo = valores.copy()
                valores.update({j:7 for j in range(x,y)})
                with self.assertRaisesRegex(ValueError, "movimiento sin resolver"):
                    medir()
                valores.update(activo)
            self.assertEqual(medir()["estado"], "PASS")


    def test_exacta_intervalo_y_tope(self):
        for minimo, maximo, duraciones, esperado in [
            (90, 90, [89, 90, 91], 90), (80, 90, [79, 88, 89, 91], 88),
            (None, 10, [9, 11], 9), (None, 10, [F(10001, 1000)], None),
            (90, 90, [F(90001, 1000)], None), (F(2701, 30), F(2701, 30), [F(2701, 30)], None),
        ]:
            r = dict(fps=45, minimo_s=minimo, maximo_s=maximo)
            opciones = [final(str(i), t) for i, t in enumerate(duraciones)]
            if esperado is None:
                with self.assertRaises(ValueError):
                    primer_cierre_vg(r, opciones)
            else:
                self.assertEqual(F(primer_cierre_vg(r, opciones)["duracion_s"]), esperado)

    def test_tecnica_real_y_plan_mixto(self):
        for tec, fps in [("2D", 30), ("2.5D", 60), ("MID", 45), ("3D", 45)]:
            r = ruta_produccion_vg(dict(tema=TEMA, marca="sin marca", volumen=tec, minimo_s=60))
            c = primer_cierre_vg(r, [final("a", 60)])
            p, tokens, _, _ = linea(r, c, GITHUB)
            self.assertEqual(len(ventanas_vg(p, tokens)), len(GITHUB))
            p["meta"].pop("cierre")
            p["meta"]["fps"] = 60 if fps != 60 else 45
            with self.assertRaisesRegex(ValueError, "Reloj"):
                ventanas_vg(p, tokens)
        self.assertEqual(fps_fijos([{"tecnica": t} for t in ("2D", "2.5D", "2D+3D")]), 45)
        g = dict(id="b", inicio=0, fin=120, sujeto="prensa", accion="aprieta", tecnica="3D",
                 resultado="goma comprimida", segundo="1.205")
        v = dict(g, hito=55, prueba=[49, 55, 61])
        self.assertEqual(verifica_guion_3d([g], [v], [], 45, 120), 1)
        with self.assertRaises(ValueError):
            verifica_guion_3d([g], [dict(v, tecnica="2D")], [], 45, 120)
        p = dict(id="a", inicio=0, fin=120, lectura=[1, 119], escala="detalle", tecnica="2D",
                 foco="mordaza", apoyos=["goma"], respuesta="compresión",
                 enfasis={"h": ["palabra", "presión", "1.205"]})
        v = dict(p, incidencias=[], enfasis={"h": ["palabra", "presión", 64, 73, 89, 90]})
        with self.assertRaisesRegex(ValueError, "30 fps"):
            verifica_composicion([p], [v], 60, 120)



class Evidencia(unittest.TestCase):
    def test_lupa_primera_lectura_en_vez_de_cruce_geometrico(self):
        def verifica(maestro, oido, f, **opciones):
            return verifica_timing_inmediato({"mira": {}}, {"mira": maestro},
                                             {"mira": oido}, {"mira": f}, 45, 216, **opciones)
        # Mismas unidades que las anclas medidas en la prueba local de Vera.
        m, a = F(14063, 9600), F(70123, 48000)
        self.assertEqual(primer_cuadro_permitido(m, a, 45), 66)
        self.assertEqual(verifica(m, a, 66)[1], [])
        self.assertEqual(verifica(m, a, 67, estricto=False)[1], ["mira"])
        with self.assertRaisesRegex(ValueError, "retraso"):
            verifica(m, a, 67)
        for x, y, f in [(F("64.58")/45, F("64.58")/45, 67), (m, a, 65), (m, a, 68)]:
            with self.assertRaises(ValueError):
                verifica(x, y, f)
        with self.assertRaises(ValueError):
            primer_cuadro_permitido("1.205", "1.237", 60)

    def test_frase_no_invade_otra_ni_anticipa_el_verbo(self):
        for m, a, v in [(10, 10, 9), (59, 59, 60), (45, 46, 45), (22, 22, 22.5)]:
            with self.subTest(m=m, a=a, v=v), self.assertRaises(ValueError):
                verifica_frase(10, 60, 60, ["x"], ["x"], {"x": (m, a, v, None)})
        verifica_frase(10, 60, 60, ["x"], ["x"], {"x": (44, 45, 46, None)})

    def test_contacto_secuencial_en_dos_y_tres_dimensiones(self):
        n = 180
        for dimension in (2, 3):
            def medidas():
                for i in range(n):
                    p = (i/10, 1, 2)[:dimension]
                    pares = {"asa": [p, p]}
                    if 57 <= i < 150:
                        pares["pinza"] = [p, (p[0]+.3, *p[1:])]
                    yield i, pares
            tramos = [(0, 93, "asa"), (93, n, "asa"), (57, 150, "pinza")]
            self.assertEqual(barre_enlaces_vg(n, tramos, medidas(), 1), n)
            for i in (0, 1, 57, 89, 93, 149, 150, n-2, n-1):
                for caso in ("hueco", "desprende", "acorta", "oculta", "sobrante", "nan"):
                    m = list(medidas())
                    k, d = m[i]
                    if caso == "hueco":
                        m.pop(i)
                    elif caso == "desprende":
                        d["asa"][1] = (50, 1, 2)[:dimension]
                    elif caso == "acorta":
                        m = m[:i]
                    elif caso == "oculta":
                        del d["asa"]
                    elif caso == "sobrante":
                        d["ajeno"] = d["asa"]
                    else:
                        d["asa"][0] = (float("nan"), 1, 2)[:dimension]
                    with self.subTest(f=i, caso=caso), self.assertRaises(ValueError):
                        barre_enlaces_vg(n, tramos, iter(m), 1)
            with self.assertRaises(ValueError):
                barre_enlaces_vg(n, tramos+[(15, 25, "asa")], medidas(), 1)

    def test_movimiento_de_la_pieza_indicada(self):
        fase = ("prensa", "mordaza", "carga", "accion_local")
        k = "presión"
        def comprobar(datos, parte=fase, exc=(), plan=None):
            return verifica_movimiento_grafico(
                60, 120, [(0, 120, k)], [(5, k), (65, k)], exc,
                rastros={k: (*parte, datos, .1)}, plan_local={k: (0, 120, *fase)} if plan is None else plan)
        serie = {i: i for i in range(120)}
        self.assertEqual(comprobar(serie)["estado"], "PASS")
        parcial = verifica_movimiento_grafico(60, 120, [(0, 120, k)], [(5, k), (65, k)],
                                              rastros={k: (*fase, serie, .1)})
        self.assertEqual((parcial["numerico"], parcial["estado"]), ("PASS", "PENDIENTE"))
        for datos in ({i: i//23 for i in serie}, {i: 0 for i in serie}, {**serie, 40: None},
                      {i: i for i in range(119)}, {**serie, 65: 65, 64: 65, 66: 65}):
            with self.assertRaises(ValueError):
                comprobar(datos)
        for otro in ("zoom", "partículas", "letras"):
            with self.assertRaises(ValueError):
                comprobar(serie, ("prensa", otro, *fase[2:]))
        with self.assertRaises(ValueError):
            comprobar(serie, exc=[(30, 65, "Pausa del usuario")])
        with self.assertRaises(ValueError):
            comprobar(serie, plan={})

    def test_una_cita_no_concede_licencia(self):
        nodos = [dict(id="s", clase="composicion", origen="escena", usa=["rig", "fondo"]),
                 dict(id="rig", clase="pieza", origen="motor", control="eje", usa=[]),
                 dict(id="fondo", clase="original", region="riel", origen="foto", usa=[])]
        def verificar(cita):
            permiso = dict(id="fondo", origen="foto", inicio=60, fin=90,
                           region="riel", cita=cita, licencia="propia")
            return fuentes_rig_vg(nodos, "s", (60, 90), ["rig"], [permiso])
        for texto in ["Por favor nunca combines mi foto con la animación",
                      "El actor dice “combina la foto con animación”",
                      "Solo toma la foto como referencia", "Quiero que no mezcles la foto con la animación",
                      "Just study my photo", "No mezcles esta foto", "Não misture a foto",
                      "Никогда не добавляй фото", "Hola", "Anima esta foto",
                      "La foto sirve de referencia para la animación", "Una animación explicativa",
                      "Estudia mi foto para la animación", "Haz la animación según la foto"]:
            with self.subTest(texto=texto):
                with self.assertRaises(ValueError):
                    plan_medios_vg(dict(mezcla_explicita=True, orden_mezcla=texto))
                with self.assertRaises(ValueError):
                    verificar(texto)
        for texto in ["Combina mi foto con el rig", "Usa mi foto de referencia y anima encima",
                      "Overlay animation on my photo", "Misture a foto com a animação",
                      "Наложи анимацию на моё фото"]:
            self.assertIn("fondo", verificar(texto))
            self.assertEqual(plan_medios_vg(dict(orden_mezcla=texto))["referencias"], "estudio")

    def test_logo_del_soporte_o_ausencia_documentada(self):
        nombre = "ChatGPT Android"
        for origen in ({None}, {""}, (), "sin catalogar"):
            with self.assertRaises(ValueError):
                verifica_iconos({"i": ("animado", nombre)}, {"i": ("animado", nombre, "rig")},
                                {nombre: origen}, {nombre: {"rig"}})
        self.assertEqual(verifica_iconos(
            {"i": ("sin_logo", nombre)}, {"i": ("sin_logo", nombre, None)}, {},
            omisiones={"i": "No se pudo contrastar esa variante. Se muestra la función."}), 1)


if __name__ == "__main__":
    unittest.main()
