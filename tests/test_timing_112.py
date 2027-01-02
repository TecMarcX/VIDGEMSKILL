"""Regresiones de timing 1.1.2. Ejecuta las recetas del MD y el adaptador distribuido.

Las seis lecturas de calibración son registros de prueba. Este archivo no escucha
ni interpreta imágenes. Una producción necesita las cinco revisiones de su MP4.
"""
import ast
from fractions import Fraction as F
from math import ceil
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "assets"))
from montaje import auditar_vg, cierre_de_timing_vg, ventanas_vg

TEXTO = (ROOT / "VIDGEMSKILL.md").read_text(encoding="utf-8")
BLOQUES = re.findall(r"^```python\n(.*?)^```$", TEXTO, re.S | re.M)
A_PROBAR = {"verifica_timing_final_pts", "verifica_timing_inmediato", "primer_cuadro_permitido",
            "posa_gesto", "cuadro_global", "verifica_deriva", "verifica_revelaciones"}
NS = {"Fraction": F, "ceil": ceil}
for bloque in BLOQUES:
    for nodo in ast.parse(bloque).body:
        if isinstance(nodo, ast.FunctionDef) and nodo.name in A_PROBAR:
            if nodo.name in NS:
                raise RuntimeError("Función duplicada en el MD " + nodo.name)
            exec(compile(ast.Module(body=[nodo], type_ignores=[]), nodo.name, "exec"), NS)


def muestra(fps, m, a, v, *, origen=F(0), margen=2, pts=None, error=0):
    """Construye un único hito con tiempos independientes en maestro y mezcla."""
    n = 4 * fps
    plano = dict(id="toma", inicio=0, fin=n)
    evento = dict(id="h", plano_id="toma", frase_id="f", clave="llave.gira",
                  segundo_maestro=m, fin=n, prueba_visible="cambia el ángulo de la llave")
    observacion = dict(id="h", clave=evento["clave"], anterior_limpio=True, primera_lectura=v,
                       evidencia_visual="calibración")
    palabras = []
    if a is None:
        evento.update(senal="primer giro")
    else:
        evento.update(palabra_id="w", palabra="gira")
        palabras.append(dict(id="w", palabra="gira", inicio=m, fin=min(F(4), m+F(1, 4)), frase_id="f"))
        observacion.update(palabra_id="w", audio_pts=a+origen, evidencia_audio="calibración")
    plan = dict(meta=dict(fps=fps, total_frames=n, con_voz=a is not None, margen=margen),
                planos=[plano], sync_events=[evento])
    reloj = [origen+F(i, fps) for i in range(n)] if pts is None else pts
    return (plan, palabras, reloj, [observacion]), dict(origen=origen, error_pts=error)


