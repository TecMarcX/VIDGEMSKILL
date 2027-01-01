"""Regresiones en los validadores que se distribuyen dentro de la skill."""
import ast
from fractions import Fraction
from math import ceil
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "assets"))
from montaje import auditar_vg, leer_json_vg, ventanas_vg

GUÍA = (ROOT / "assets/LECTURA.txt").read_text(encoding="utf-8")
NOMBRES = {
    "cuadro_global", "verifica_deriva", "verifica_revelaciones", "verifica_ancla",
    "verifica_timing_inmediato", "cruza_mov_dva", "verifica_dva", "verifica_movimiento_grafico",
    "verifica_efectos", "verifica_guion_3d", "verifica_composicion", "fps_fijos",
    "primer_cuadro_permitido",
}
for bloque in re.findall(r"^```python\n(.*?)^```$", GUÍA, re.M | re.S):
    for nodo in ast.parse(bloque).body:
        if isinstance(nodo, ast.FunctionDef) and nodo.name in NOMBRES:
            exec(compile(ast.Module(body=[nodo], type_ignores=[]), nodo.name, "exec"))


class RelojRig(unittest.TestCase):
    def test_esquema_de_timing_de_la_guia(self):
        plantilla = GUÍA.split("### D. Esquema unificado", 1)[1].split("```json\n", 1)[1].split("```", 1)[0]
        plan = leer_json_vg(plantilla)
        e = plan["sync_events"][0]
        palabra = dict(id=e["palabra_id"], palabra=e["palabra"],
                       frase_id=e["frase_id"], inicio=e["segundo_maestro"], fin="0.50")
        self.assertEqual(ventanas_vg(plan, [palabra])[0]["ideal"], 24)

    def test_primera_aparicion_coincide_con_timing_exacto(self):
        def barrido(fps, t, f):
            filas = [(i, ["A"] if i >= f else [], [], []) for i in range(120)]
            m = {"x":t}
            return verifica_revelaciones({"x":("A",120)}, filas, m, m, fps, 120)
        for fps in (30,45,60):
            for t in ("1.205", "1.197"):
                f = ceil(Fraction(t)*fps)
                self.assertEqual(primer_cuadro_permitido(t, t, str(fps)), f)
                m = {"x":t}
                self.assertEqual(barrido(fps,t,f)[0]["x"][2], f)
                self.assertEqual(verifica_timing_inmediato({"x":{}},m,m,{"x":f},fps,120)[0]["x"]["ideal"],f)
                for malo in (f-1,f+1,f+2):
                    with self.subTest(fps=fps, t=t, f=malo):
                        with self.assertRaises(ValueError):
                            barrido(fps,t,malo)
                        with self.assertRaises(ValueError):
                            verifica_timing_inmediato({"x":{}},m,m,{"x":malo},fps,120)

    def test_enfasis_y_accion_3d_no_se_adelantan(self):
        p = dict(id="A",inicio=0,fin=120,lectura=[1,119],escala="detalle",tecnica="2.5D",
                 foco="mordaza",apoyos=["goma"],respuesta="compresión",
                 enfasis={"h":["palabra","presión","1.205"]})
        g = dict(id="B",inicio=0,fin=120,tecnica="2.5D",sujeto="prensa",accion="aprieta",
                 resultado="goma comprimida",segundo="1.205")
        for f in (72,73,74,75):
            v = dict(p,incidencias=[],enfasis={"h":["palabra","presión",64,f,89,90]})
            observado = dict(g,hito=f,prueba=[59,f,91])
            if f == 73:
                self.assertEqual(verifica_composicion([p],[v],60,120),(1,1))
                self.assertEqual(verifica_guion_3d([g],[observado],[],60,120),1)
            else:
                with self.assertRaises(ValueError):
                    verifica_composicion([p],[v],60,120)
                with self.assertRaises(ValueError):
                    verifica_guion_3d([g],[observado],[],60,120)

    def test_contacto_exige_ataque_en_el_contacto(self):
        e = dict(id="clic",plano_id="P",frase_id="F",clave="accion",segundo_maestro=1,
                 prueba_visible="se presiona",fin=100,senal="dedo",sfx=dict(tipo="contacto",objetivo="llave"))
        plan = dict(meta=dict(fps=60,total_frames=120,con_voz=False),
                    planos=[dict(id="P",inicio=0,fin=120)],sync_events=[e])
        pts = [Fraction(f,60) for f in range(120)]
        v = dict(id="clic",primera_lectura=60,clave="accion",anterior_limpio=True,
                 evidencia_visual="dedo",efecto=dict(objetivo="llave",inicio_visible=60,
                 ataque_pts=1,acento_pts=1,evidencia="clic"))
        self.assertEqual(auditar_vg(plan,[],pts,[v])[0]["cuadro"],60)
        v["efecto"].update(inicio_visible=0, ataque_pts=0)
        with self.assertRaises(ValueError):
            auditar_vg(plan,[],pts,[v])
        with self.assertRaises(ValueError):
            verifica_efectos({"clic":("contacto","llave")},{"clic":("contacto","llave",0,60,100)},
                             [("clic",0,48000)],60,120,48000)


