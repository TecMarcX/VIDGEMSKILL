"""Pruebas de entrega para Android. El nombre se mantiene por compatibilidad con el verificador de TecMarcX."""
from pathlib import Path
import hashlib
import json
import re
import shutil
import subprocess
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
APK = ROOT / "VIDGEM-PRO-1.1.1.apk"
FIRMA = "0e3cb0ed109d9e446e0a238de16d454b6509d6115fb7e38f3b2e728df4da9d8f"
APP = "com.techmarx.perfiles.studio"

class Android(unittest.TestCase):
    def test_actualizador(self):
        meta = json.loads((ROOT / "vidgem-pro.json").read_bytes())
        self.assertEqual(list(ROOT.glob("*.apk")), [APK])
        self.assertEqual(meta, dict(versionName="1.1.1", versionCode=39, size=APK.stat().st_size,
                                    sha256=hashlib.sha256(APK.read_bytes()).hexdigest()))
        self.assertEqual(APK.name, "VIDGEM-PRO-" + meta["versionName"] + ".apk")

    def test_contenido(self):
        with zipfile.ZipFile(APK) as z:
            self.assertIsNone(z.testzip())
            self.assertEqual(len(set(z.namelist())), len(z.namelist()))
            self.assertEqual(z.read("assets/LICENCIA-TecMarcX.txt"), (ROOT / "Licencia-VIDGEM-PRO.txt").read_bytes())
            self.assertEqual(json.loads(z.read("assets/AUTORIA.json"))["certificadoPublicoSHA256"], FIRMA)
            guia = z.read("assets/VIDGEMSKILL.md")
            self.assertTrue(5_000_000 < len(guia) <= 10_000_000)
            self.assertEqual(guia, (ROOT / "VIDGEMSKILL.md").read_bytes())
            self.assertIn(b"<!-- VIDGEMSKILL 1.1.0 -->", guia)
            self.assertFalse(any(n.lower().endswith((".p12", ".jks", ".pem", ".keystore")) for n in z.namelist()))
            dex = b"".join(z.read(f) for f in z.namelist() if re.fullmatch(r"classes\d*\.dex", f))
            self.assertIn((10_000_000).to_bytes(4, "little"), dex)
            for nombre in (b"Navigator;", b"ProfileAccounts;", b"AccountGuide;", b"BrowserSpaces;",
                           b"Slots;", b"MdTransfer;", b"GuideStore;", b"GuideDownloads;", b"vg_pair_index", b"VG_FIN_SKILL ", b"VG_LECTURA ",
                           b"LECTURA.txt", b"VIDGEM-PRO-Android/1.1.1", b"keepPending", b"positionConflict",
                           b"vidgem-pro.json", b"raw.githubusercontent.com/TecMarcX/VIDGEMSKILL/main/"):
                self.assertNotEqual(dex.find(nombre), -1, nombre)

    def test_guia_y_lectura_forman_un_par(self):
        with zipfile.ZipFile(APK) as z:
            guia = z.read("assets/VIDGEMSKILL.md")
            lectura = (ROOT / "assets" / "LECTURA.txt").read_bytes()
            huella = hashlib.sha256(guia).hexdigest().encode("ascii")
            self.assertTrue(lectura.endswith(b"<!-- VG_LECTURA 1.1.0 ORIGINAL " + huella + b" ACTIVOS 67 -->\n"))
            self.assertEqual(sum(linea.startswith(b"VG_EXTERNO ") for linea in lectura.splitlines()), 67)
            self.assertEqual(hashlib.sha256(lectura).hexdigest(),
                             "01fa2aa54f65879b22826def4c407b340f4b1ed471dfeca2aa66edbdb65d6e3e")

    @unittest.skipUnless(shutil.which("aapt"), "Requiere aapt del SDK de Android")
    def test_version_y_permisos(self):
        info = subprocess.check_output(["aapt", "dump", "badging", APK], text=True)
        self.assertIn("name='" + APP + "' versionCode='39' versionName='1.1.1'", info)
        self.assertIn("sdkVersion:'29'", info)
        self.assertIn("targetSdkVersion:'36'", info)
        permisos = re.findall(r"^uses-permission[^:]*: name='([^']+)'", info, re.M)
        self.assertCountEqual(permisos, ["android.permission.INTERNET",
                                         "android.permission.REQUEST_INSTALL_PACKAGES"])
        self.assertNotIn("application-debuggable", info)

    @unittest.skipUnless(shutil.which("apksigner"), "Requiere apksigner del SDK de Android")
    def test_firma(self):
        info = subprocess.check_output(["apksigner", "verify", "--verbose", "--print-certs", APK], text=True)
        self.assertIn("certificate SHA-256 digest: " + FIRMA, info)
        self.assertRegex(info, r"Verified using v3 scheme.*true")
        self.assertIn("Number of signers: 1", info)

if __name__ == "__main__":
    unittest.main()
