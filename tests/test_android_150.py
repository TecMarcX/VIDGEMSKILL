"""Offline checks for the signed VIDGEM PRO installer, including both animation tracks."""
import hashlib
from pathlib import Path
import re
import shutil
import subprocess
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
APK = ROOT / "VIDGEM-PRO-1.5.0.apk"


class Android150(unittest.TestCase):
    def setUp(self):
        self.apk = zipfile.ZipFile(APK)
        self.addCleanup(self.apk.close)

    def test_packaged_resources(self):
        manifest = hashlib.sha256()
        paths = self.apk.namelist()
        self.assertEqual(len(paths), len(set(paths)))
        for path in sorted(paths):
            self.assertFalse(path.lower().endswith((".zip", ".p12", ".jks", ".pem", ".keystore",
                                                    "contrasena.txt", ".smali", ".java", ".jsx")), path)
            if path not in ("classes.dex", "classes2.dex", "AndroidManifest.xml",
                            "res/layout/browser_toolbar.xml", "assets/VIDGEMSKILL.md",
                            "assets/i18n.json") and not path.startswith("META-INF/"):
                manifest.update(path.encode() + b"\0" + hashlib.sha256(self.apk.read(path)).digest())
        self.assertEqual(manifest.hexdigest(),
                         "4fb91f6e8be0629dac2742ca684762618c367e50cd26a0904a83e734960433ef")

    def test_neutral_default_theme_colors(self):
        code = self.apk.read("classes.dex")
        # Six-digit RGB strings in the signed APK, delimited by DEX length and NUL.
        colors = set(re.findall(rb"\x06([0-9a-f]{6})\x00", code))
        self.assertIn(b"Plata polar", code)
        self.assertLessEqual({b"080808", b"191919", b"ededed", b"c8c8c8", b"bcbcbc"}, colors)
        self.assertFalse(colors & {b"070b12", b"151e2c", b"f1f6ff", b"acccf4", b"5598ea"})
        # The optional blue theme remains available.
        self.assertLessEqual({b"060921", b"142153", b"d7e6ff", b"7eacff", b"467aff"}, colors)

    def test_static_background_and_distinct_themes(self):
        code = self.apk.read("classes.dex")
        for removed in ("Lcom/techmarx/perfiles/Light;", "Luz de fondo", "Background light", "10 themes unlocked"):
            self.assertNotIn(removed.encode(), code)
        self.assertNotIn(b"\x07Grafito\x00", code)
        self.assertIn(b"9 themes unlocked", code)

    def test_motion(self):
        for name, size, duration, loops in (("intro", (1080, 1350), 3400, 1), ("badge", (160, 160), 5000, 0)):
            with self.subTest(animation=name):
                data = self.apk.read(f"assets/motion/{name}.webp")
                self.assertEqual(data[:4], b"RIFF")
                self.assertEqual(int.from_bytes(data[4:8], "little") + 8, len(data))
                self.assertEqual(data[8:16], b"WEBPVP8X")
                self.assertEqual(tuple(int.from_bytes(data[i:i + 3], "little") + 1 for i in (24, 27)), size)
                pos, repeats, durations = 12, None, []
                encodings = set()
                while pos + 8 <= len(data):
                    tag = data[pos:pos + 4]
                    count = int.from_bytes(data[pos + 4:pos + 8], "little")
                    if tag == b"ANIM":
                        repeats = int.from_bytes(data[pos + 12:pos + 14], "little")
                    if tag == b"ANMF":
                        durations.append(int.from_bytes(data[pos + 20:pos + 23], "little"))
                        encodings.add(data[pos + 24:pos + 28])
                    pos += 8 + count + (count % 2)
                self.assertEqual(pos, len(data))
                self.assertEqual(repeats, loops)
                # Identical adjacent frames can be combined by the WebP encoder.
                self.assertGreaterEqual(len(durations), 72 if name == "intro" else 75)
                if name == "intro":
                    self.assertEqual(encodings, {b"VP8L"})
                self.assertGreater(min(durations), 0)
                self.assertAlmostEqual(sum(durations), duration, delta=2)

    def test_remote_and_coffee(self):
        code = self.apk.read("classes.dex")
        for s in ("antigravity.google.com", "remote_profiles", "seeded", "remote_read",
                  "Antigravity Remote", "2.5D en Helium Medium", "43 %", "57 %",
                  "Café con leche", "9 temas desbloqueados", "Regresar al tema anterior",
                  "Aunque no dones", "Logo animado", "Animación de entrada"):
            self.assertIn(s.encode(), code, s)

    @unittest.skipUnless(shutil.which("aapt"), "Requires Android SDK build-tools")
    def test_themed_launcher_artwork(self):
        tints = set()
        for i in range(1, 10):
            tree = subprocess.check_output(["aapt", "dump", "xmltree", APK,
                                            f"res/drawable/gem_{i}_front.xml"], text=True)
            self.assertIn("android:src(0x01010119)=@0x7f020004", tree)
            self.assertIn("android:tintMode(0x010103fb)=(type 0x10)0xe", tree)
            tint = re.search(r"android:tint\(0x01010121\)=\(type 0x1d\)(0x[0-9a-f]+)", tree).group(1)
            if i == 1:
                self.assertEqual(tint, "0xfff3dfc9")
            tints.add(tint)
        self.assertEqual(len(tints), 9)