class Movimiento(unittest.TestCase):
    def test_sin_movimiento_local_en_el_empalme(self):
        for fps in (30,45,60):
            w = ceil(Fraction(fps,2))
            intervalos = [(0,w,"a"),(w,2*w,"b")]
            cambios = [(1,"a"),(2*w-1,"b")]
            def verificar(medida):
                rastros = {k:("prensa","mordaza","carga","accion_local",
                               {f:medida(f) for f in range(a,b)},0) for a,b,k in intervalos}
                plan = {k:(a,b,*rastros[k][:4]) for a,b,k in intervalos}
                return verifica_movimiento_grafico(fps,2*w,intervalos,cambios,
                                                    rastros=rastros,plan_local=plan)
            self.assertEqual(verificar(lambda f: f)["estado"],"PASS")
            with self.assertRaises(ValueError):
                verificar(lambda f: 0 if f==0 else 2 if f==2*w-1 else 1)

    def test_muestra_corta_sin_evidencia_y_pausa_pedida(self):
        with self.assertRaises(ValueError):
            verifica_movimiento_grafico(60,29,[],[],rastros={})
        self.assertEqual(verifica_movimiento_grafico(
            60,120,[],[],[(0,120,"dos segundos de quietud")],rastros={})["estado"],"PASS")
        self.assertEqual(verifica_movimiento_grafico(
            60,120,[(0,120,"a")],[(0,"a"),(60,"a")])["estado"],"PENDIENTE")

    def test_dva_ventana_interior_entre_dos_muestras(self):
        def revisar(funciones):
            hitos=[(f"k{f}",f,"prensa","mordaza","mover",
                    "respuesta" if f in funciones else "accion_local",f"r{f}")
                   for f in [1,60,120,180,240,300,360,419]]
            return verifica_dva(60,420,[(0,420)],{s[0]:s[2:6] for s in hitos},hitos,{"prensa"})
        self.assertEqual(revisar({1,180,419})["hitos_observados"],8)
        with self.assertRaisesRegex(ValueError, "Ventana"):
            revisar({1,419})

    def test_dva_contra_todas_las_ventanas(self):
        """Equivalencia con un recorrido exhaustivo de cada inicio de ventana."""
        from random import Random
        aleatorio = Random(1185)
        aprobados = 0
        for fps in (30, 45, 60, Fraction(30000, 1001)):
            ventana = ceil(6*fps)
            for k in range(150):
                n = aleatorio.randint(ventana-2, ventana*2)
                a = aleatorio.randint(0, 21)
                # Crea empates, huecos, casos válidos y clases que desaparecen entre dos cuadros.
                pasos = aleatorio.randint(3, 24)
                tiempos = [aleatorio.randrange(a, a+n) for _ in range(pasos)]
                if k%3 == 0:
                    tiempos += list(range(a, a+n, int(fps)))
                tiempos += [tiempos[0]]
                marcas = [(f, "respuesta" if aleatorio.random()<.25 else "accion_local") for f in tiempos]
                borde = [a] + sorted(set(tiempos)) + [a+n]
                esperado = all(y-x <= 2*fps for x, y in zip(borde, borde[1:]))
                for i in range(a, a+n-ventana+1):
                    dentro = [(f, c) for f, c in marcas if i <= f < i+ventana]
                    esperado &= len({f for f, _ in dentro}) >= 3 and len({c for _, c in dentro}) >= 2
                datos = [(str(i), f, "prensa", "mordaza", "activa", c, "prueba")
                         for i,(f,c) in enumerate(marcas)]
                plan = {d[0]: d[2:6] for d in datos}
                voz = [(a+n//2,a+n),(a,a+n//2)]
                try:
                    verifica_dva(fps,a+n+1,voz,plan,datos,{"prensa"})
                    obtenido = True
                except ValueError:
                    obtenido = False
                self.assertEqual(obtenido, esperado, (fps, k, marcas))
                aprobados += obtenido
        self.assertTrue(0 < aprobados < 600)


if __name__ == "__main__":
    unittest.main()
