"""Pruebas autónomas de los recursos del archivo maestro."""
from array import array
import json
from pathlib import Path
import struct
import sys
from tempfile import TemporaryDirectory
import unittest
import wave

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
sys.path.insert(0, str(ASSETS))
from abrir import abrir_vg, huella, volcar_vg

class Recursos(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.original = ROOT / "VIDGEMSKILL.md"
        cls.texto, cls.datos, cls.indice = abrir_vg(cls.original)

    def test_paridad(self):
        self.assertEqual(self.indice["bytes"], self.original.stat().st_size)
        self.assertTrue(5_000_000 < self.indice["bytes"] <= 10_000_000)
        self.assertEqual(len(self.datos), 67)
        self.assertEqual(self.texto, (ASSETS / "LECTURA.txt").read_bytes())
        self.assertEqual(self.texto.count(b"\nVG_EXTERNO "), len(self.datos))
        self.assertEqual(self.indice, json.loads((ASSETS / "indice.json").read_bytes()))
        for nombre, datos in self.datos.items():
            with self.subTest(archivo=nombre):
                self.assertEqual(datos, (ASSETS / nombre).read_bytes())
        for modulo in ("abrir.py", "montaje.py", "animar.mjs", "actuar.mjs", "cartografia.mjs", "vinetas.mjs"):
            self.assertIn((ASSETS / modulo).read_bytes().strip(), self.texto)
        self.assertNotIn(b"\nVG_DATA_1 ", self.texto)
        self.assertNotIn(b"\nVG_GLTF_1 ", self.texto)
        self.assertIn(b"VG_LECTURA 1.1.0 ORIGINAL " + self.indice["sha256"].encode(), self.texto)

    def test_recuperacion_sin_sobrescribir(self):
        with TemporaryDirectory() as temp:
            salida = Path(temp) / "salida"
            volcar_vg(self.original, salida)
            self.assertEqual((salida / "LECTURA.txt").read_bytes(), self.texto)
            for k, v in self.datos.items():
                self.assertEqual((salida / "assets" / k).read_bytes(), v)
            with self.assertRaises(FileExistsError):
                volcar_vg(self.original, salida)
            otra = Path(temp) / "vista"
            volcar_vg(self.original, otra, solo_texto=True)
            self.assertFalse((otra / "assets").exists())
            self.assertEqual((otra / "LECTURA.txt").read_bytes(), self.texto)

    def test_truncado_y_corrupcion(self):
        original = self.original.read_bytes()
        with TemporaryDirectory() as temp:
            muestra = Path(temp) / "prueba.md"
            for cambio in (original[:-1], original[:3_900_000], original + b"\n",
                           original.replace(b"Vera.glb", b"Nada.glb", 1), self.texto):
                with self.subTest(n=len(cambio)):
                    muestra.write_bytes(cambio)
                    with self.assertRaises(ValueError):
                        abrir_vg(muestra)
            # Validar también los objetos después de abrir la envoltura.
            cuerpo, cola = original.rsplit(b"<!-- VG_FIN_SKILL ", 1)
            modificado = cuerpo.replace(b"VG_DATA_1 modelos/Vera.glb ", b"VG_DATA_1 ../Vera.glb ", 1)
            self.assertNotEqual(cuerpo, modificado)
            muestra.write_bytes(modificado + b"<!-- VG_FIN_SKILL 1.1.0 SHA256 " +
                                huella(modificado).encode() + b" -->\n")
            with self.assertRaises(ValueError):
                abrir_vg(muestra)

    def test_foley(self):
        marcas = json.loads(self.datos["foley/marcas.json"])
        self.assertEqual(len(marcas), 14)
        vistos = set()
        for nombre, marca in marcas.items():
            fichero = ASSETS / "foley" / (nombre + ".wav")
            with self.subTest(sonido=nombre), wave.open(str(fichero), "rb") as wav:
                self.assertEqual((wav.getnchannels(), wav.getsampwidth(), wav.getframerate()), (1, 2, 48_000))
                self.assertEqual(wav.getnframes(), marca["muestras"])
                self.assertEqual(wav.getframerate(), marca["hz"])
                self.assertTrue(0 <= marca["ancla"] < wav.getnframes())
                raw = wav.readframes(wav.getnframes())
                valores = array("h", raw)
                if sys.byteorder != "little":
                    valores.byteswap()
                self.assertEqual(len(valores), marca["muestras"])
                self.assertTrue(0 < max(map(abs, valores)) < 32767)
                self.assertEqual(valores[-1], 0)
                self.assertNotIn(huella(raw), vistos)
                vistos.add(huella(raw))

    def test_mapas(self):
        atlas = json.loads(self.datos["pbr/atlas.json"])
        self.assertEqual(len(atlas), 12)
        for material, detalle in atlas.items():
            with self.subTest(material=material):
                self.assertGreater(detalle["lado_m"], 0)
                self.assertTrue(0 <= detalle["rugosidad_media"] <= 1)
                self.assertIn(detalle["metalico"], (0, 1))
                for canal in ("base", "normal", "orm"):
                    png = self.datos["pbr/" + material + "-" + canal + ".png"]
                    self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n")
                    self.assertEqual(struct.unpack_from(">IIBB", png, 16), (256, 256, 8, 2))
                    self.assertEqual(detalle["resolucion"], 256)
                    self.assertEqual(png[-8:-4], b"IEND")

    def test_gltf_local_y_jerarquias(self):
        modelos = {k: b for k, b in self.datos.items() if k.endswith(".glb")}
        self.assertEqual(len(modelos), 6)
        for nombre, b in modelos.items():
            with self.subTest(modelo=nombre):
                magic, version, n, size, kind = struct.unpack_from("<4sIII4s", b)
                self.assertEqual((magic, version, n, kind), (b"glTF", 2, len(b), b"JSON"))
                doc = json.loads(b[20:20+size])
                self.assertEqual(doc["asset"]["version"], "2.0")
                for elemento in doc["buffers"] + doc.get("images", []):
                    self.assertNotIn("uri", elemento)
                self.assertTrue(doc["meshes"])
                if nombre != "Farol.glb":
                    self.assertTrue(doc["animations"][0]["channels"])
                padres = {}
                for i, nodo in enumerate(doc["nodes"]):
                    for hijo in nodo.get("children", []):
                        self.assertNotIn(hijo, padres)
                        self.assertTrue(0 <= hijo < len(doc["nodes"]))
                        padres[hijo] = i
                if not nombre.endswith("Vera.glb"):
                    continue
                ids = {n["name"]: i for i, n in enumerate(doc["nodes"])}
                def cadena(inicio):
                    i, vistos = ids[inicio], []
                    while i in padres:
                        self.assertNotIn(i, vistos)
                        vistos.append(i)
                        i = padres[i]
                    return [doc["nodes"][n]["name"] for n in vistos]
                for lado in ("I", "D"):
                    brazo = cadena("Palma_" + lado)
                    for articulacion in ("Munyeca_", "Codo_", "Hombro_"):
                        self.assertIn(articulacion + lado, brazo)
                    self.assertIn("Torax", brazo)
                    self.assertIn("Pelvis", cadena("Planta_" + lado))
                self.assertIn("Craneo", cadena("Cabello_dorsal"))
                self.assertIn("Torax", cadena("Cuello_piel"))
                self.assertIn("Agarre_D", cadena("Centro_lente"))
                animados = {doc["nodes"][c["target"]["node"]]["name"]
                            for c in doc["animations"][0]["channels"]}
                self.assertTrue({"Torax", "Craneo", "Cabello_dorsal", "Codo_D"} <= animados)

if __name__ == "__main__":
    unittest.main()
