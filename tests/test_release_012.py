"""Verificación pública de la beta y de la firma del editor. Compatible con el verificador de distribución."""
from pathlib import Path
import base64
import hashlib
import json
import re
import shutil
import struct
import subprocess
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
GUIA = ROOT / "VIDGEMSKILL.md"
EXE = ROOT / "VIDGEM-PRO-1.1.0-Windows-x64.exe"
DATOS = ROOT / "assets"
ZIP = DATOS / "VIDGEMSKILL-v1.1.2-Activos.zip"
FIRMA = "0e3cb0ed109d9e446e0a238de16d454b6509d6115fb7e38f3b2e728df4da9d8f"

def sha(b):
    return hashlib.sha256(b).hexdigest()

def ejecutar(*args, entrada=None):
    return subprocess.run(args, input=entrada, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True).stdout

class Publicacion(unittest.TestCase):
    def test_guia(self):
        self.assertEqual(list(ROOT.glob("VIDGEMSKILL*.md")), [GUIA])
        b = GUIA.read_bytes()
        self.assertTrue(5_000_000 < len(b) <= 10_000_000)
        self.assertFalse(b"\r" in b)
        self.assertTrue(b.startswith(b"---\nname: vidgemskill\n"))
        self.assertEqual(b.count(b"<!-- VIDGEMSKILL 1.1.2 -->"), 1)
        cuerpo, sello = b.rsplit(b"<!-- VG_FIN_SKILL 1.1.2 SHA256 ", 1)
        self.assertEqual(sello, sha(cuerpo).encode() + b" -->\n")
        self.assertEqual(len(re.findall(b"^VG_(?:GLTF|DATA)_1 ", b, re.M)), 67)
        self.assertEqual(sha(b), json.loads((DATOS / "indice.json").read_bytes())["sha256"])

    def test_zip(self):
        self.assertEqual(list(DATOS.glob("*.zip")), [ZIP])
        with zipfile.ZipFile(ZIP) as z:
            self.assertIsNone(z.testzip())
            self.assertEqual(len(z.namelist()), len(set(z.namelist())))
            self.assertEqual(z.read("VIDGEMSKILL.md"), GUIA.read_bytes())
            self.assertEqual(z.read("LICENSE"), (ROOT / "LICENSE").read_bytes())
            self.assertEqual(z.read("LECTURA.txt"), (DATOS / "LECTURA.txt").read_bytes())
            self.assertEqual(z.read("HISTORIAL-1.0.0.txt"), (DATOS / "HISTORIAL-1.0.0.txt").read_bytes())
            self.assertEqual(z.read("indice.json"), (DATOS / "indice.json").read_bytes())
            indice = json.loads(z.read("indice.json"))
            for fila in indice["activos"]:
                self.assertEqual(sha(z.read("assets/" + fila["nombre"])), fila["sha256"])
            for programa in ("abrir.py", "montaje.py", "animar.mjs", "actuar.mjs", "cartografia.mjs", "vinetas.mjs", "vistas/Vinetas.png", "geo/FUENTES.md",
                             "geo/LICENSE-MIT.txt", "geo/LICENSE-MPL-2.0.txt"):
                self.assertEqual(z.read("assets/" + programa), (DATOS / programa).read_bytes())
            nombres = set()
            for linea in z.read("SHA256SUMS.txt").decode().splitlines():
                valor, nombre = linea.split("  ", 1)
                self.assertNotIn("..", nombre)
                self.assertFalse(nombre.startswith(("/", "\\")))
                self.assertNotIn(nombre, nombres)
                nombres.add(nombre)
                self.assertEqual(valor, sha(z.read(nombre)), nombre)
            self.assertEqual(nombres | {"SHA256SUMS.txt"}, set(z.namelist()))

    def test_reportes(self):
        lista = (DATOS / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines()
        ficheros = set()
        for linea in lista:
            valor, nombre = linea.split("  ", 1)
            self.assertNotIn(nombre, ficheros)
            ficheros.add(nombre)
            path = (ROOT / nombre).resolve()
            self.assertTrue(ROOT in path.parents)
            self.assertEqual(valor, sha(path.read_bytes()), nombre)
        self.assertTrue({GUIA.name, ZIP.relative_to(ROOT).as_posix(), EXE.name, "VIDGEM-PRO-1.1.1.apk",
                         "vidgem-pro.json", "vidgem-windows.json", "assets/LECTURA.txt"} <= ficheros)

    def test_windows(self):
        m = json.loads((ROOT / "vidgem-windows.json").read_bytes())
        self.assertEqual(list(ROOT.glob("*.exe")), [EXE])
        self.assertEqual(m["version"], "1.1.0")
        b = EXE.read_bytes()
        self.assertEqual(m["size"], len(b))
        self.assertEqual(m["sha256"], sha(b))
        self.assertTrue(b.startswith(b"MZ"))
        pe = struct.unpack_from("<I", b, 60)[0]
        self.assertEqual(b[pe:pe+6], b"PE\x00\x00\x64\x86")
        self.assertEqual(struct.unpack_from("<H", b, pe+24+68)[0], 2)
        self.assertGreater(b.find(b'level="asInvoker"'), 0)
        self.assertEqual(b.find(b'requireAdministrator'), -1)
        # La referencia exacta del EXE firmado es la misma guía de fábrica que trae el APK.
        with zipfile.ZipFile(ROOT / "VIDGEM-PRO-1.1.1.apk") as apk:
            original = apk.read("assets/VIDGEMSKILL.md")
        self.assertEqual(sha(original), "afd2b90c49fba3898fefb200ad3cb196dfb5b1d64582cb7d42a7fb93cb882d3f")
        self.assertEqual(b.count(original), 1)
        self.assertIn(struct.pack("<I", 10_000_000), b)
        self.assertIn(struct.pack("<I", 10_000_000 - 1024), b)
        self.assertGreater(b.find(original), 0)
        self.assertGreater(b.find(EXE.name.encode("utf-16le")), 0)
        self.assertGreaterEqual(len(base64.b64decode(m["signature"], validate=True)), 256)

    @unittest.skipUnless(shutil.which("openssl"), "Requiere OpenSSL")
    def test_firma_del_manifiesto(self):
        exe = EXE.read_bytes()
        pe = struct.unpack_from("<I", exe, 60)[0]
        offset, total = struct.unpack_from("<II", exe, pe + 24 + 112 + 4 * 8)
        size, revision, tipo = struct.unpack_from("<IHH", exe, offset)
        self.assertEqual((revision, tipo), (0x200, 2))
        self.assertLessEqual(size, total)
        self.assertEqual(offset + total, len(exe))
        pem = ejecutar("openssl", "pkcs7", "-inform", "DER", "-print_certs",
                       entrada=exe[offset+8:offset+size])
        der = ejecutar("openssl", "x509", "-outform", "DER", entrada=pem)
        self.assertEqual(sha(der), FIRMA)
        pub = ejecutar("openssl", "x509", "-pubkey", "-noout", entrada=pem)
        m = json.loads((ROOT / "vidgem-windows.json").read_bytes())
        mensaje = f"VIDGEM PRO Windows x64\n{m['version']}\n{m['size']}\n{m['sha256']}\n".encode()
        with tempfile.TemporaryDirectory() as carpeta:
            clave = Path(carpeta) / "publica.pem"
            firma = Path(carpeta) / "firma.bin"
            clave.write_bytes(pub)
            firma.write_bytes(base64.b64decode(m["signature"], validate=True))
            verificador = ["openssl", "dgst", "-sha256", "-verify", clave, "-signature", firma]
            ejecutar(*verificador, entrada=mensaje)
            with self.assertRaises(subprocess.CalledProcessError):
                ejecutar(*verificador, entrada=mensaje+b"!")
            if shutil.which("osslsigncode"):
                certificado = Path(carpeta) / "editor.crt"
                certificado.write_bytes(ejecutar("openssl", "x509", entrada=pem))
                ejecutar("osslsigncode", "verify", "-CAfile", certificado, "-in", EXE)

if __name__ == "__main__":
    unittest.main()
