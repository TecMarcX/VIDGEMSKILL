"""Release invariants for the skill, optional Sculta sample and public Android binary."""
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
APK = ROOT / "VIDGEM-PRO-1.5.0.apk"
CURRENT = (ROOT / "VIDGEMSKILL.md").read_bytes()
TEXT = CURRENT.decode("utf-8")
SCULTA = TEXT.split("### Sculta como motor opcional", 1)[1].split("\n### ", 1)[0]
CERTIFICATE = "0e3cb0ed109d9e446e0a238de16d454b6509d6115fb7e38f3b2e728df4da9d8f"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class Release(unittest.TestCase):
    def test_v007_preserved_in_order(self):
        old = subprocess.check_output(["git", "show", "v0.0.7:VIDGEMSKILL.md"], cwd=ROOT)
        self.assertEqual(hashlib.sha256(old).hexdigest(),
                         "19fe3726cc025d497a60392bba60e0ac4381dea6ce54af0afdce94c6a6caa38d")
        self.assertEqual(len(old.splitlines()), 2384)
        # The v0.0.11 reorganization changes reading order. Check the last
        # append-only release here and compare the reorganized text separately.
        previous = subprocess.check_output(["git", "show", "v0.0.9:VIDGEMSKILL.md"], cwd=ROOT)
        lines = iter(previous.splitlines(keepends=True))
        for i, line in enumerate(old.splitlines(keepends=True), 1):
            self.assertIn(line, lines, f"v0.0.7 line {i} changed or missing")
        self.assertGreater(len(CURRENT.splitlines()), len(old.splitlines()))

    def test_post_render_scope(self):
        final = TEXT.split("### Fase 4 ·", 1)[1].split("## Referencias", 1)[0]
        for rule in ("100 % de la última exportación", "cuadro 0", "audio completo",
                     "Rehaz las partes defectuosas", "exporta de nuevo", "morfología",
                     "huecos", "último cuadro", "revisión incompleta", "verifica_cobertura_final"):
            self.assertIn(rule, final)
        self.assertLess(final.index("QA final integral"), final.index("Inspección del cierre"))
        self.assertIn("0 ERRORS / 100% PASS", final)

    def test_sculta_links_and_sums(self):
        urls = re.findall(r"\[(sculta-[^\]]+)\]\((https://[^)]+)\) \| `([0-9a-f]{64})`", SCULTA)
        self.assertEqual(len(urls), 5)
        self.assertEqual(len({d for _, _, d in urls}), 5)
        self.assertEqual({x for x, _, _ in urls}, {
            "sculta-linux-x86_64-musl.tar.gz", "sculta-linux-aarch64-musl.tar.gz",
            "sculta-macos-aarch64.tar.gz", "sculta-macos-x86_64.tar.gz",
            "sculta-windows-x86_64.zip"})
        for filename, url, sha in urls:
            self.assertEqual(url, "https://github.com/wrong-nebula/sculta/releases/download/v0.4.7/" + filename)
            if os.environ.get("SCULTA_ARCHIVES"):
                self.assertEqual(digest(Path(os.environ["SCULTA_ARCHIVES"]) / filename), sha)
        self.assertIn("sculta inspect", SCULTA)
        self.assertIn("Omite la descarga", SCULTA)

    @unittest.skipUnless(os.environ.get("SCULTA_BIN"), "Set SCULTA_BIN to a verified Sculta 0.4.7 CLI")
    def test_optional_sculta_smoke(self):
        binary = Path(os.environ["SCULTA_BIN"]).resolve(strict=True)
        example = re.search(r"^```sculta\n(.*?)^```$", SCULTA, re.M | re.S).group(1)
        with TemporaryDirectory() as work:
            def run(*args):
                p = subprocess.run([binary, *args], check=True, cwd=work, timeout=45,
                                   capture_output=True, text=True)
                return p.stdout + p.stderr

            self.assertIn("sculta 0.4.7", run("--version"))
            path = Path(work)
            (path / "pieza.sculta").write_text(example, encoding="utf-8")
            run("eval", "--strict", "--out", "pieza.glb", "--render", "pieza.png", "pieza.sculta")
            self.assertEqual((path / "pieza.glb").read_bytes()[:4], b"glTF")
            self.assertEqual((path / "pieza.png").read_bytes()[:8], b"\x89PNG\r\n\x1a\n")
            info = run("inspect", "pieza.glb")
            for item in ("V=256 F=512", "WT=ok NM=0 B=0", "size=[0.80,0.80,0.12]"):
                self.assertIn(item, info)


