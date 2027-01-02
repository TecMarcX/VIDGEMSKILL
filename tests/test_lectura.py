"""Comprueba la estructura y las decisiones de ejemplo, sin enviar archivos a un modelo."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "assets"))
from abrir import abrir_vg

GUIA = ROOT / "VIDGEMSKILL.md"
MD = GUIA.read_bytes()
VISTA = abrir_vg(GUIA)[0].decode("utf-8")
INDICE = json.loads((ROOT / "assets" / "indice.json").read_bytes())

class Lectura(unittest.TestCase):
    def test_enlaces_internos(self):
        titulos = re.findall(r"^#{1,6} (.*)$", VISTA, re.M)
        anclas = Counter(re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-") for h in titulos)
        anclas.update(re.findall(r'<a (?:name|id)="([^"]+)"', VISTA))
        enlaces = re.findall(r"\]\(#([^)]+)\)", VISTA)
        self.assertEqual(len(enlaces), 890)
        self.assertEqual({k: anclas[k] for k in enlaces if anclas[k] != 1}, {})

    def test_orden_y_cierre(self):
        partes = ["# VIDGEMSKILL · ", "Un solo archivo, un solo reloj.", "## L0 · ",
                  "## Inicio directo y prioridad de Sculta", "## Mesa de trabajo para el montaje",
                  "### Lector de recursos", "## Datos de los recursos del taller",
                  "## Fin de la lectura operativa", "Vuelve al último mensaje del usuario."]
        sitios = [VISTA.index(p) for p in partes]
        self.assertEqual(sorted(sitios), sitios)
        sha = hashlib.sha256(MD).hexdigest()
        self.assertTrue(VISTA.endswith(f"<!-- VG_LECTURA 1.1.3 ORIGINAL {sha} ACTIVOS 67 -->\n"))

    def test_el_texto_conserva_todo_el_contenido_operativo(self):
        pos = 0
        partes = []
        for item in INDICE["activos"]:
            desde, hasta = item["inicio"], item["fin"]
            self.assertTrue(pos <= desde < hasta <= len(MD))
            original = MD[desde:hasta]
            self.assertTrue(original.startswith((b"VG_GLTF_1 ", b"VG_DATA_1 ")))
            self.assertTrue(original.endswith(b"\nVG_FIN"))
            cabecera = original.split(b"\n", 1)[0].split(b" ", 1)[1]
            esperado = "{nombre} {bytes} {sha256}".format(**item).encode("ascii")
            self.assertEqual(cabecera, esperado)
            partes.extend([MD[pos:desde], b"VG_EXTERNO " + esperado])
            pos = hasta
        partes.append(MD[pos:MD.rindex(b"<!-- VG_FIN_SKILL ")])
        self.assertEqual(b"".join(partes).decode("utf-8"), VISTA[:VISTA.rindex("<!-- VG_LECTURA ")])

    def test_intencion_contra_ejemplos(self):
        casos = VISTA.split("### Aplicación según la petición\n", 1)[1].split("### Construcción de una frase", 1)[0]
        filas = re.findall(r"^\| «([^»]+)» \| ([^|]+) \| ([^|]+) \|$", casos, re.M)
        self.assertEqual(len(filas), 10)
        decisiones = {q:(respuesta, riesgo) for q, respuesta, riesgo in filas}
        self.assertEqual(len(decisiones), 10)
        for orden, accion, riesgo in (
            ("Arregla solo la mano al coger la taza", "Conserva voz", "Cambiar personaje"),
            ("La explicación en 2.5D y solo el mecanismo en 3D", "MID en los tramos", "Aplicar 3D a toda"),
            ("Quita la música, conserva el papel y la voz", "Silencia la pista musical", "Borrar todos los efectos"),
            ("Solo quiero una portada", "fotograma", "tres piezas"),
            ("Una conversación sin música ni rótulos", "ausencia de música y texto", "pregunta escrita"),
        ):
            with self.subTest(orden=orden):
                self.assertIn(accion, decisiones[orden][0])
                self.assertIn(riesgo, decisiones[orden][1])

    def test_bloques_python(self):
        bloques = re.findall(r"^```python\n(.*?)^```$", VISTA, re.M | re.S)
        self.assertGreater(len(bloques), 10)
        for i, codigo in enumerate(bloques):
            with self.subTest(numero=i):
                compile(codigo, f"fragmento_{i}.py", "exec")

if __name__ == "__main__":
    unittest.main()
