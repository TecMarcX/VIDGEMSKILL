"""Comprueba las rutas de producción y el inventario que recibe quien adjunta la guía."""
import ast
from fractions import Fraction
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
sys.path.insert(0, str(ASSETS))
from montaje import fuentes_rig_vg

GUIA = (ROOT / "VIDGEMSKILL.md").read_text(encoding="utf-8")
NOMBRES = {"plan_medios_vg", "ruta_produccion_vg", "elegir_malla_vg", "prueba_ruta_vg", "verifica_iconos"}
funciones = {}
for bloque in re.findall(r"^```python\n(.*?)^```$", GUIA, re.M | re.S):
    for nodo in ast.parse(bloque).body:
        if isinstance(nodo, ast.FunctionDef) and nodo.name in NOMBRES:
            if nodo.name in funciones:
                raise ValueError("Definición ambigua de " + nodo.name)
            exec(compile(ast.Module(body=[nodo], type_ignores=[]), nodo.name, "exec"), funciones)
if not NOMBRES <= funciones.keys():
    raise ValueError("Faltan funciones de la guía")


def ruta(**kw):
    return funciones["ruta_produccion_vg"]({"tema": "Cómo funciona una prensa", "marca": "sin marca", **kw})


class Ruta(unittest.TestCase):
    def test_orden_y_cadencia(self):
        self.assertTrue(funciones["prueba_ruta_vg"]())
        for modo, fps in [(None, 60), ("2.5D", 60), ("2D", 30), ("3D", 45), ("MID", 45)]:
            r = ruta(tema="Impresora 3D", volumen=modo, marca="TecMarcX")
            self.assertEqual((r["tecnica"], r["fps"]), (modo or "2.5D", fps))
            self.assertEqual(r["actuacion"], "exagerada")
            self.assertEqual(r["marca"], "TecMarcX")
            self.assertEqual(bool(r["motores"]), fps == 45)
            self.assertEqual(r["render"], "animacion_por_codigo")
            self.assertFalse(r["generar_imagenes"])
        self.assertEqual(ruta(volumen="MID", sin_3d=True)["fps"], 60)
        self.assertEqual(ruta(volumen="2D", sin_3d=True)["fps"], 30)
        self.assertNotIn("sculta", ruta(volumen="3D", sin_sculta=True)["motores"])
        self.assertEqual(ruta(actuacion="sutil")["actuacion"], "sutil")

    def test_marca_e_intencion(self):
        self.assertEqual(ruta(tema="ChatGPT", marca="", red="sin_acceso")["preguntas"],
                         ["¿Quieres continuar sin marca de agua?"])
        self.assertEqual(ruta(marca="", pregunta_marca_hecha=True)["preguntas"], [])
        for marca in ("sin marca", "No watermark", "без водяного знака", "sem marca-d’água"):
            self.assertIsNone(ruta(marca=marca)["marca"])
        for tipo in ("EDIT_SKILL", "SIMULATE_IDEAS", "Q_AND_A"):
            self.assertEqual(ruta(tipo=tipo), {"accion": tipo})

    def test_audio_se_conserva_antes_de_pedir_tema_o_firma(self):
        for marca in (None, "TecMarcX"):
            d = dict(tema="", marca=marca, tipo="FIX_VIDEO", solo_audio=True)
            self.assertEqual(ruta(**d)["accion"], "recuperar_original")
            for k in ("original", "recupera_proyecto"):
                r = ruta(**d, **{k: True})
                self.assertEqual((r["render"], r["fps"], r["marca"]), ("copiar_video", "origen", "conservar"))
                self.assertFalse(r["preguntas"])
                with self.assertRaises(ValueError):
                    ruta(**d, **{k: "false"})

    def test_red_y_permiso_son_independientes(self):
        red = {"comprobar": "comprobar", "parcial": "obligatoria",
               "disponible": "obligatoria", "sin_acceso": "local"}
        for estado, local, solo, bloquear, mezcla, vetar in product(red, *[(True, False)]*5):
            d = dict(red=estado, sin_internet=local, solo_adjuntos=solo, sin_referencias=bloquear,
                     mezcla_explicita=mezcla, sin_inserciones=vetar)
            if mezcla:
                d["orden_mezcla"] = "Combina mi foto con un mecanismo animado encima"
            r = ruta(**d)
            self.assertFalse(r["preguntar_por_red"] or r["generar_imagenes"] or r["originales_en_escena"])
            self.assertEqual(r["busqueda"], "omitir" if local or solo or bloquear else red[estado])
            self.assertEqual(r["referencias"], "ninguna" if bloquear else
                             "mezcla_acotada" if mezcla and not vetar else "estudio")

    def test_duracion_abierta_independiente_de_cada_tema(self):
        for n in (12, 30, 45, 60, 90, 120, 181, Fraction(125, 2)):
            with self.subTest(duracion=n):
                inicio = ruta(minimo_s=n)
                self.assertEqual((inicio["minimo_s"], inicio["segundos"]), (n, n))
                self.assertIsNone(ruta(segundos=n)["minimo_s"])
                with self.assertRaises(ValueError):
                    ruta(minimo_s=n, segundos=n-Fraction(1, 60))
        for minimo, cierre in ((60,60), (60,63), (90,91), (90,100), (90,110), (90,112)):
            r = ruta(minimo_s=minimo, segundos=cierre)
            self.assertEqual(r["segundos"], cierre)
            self.assertEqual(r["minimo_s"], minimo)
        for invalido in ("60", -1, True, 0, None, float("inf")):
            with self.assertRaises(ValueError):
                ruta(minimo_s=invalido)
        self.assertNotRegex(GUIA, r"100(?:s? a |–)135\s?s|34(?: a |–)48 planos únicos")
        self.assertIn("primer cierre natural", GUIA)

    def test_tope_intervalo_y_duracion_exacta(self):
        self.assertEqual(ruta(maximo_s=10)["segundos"], 10)
        self.assertEqual(ruta(maximo_s=120)["segundos"], 60)
        for lo,hi,seg in ((60,60,60), (80,90,82), (30,40,40), (90,90,90)):
            r = ruta(minimo_s=lo, maximo_s=hi, segundos=seg)
            self.assertEqual((r["minimo_s"], r["maximo_s"], r["segundos"]), (lo, hi, seg))
            with self.assertRaises(ValueError):
                ruta(minimo_s=lo, maximo_s=hi, segundos=hi+Fraction(1, 60))
        for d in (dict(minimo_s=91,maximo_s=90), dict(maximo_s="90"), dict(maximo_s=0)):
            with self.assertRaises(ValueError):
                ruta(**d)

    def test_fichas_sin_normalizar(self):
        for campo in ("sin_3d", "sin_sculta", "sin_referencias", "sin_internet", "solo_adjuntos",
                      "solo_audio", "sin_inserciones", "plantilla_marca", "mezcla_explicita"):
            with self.subTest(campo=campo), self.assertRaises(ValueError):
                ruta(**{campo: "false"})
        for segundos in (-1, 0, "90s a más", False, None, float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                ruta(segundos=segundos)
        self.assertEqual(ruta()["segundos"], 60)
        self.assertEqual(ruta(segundos=110)["segundos"], 110)
        self.assertEqual(ruta(segundos=Fraction("1.205"))["segundos"], Fraction(241, 200))
        for orden in (None, " ", "No mezcles fotos", "Por favor, no combines esta foto",
                      "Según mi instrucción, no mezcles fotos", "Do not show the photo", "Não mostre a foto",
                      "Пожалуйста, не показывай фото"):
            with self.subTest(orden=orden), self.assertRaises(ValueError):
                ruta(mezcla_explicita=True, orden_mezcla=orden)
        with self.assertRaises(ValueError):
            ruta(red="quizás")
        with self.assertRaises(ValueError):
            ruta(volumen="2D+3D")


class Procedencia(unittest.TestCase):
    def setUp(self):
        self.nodos = [
            dict(id="salida", clase="composicion", origen="escena", usa=["palanca", "cache"]),
            dict(id="palanca", clase="pieza", origen="pieza.js", control="ángulo", usa=[]),
            dict(id="cache", clase="efecto", origen="shader", usa=["fondo"]),
            dict(id="fondo", clase="material", origen="mate", usa=[]),
            dict(id="ref", clase="estudio", origen="guia.webp", usa=[]),
        ]
        self.permiso = dict(id="fondo", origen="foto", inicio=60, fin=90, region="riel",
                            cita="Combina esta foto con animación", licencia="propia")

    def evaluar(self, *permisos, actores=None, intervalo=(60, 90)):
        return fuentes_rig_vg(self.nodos, "salida", intervalo,
                              ["palanca"] if actores is None else actores, permisos)

    def test_procedencia_y_dependencias_indirectas(self):
        self.assertEqual(self.evaluar(), ["cache", "fondo", "palanca", "salida"])
        for clase in ("generada", "estudio", "Nano Banana", "desconocida", "original"):
            self.nodos[3]["clase"] = clase
            with self.assertRaises(ValueError):
                self.evaluar()
        self.nodos[3]["clase"] = "material"
        for salto in ("ref", "salida", "cache", "ausente"):
            self.nodos[3]["usa"] = [salto]
            with self.assertRaises(ValueError):
                self.evaluar()

    def test_original_solo_con_permiso_por_tramo(self):
        self.nodos[3].update(clase="original", origen="foto", region="riel")
        self.assertIn("fondo", self.evaluar(self.permiso))
        for cambio in (dict(region="eje"), dict(inicio=61), dict(fin=89), dict(origen="otra foto"),
                       dict(cita=""), dict(licencia=None), dict(id="otra")):
            with self.assertRaises(ValueError):
                self.evaluar({**self.permiso, **cambio})
        for intervalo in ((59, 90), (60, 91), (60, 60), (False, 90)):
            with self.assertRaises(ValueError):
                self.evaluar(self.permiso, intervalo=intervalo)

    def test_exige_control_en_la_rama_que_sale(self):
        for actores in ([], ["cache"], ["ref"], ["falta"]):
            with self.assertRaises(ValueError):
                self.evaluar(actores=actores)
        self.nodos[1].pop("control")
        with self.assertRaises(ValueError):
            self.evaluar()
        self.nodos.append(self.nodos[0])
        with self.assertRaises(ValueError):
            self.evaluar()

    def test_icono_autentico_y_reconstruccion(self):
        def verificar(rol, huella, **extras):
            return funciones["verifica_iconos"](
                {"p": (rol, "producto")}, {"p": (rol, "producto", huella)},
                {"producto": {"oficial"}}, {"producto": {"rig"}}, **extras)
        self.assertEqual(verificar("animado", "rig"), 1)
        self.assertEqual(verificar("accion", None), 1)
        self.assertEqual(verificar("sin_logo", None, omisiones={"p": "fuente inaccesible"}), 1)
        self.assertEqual(verificar("logo", "oficial", inserciones={"p": ("producto", "oficial")}), 1)
        for rol, huella in (("logo", "oficial"), ("animado", "oficial"), ("animado", "inventado"),
                            ("sin_logo", None), ("accion", "otra")):
            with self.assertRaises(ValueError):
                verificar(rol, huella)
        with self.assertRaises(ValueError):
            verificar("logo", "oficial", inserciones={"otro_plano": ("producto", "oficial")})


class Estructura(unittest.TestCase):
    def test_rigs_cuadros_y_obligaciones(self):
        ids = re.findall(r"^\| (R\d\d) · ", GUIA, re.M)
        self.assertEqual(ids, [f"R{i:02d}" for i in range(1, 65)])
        for prefijo, cantidad in [("", 20), ("C", 18), ("P", 18)]:
            filas = re.findall(r"^\| \*\*(" + prefijo + r"\d\d) · (.*)$", GUIA, re.M)
            self.assertEqual([a for a, _ in filas], [f"{prefijo}{i:02d}" for i in range(1, cantidad+1)])
            if not prefijo:
                for _, fila in filas:
                    refs = re.findall(r"\bR\d\d\b", fila.rsplit("|", 2)[1])
                    self.assertTrue(refs and set(refs) <= set(ids))
        self.assertEqual(re.findall(r"^\| (\d+[ab]) \|", GUIA, re.M),
                         "9a 10a 10b 14a 16a 20a 22a 23a 27a 32a".split())
        self.assertNotIn("reinicia los dos pases sobre la nueva exportación", GUIA)
        self.assertNotIn("google.com/search?q=https", GUIA)

    def test_recursos_originales(self):
        activos = json.loads((ASSETS / "indice.json").read_bytes())["activos"]
        registro = [(i["nombre"], i["bytes"], i["sha256"]) for i in activos if not i["nombre"].startswith("geo/")]
        self.assertEqual({i["nombre"] for i in activos if i["nombre"].startswith("geo/")},
                         {"geo/mundo.json", "geo/lima.json"})
        self.assertEqual(sha256(json.dumps(registro, ensure_ascii=False).encode()).hexdigest(),
                         "d06fdf8b37d5b8a48c635c697a7799c60d61c624837e8a81a0b4de09bf3395b7")
        historial = (ASSETS / "HISTORIAL-1.0.0.txt").read_bytes()
        self.assertEqual(sha256(historial).hexdigest(),
                         "ac125de0521eb759469e637bbbce5eda8642697468c128f7075a7ba4ce8ed09b")
        self.assertNotIn(historial, GUIA.encode())


if __name__ == "__main__":
    unittest.main()