class AndroidPackage(unittest.TestCase):
    def setUp(self):
        self.apk = zipfile.ZipFile(APK)
        self.addCleanup(self.apk.close)
        self.words = json.loads(self.apk.read("assets/i18n.json"))

    def test_preserved_assets(self):
        # The 1.7.4 originals, other than its older Markdown fallback.
        fingerprint = hashlib.sha256()
        for name in sorted(self.apk.namelist()):
            if name.count("/") == 1 and name.startswith("assets/") and name not in (
                    "assets/i18n.json", "assets/VIDGEMSKILL.md"):
                fingerprint.update(name.encode() + b"\0" + hashlib.sha256(self.apk.read(name)).digest())
        self.assertEqual(fingerprint.hexdigest(),
                         "ef0899cddda8dd129b176fc65457322facc2f736a24dacd7f968e001b8c6803e")
        self.assertEqual(len(self.apk.namelist()), len(set(self.apk.namelist())))
        self.assertFalse(any(x.startswith("lib/") for x in self.apk.namelist()))
        self.assertFalse(any(x.lower().endswith((".key", ".pfx", ".java", ".smali", ".jks", ".pem"))
                             for x in self.apk.namelist()))

    def test_locales_and_aliases(self):
        self.assertGreaterEqual(len(self.words), 750)
        for key, values in self.words.items():
            self.assertEqual(len(values), 3, key)
            self.assertTrue(all(v.strip() for v in values), key)
        for key in ("Tema rápido", "Orquestar escenas", "Dar un café ☕", "Copiar dirección",
                    "Iniciar sesión en Google", "Iniciar sesión en TikTok",
                    "Copiar prompt y abrir Gemini", "Usar recomendación", "Intensidad 3D"):
            self.assertIn(key, self.words)
        aliases = TEXT.split("### Lectura de VIDGEM PRO 1.7.5", 1)[1].split("\n### ", 1)[0]
        for key in ("TEMA", "DURACION", "MOOD", "ENFOQUE", "EXTRAS", "Marca", "REGIÓN",
                    "CATEGORÍA", "TIPO DE TEMA", "RAREZA", "PUNTO DE PARTIDA",
                    "EXTENSIÓN DEL DESARROLLO", "Sin voz", "Emergente", "sin 3D",
                    "escena completa en 3D ", "sutil", "moderado", "marcado", "inmersivo"):
            for value in [key, *self.words[key]]:
                self.assertIn(value.strip(), aliases)
        sequence, = (key for key in self.words if key.startswith("ORQUESTACIÓN DE ESCENAS\n"))
        for text in [sequence, *self.words[sequence]]:
            self.assertIn(text.splitlines()[0], aliases)

    def test_topic_shapes_and_voice_ids(self):
        spanish = json.loads(self.apk.read("assets/temas.json"))
        self.assertEqual(len({topic["id"] for topic in spanish}), 31)
        for index, locale in enumerate(("en", "ru", "pt")):
            root = f"assets/{locale}/"
            topics = json.loads(self.apk.read(root + "temas.json"))
            self.assertEqual(len(topics), len(spanish))
            groups = Counter(t["group"] for t in topics if t["id"] != "otro")
            self.assertEqual(sorted(groups.values()), [5] * 6)
            for a, b in zip(spanish, topics):
                for key in ("id", "icon"):
                    self.assertEqual(a[key], b[key])
                for key in ("title", "group", "target", "recipe", "example"):
                    self.assertTrue(b[key].strip(), (locale, b["id"], key))
                self.assertEqual(len(b["cues"]), 9)
                self.assertTrue(all(x.strip() for x in b["cues"]))
                self.assertEqual(len(b["axes"]), 2)
                for axis in b["axes"]:
                    self.assertEqual(len(axis["levels"]), 4)
                    self.assertTrue(all(x.strip() for x in axis["levels"]))
                self.assertEqual(len(b["toggles"]), 2)
                self.assertTrue(all(x["name"] and x["text"] for x in b["toggles"]))
            for filename, count in (("estudio.tsv", 30), ("otras-voces.tsv", 2002)):
                def voices(path):
                    return [s.split("\t") for s in self.apk.read(path).decode("utf-8").splitlines()]
                base = voices("assets/" + filename)
                translated = voices(root + filename)
                self.assertEqual(len(base), count)
                self.assertEqual(len(translated), count)
                for a, b in zip(base, translated):
                    self.assertEqual(a[:3] + a[4:], b[:3] + b[4:])
                    self.assertEqual(b[3], self.words[a[3]][index] if a[3] else "")

    def test_manual_flow_and_social_routes(self):
        code = self.apk.read("classes.dex")
        for label in ("Mi firma", "Asistencia de Android", "GeminiAssist", "android.accessibilityservice",
                      "com.google.android.youtube", "com.zhiliaoapp.musically"):
            self.assertNotIn(label.encode(), code, label)
        for label in ("android.support.customtabs.extra.SEND_TO_EXTERNAL_HANDLER",
                      "androidx.browser.customtabs.extra.INITIAL_NAVIGATION_CAN_LEAVE_BROWSER",
                      "setDataDirectorySuffix", "https://www.tiktok.com/", "https://accounts.google.com/AddSession",
                      "tiktokstudio/upload", "https://www.youtube.com/", "com.android.chrome",
                      "Copiar prompt y abrir Gemini", "Toca + en Gemini", "Sin voz",
                      "ESP (LAT)", "ENG (USA)", "Русский", "Português (BR)"):
            self.assertIn(label.encode(), code, label)
        manifest = self.apk.read("AndroidManifest.xml")
        for i in range(1, 9):
            self.assertIn(f":tt{i}".encode("utf-16le"), manifest)
        self.assertNotIn("BIND_ACCESSIBILITY_SERVICE".encode("utf-16le"), manifest)

    @unittest.skipUnless(shutil.which("apksigner"), "Requires Android SDK build-tools")
    def test_certificate(self):
        result = subprocess.check_output(["apksigner", "verify", "--print-certs", APK], text=True)
        self.assertIn("certificate SHA-256 digest: " + CERTIFICATE, result)

    @unittest.skipUnless(shutil.which("aapt"), "Requires Android SDK build-tools")
    def test_android_manifest(self):
        info = subprocess.check_output(["aapt", "dump", "badging", APK], text=True)
        self.assertIn("name='com.techmarx.perfiles.studio' versionCode='26' versionName='1.5.0'", info)
        self.assertIn("sdkVersion:'29'", info)
        self.assertIn("targetSdkVersion:'36'", info)
        self.assertEqual(re.findall(r"^uses-permission: name='([^']+)'", info, re.M),
                         ["android.permission.INTERNET", "android.permission.REQUEST_INSTALL_PACKAGES"])
        # aapt badging omits launcher aliases. Check the actual launcher filters and icons.
        tree = subprocess.check_output(["aapt", "dump", "xmltree", APK, "AndroidManifest.xml"], text=True)
        entries = tree.split("E: activity-alias ")[1:]
        self.assertEqual(len(entries), 10)
        self.assertEqual(tree.count('"android.intent.category.LAUNCHER" (Raw:'), 10)
        icons = []
        for i, entry in enumerate(entries):
            name = "MainActivity" if i == 0 else f"Icon{i}"
            self.assertIn(f'android:name(0x01010003)="com.techmarx.perfiles.{name}"', entry)
            self.assertIn('android:targetActivity(0x01010202)="com.techmarx.perfiles.EntryActivity"', entry)
            self.assertIn("android.intent.action.MAIN", entry)
            self.assertIn("android.intent.category.LAUNCHER", entry)
            self.assertIn("android:exported(0x01010010)=(type 0x12)0xffffffff", entry)
            state = "0xffffffff" if i == 0 else "0x0"
            self.assertIn(f"android:enabled(0x0101000e)=(type 0x12){state}\n", entry)
            icon = re.search(r"android:icon\(0x01010002\)=@(0x[0-9a-f]+)", entry).group(1)
            self.assertIn(f"android:roundIcon(0x0101052c)=@{icon}", entry)
            icons.append(icon)
        # An upgraded installation may have its old launcher component enabled.
        self.assertEqual(icons[9], icons[0])
        self.assertEqual(len(set(icons)), 9)