class Timing(unittest.TestCase):
    def comparar(self, fps, m, a, v, esperado, **opciones):
        args, opciones_reloj = muestra(fps, m, a, v, **opciones)
        plan, palabras, pts, mediciones = args
        origen = opciones_reloj["origen"]
        tol = opciones_reloj["error_pts"]
        margen = plan["meta"]["margen"]
        n = len(pts)
        maestra = {"h": m}
        voz = {"h": a} if a is not None else None
        filas = [(i, ["llave"] if i >= v else [], [], []) for i in range(n)]
        pruebas = {
            "cierre": lambda: cierre_de_timing_vg(*args, **opciones_reloj),
            "pase D": lambda: NS["verifica_timing_final_pts"](
                fps, pts, n, {"h": m+origen},
                [("h", mediciones[0].get("audio_pts"), v, "calibración", "voz" if voz else None)],
                bool(voz), origen, margen, tol),
            "barrido": lambda: NS["verifica_revelaciones"](
                {"h": ("llave", n)}, filas, maestra, voz, fps, n, margen=margen,
                pts=[t-origen for t in pts], tolerancia_pts=tol),
        }
        if not tol:
            pruebas["ensayo"] = lambda: NS["verifica_timing_inmediato"](
                {"h": {}}, maestra, voz, {"h": v}, fps, n, con_voz=bool(voz), margen=margen)
        for nombre, prueba in pruebas.items():
            with self.subTest(prueba=nombre, fps=fps, maestro=m, oido=a, cuadro=v):
                if esperado:
                    self.assertTrue(prueba())
                else:
                    with self.assertRaises(ValueError):
                        prueba()

    def test_ejemplos_ejecutables_del_documento(self):
        ns = {}
        for nombre in ("primer_cuadro_permitido", "validate_event", "expect_fail",
                       "verifica_timing_inmediato", "prueba_rapida_timing", "ensayo_reloj_vg"):
            bloques = [s for s in BLOQUES if "def " + nombre + "(" in s]
            self.assertEqual(len(bloques), 1)
            exec(compile(bloques[0], nombre, "exec"), ns)
        self.assertTrue(ns["prueba_rapida_timing"]())
        self.assertEqual([r["cuadro"] for r in ns["ensayo_reloj_vg"]()], [11, 73])

    def test_palabra_entre_cuadros_y_en_el_borde(self):
        for fps, j in ((30, 37), (45, 55), (60, 73)):
            for m, ideal in ((F("1.205"), j), (F(1), fps), (F(1)+F(1, 48000), fps+1)):
                self.assertEqual(NS["primer_cuadro_permitido"](m, m, fps), ideal)
                for f in range(ideal-1, ideal+3):
                    self.comparar(fps, m, m, f, f == ideal, origen=F(17, 7))

    def test_senal_muda_y_extremos(self):
        for f in (0, 73, 239):
            m = F(f, 60)
            self.comparar(60, m, None, f, True)
            self.comparar(60, m, None, f+1, False)
        self.comparar(60, F(4)-F(1, 48000), None, 239, False)

    def test_seis_mediciones_de_calibracion(self):
        datos = [
            # fps, muestra maestra y oída a 48 kHz, cuadro registrado y primer cuadro exigido
            (60, 6080, 6080, 8, 8), (60, 45416, 45416, 57, 57), (60, 93376, 93376, 118, 117),
            (45, 24192, 23808, 23, 23), (45, 70315, 70123, 67, 66), (45, 138571, 138187, 131, 130)]
        for fps, maestro, oido, v, j in datos:
            m, a = F(maestro, 48000), F(oido, 48000)
            self.assertEqual(NS["primer_cuadro_permitido"](m, a, fps), j)
            self.comparar(fps, m, a, v, v == j)
            if v != j:
                self.comparar(fps, m, a, j, True)

    def test_mezcla_adelantada_cruza_un_cuadro(self):
        m, a = F("1.218"), F("1.205")
        self.assertLess(m-a, F(1, 60))
        with self.assertRaises(ValueError):
            NS["primer_cuadro_permitido"](m, a, 60)
        for v in (73, 74):
            self.comparar(60, m, a, v, False)
        args, kw = muestra(60, m, a, 74)
        self.assertTrue(auditar_vg(*args, **kw)[0]["revisar"])
        self.comparar(60, F("1.210"), a, 73, True)

    def test_mezcla_mas_tarde_usa_el_primer_pts_desde_la_voz(self):
        m, a = F("1.205"), F("1.218")
        self.comparar(60, m, a, 73, False)
        self.comparar(60, m, a, 74, True)
        self.comparar(60, m, F("1.224"), 74, False)
        self.comparar(60, m, a, 74, False, margen=1)

    def test_cuantizacion_no_es_permiso_para_anticipar(self):
        # El contenedor de milisegundos presenta f73 a 1.217, pese al nominal 73/60.
        pts = [F(round(1000*F(i, 60)), 1000) for i in range(240)]
        for t, j in ((F("1.2169"), 73), (F("1.217"), 73), (F("1.21701"), 74)):
            for v in (73, 74):
                self.comparar(60, t, t, v, v == j, pts=pts, error=F(1, 2000))
        t = F("1.2169")
        self.comparar(60, t, t, 73, False, pts=pts, error=F(1, 10000))

    def test_enfasis_neutro_de_apoyo_ya_conocido(self):
        t = F("1.205")
        (p, w, pts, o), kw = muestra(60, t, t, 73)
        evento = p["sync_events"][0]
        entrada = dict(apoyo="marco", motivo="llevar la mirada a la palabra")
        visto = dict(apoyo="marco", neutra=True, inicio=71, primera_vista=7)
        evento.update(tipo="texto", entrada_enfasis=entrada)
        verificar = lambda: cierre_de_timing_vg(p, w, pts, o, **kw)
        with self.assertRaises(ValueError):
            verificar()
        o[0]["entrada_enfasis"] = visto
        self.assertTrue(verificar())
        for cambios in (dict(neutra=False), dict(apoyo="otro"), dict(primera_vista=71),
                        dict(inicio=70), dict(inicio=73), dict(inicio=-1)):
            o[0]["entrada_enfasis"] = dict(visto, **cambios)
            with self.assertRaises(ValueError):
                verificar()
        o[0]["entrada_enfasis"] = visto
        evento["tipo"] = "accion"
        with self.assertRaises(ValueError):
            verificar()
        del evento["entrada_enfasis"]
        with self.assertRaises(ValueError):
            verificar()

    def test_fonema_o_fin_justificado_antes_de_animar(self):
        (p, w, pts, o), kw = muestra(60, F(1), F(1), 60)
        h = p["sync_events"][0]
        for modo, t in (("fin", w[0]["fin"]), ("fonema", F("1.1"))):
            h.update(ancla=modo, segundo_maestro=t)
            w[0].update(fonemas=[F("1.1")])
            h.pop("motivo_ancla", None)
            with self.assertRaises(ValueError):
                ventanas_vg(p, w)
            h["motivo_ancla"] = "acento secundario de un gesto ya iniciado"
            self.assertEqual(ventanas_vg(p, w)[0]["ideal"], ceil(t*60))

    def test_no_se_sustituye_el_primer_gesto_con_un_acento(self):
        gesto = NS["posa_gesto"]
        for destino in (-60, 60):
            recorrido = [gesto(f, 73, 87, 0., destino) for f in range(72, 89)]
            self.assertEqual(recorrido[0], 0)
            self.assertGreater(abs(recorrido[1]), 0)
            self.assertEqual(recorrido[-2:], [destino]*2)
            self.assertTrue(all(abs(a) < abs(b) for a,b in zip(recorrido, recorrido[1:-1])))

    def test_falta_de_evidencia_bloquea_el_cierre(self):
        for campo in ("evidencia_audio", "evidencia_visual", "anterior_limpio", "palabra_id"):
            args, kw = muestra(60, F(1), F(1), 60)
            args[-1][0].pop(campo)
            with self.assertRaises(ValueError):
                cierre_de_timing_vg(*args, **kw)
        pts = [F(i, 30) for i in range(60)]
        f = NS["verifica_timing_final_pts"]
        ok = ("g", F(1), 30, "v", "a")
        for valores in ([], [ok, ok], [ok[:-1]+("",)], [("g", None, 30, "v", None)]):
            with self.assertRaises(ValueError):
                f(30, pts, 60, {"g": F(1)}, valores, True)

    def test_prioridad_y_coherencia_del_cuadro(self):
        cabecera = TEXTO.split("**Punto de partida.**", 1)[0]
        self.assertIn("Cuadro de obligaciones y timing", cabecera)
        self.assertIn("primer fotograma disponible", cabecera)
        for caso in ("`PTS[j] ≥ tA`", "`PTS[j] ≥ tM`",
                     "primer cuadro legible observado debe ser exactamente `j`",
                     "un gesto neutro de súper énfasis", "Un solo cuadro temprano o tarde",
                     "cinco pases sobre el mismo nuevo hash", "PENDIENTE"):
            self.assertIn(caso, cabecera)
        for obsoleto in ("PASS temporal si fin>12", "V=321 ó 322", "assert validate_event(10, 11, 12"):
            self.assertNotIn(obsoleto, TEXTO)


if __name__ == "__main__":
    unittest.main()
