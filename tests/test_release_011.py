"""Regression checks for VIDGEMSKILL v0.0.11 and its signed Android distribution."""
from collections import Counter
import hashlib
import json
from math import ceil, hypot
from pathlib import Path
import re
import shutil
import subprocess
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
MD = (ROOT / "VIDGEMSKILL.md").read_text(encoding="utf-8")
APK = ROOT / "VIDGEM-PRO-1.5.0.apk"
CHECKS = {}
for section in ("Ajuste de la lupa", "Verificación de la lectura bajo",
                "Verificación de los apoyos", "Comprobación del reloj",
                "Deriva entre voz", "Auditoría de hitos por frase"):
    block = MD.split("# " + section, 1)[1]
    code = re.search(r"^```python\n(.*?)^```$", block, re.M | re.S).group(1)
    exec(compile(code, section, "exec"), CHECKS)


class Reading(unittest.TestCase):
    def test_navigation(self):
        self.assertIn("**Versión publicada v0.0.11.**", MD[:1200])
        titles = re.findall(r"^#+ (.*)$", MD, re.M)
        anchors = Counter(re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-") for h in titles)
        for link in re.findall(r"\]\(#([^)]+)\)", MD):
            self.assertEqual(anchors[link], 1, link)
        examples = MD.index("## Biblioteca de ejemplos condicionales")
        self.assertLess(MD.index("### Selección de modelos por necesidad"), MD.index("## Lectura del encargo"))
        self.assertGreater(examples, MD.index("### Fase 4"))
        for name in ("#### Modelado 3D de exteriores", "#### Cuadro de referencias · Modelado",
                     "### Ensayo A", "### Otros casos de regresión"):
            self.assertGreater(MD.index(name), examples)

    def test_old_headings_and_examples(self):
        previous = subprocess.check_output(["git", "show", "v0.0.9:VIDGEMSKILL.md"], cwd=ROOT).decode()
        headings = re.findall(r"^#+ .*$", previous, re.M)
        self.assertFalse(set(headings) - set(MD.splitlines()))
        self.assertEqual(len(headings), 206)
        # Preserve all unchanged material even though sections now move as groups.
        missing = Counter(previous.splitlines()) - Counter(MD.splitlines())
        # Pin the exact reviewed delta. This permits moving groups, but dropping
        # even a single additional example, rule or line of code fails the check.
        changed = sorted(line for line in missing.elements() if line.strip())
        self.assertEqual(len(changed), 68)
        self.assertEqual(hashlib.sha256("\n".join(changed).encode()).hexdigest(),
                         "0ac9868848d873b3a0fc1975db315b2428920f395b160e9f2b2dcc1713722a5d")
        for snippet in re.findall(r"^```python\n(.*?)^```$", MD, re.M | re.S):
            compile(snippet, "VIDGEMSKILL.md", "exec")


class Motion(unittest.TestCase):
    def test_word_fits_from_first_frame(self):
        boxes = [(410, 800, 610, 850), (330, 800, 690, 850), (390, 800, 630, 850)]
        radius, centers = CHECKS["prepara_lupa"](boxes, 1.44, 10, 8, (60, 80, 960, 1800))
        self.assertEqual(radius, ceil(hypot(360, 50) * 1.44 / 2 + 10))
        word = "esquizofrenia"
        parts = list(enumerate(word))
        frames = {}
        for f, ((x, y), (left, top, right, bottom)) in enumerate(zip(centers, boxes)):
            step = (right - left) / len(word)
            ink = {key: [(x + 1.44 * (left + (key[0] + i) * step - x), y + 1.44 * (v - y))
                         for i in (0, 1) for v in (top, bottom)] for key in parts}
            frames[f] = x, y, radius, ink
        self.assertEqual(CHECKS["verifica_lupa"](0, 3, parts, frames), 3)
        # The middle still reads "sofren" while both ends are clipped.
        x, y, _, ink = frames[1]
        frames[1] = x, y, 145, ink
        with self.assertRaises(ValueError):
            CHECKS["verifica_lupa"](0, 3, parts, frames)
        with self.assertRaises(ValueError):
            CHECKS["prepara_lupa"]([(50, 200, 400, 260)], 1.44, 8, 10, (60, 0, 960, 1920))

    def test_contacts_in_motion(self):
        check = CHECKS["verifica_apoyos"]
        # Camera motion projects a fixed footprint onto a different pixel per frame.
        plan = {f: {"L": (110 + f, 900)} for f in range(45)}
        plan[22]["R"] = (290, 900)
        observed = {f: dict(v) for f, v in plan.items()}
        self.assertEqual(check(0, 45, plan, observed), 45)
        for wrong in ({"L": (132, 900)}, {"L": (134, 900), "R": (290, 900)},
                      {"L": (132, 900), "R": (float("nan"), 900)}, {}):
            with self.subTest(wrong=wrong), self.assertRaises(ValueError):
                check(0, 45, plan, {**observed, 22: wrong})
        del observed[21]
        with self.assertRaises(ValueError):
            check(0, 45, plan, observed)

    @unittest.skipUnless(shutil.which("node"), "Needs Node to exercise the TypeScript trajectory")
    def test_foot_trajectory(self):
        snippet = re.search(r"^```ts\n(function huella\(.*?)^```$", MD, re.M | re.S).group(1)
        js = snippet.replace(": number", "") + """
console.log(JSON.stringify(Array.from({length: 31}, (_, f) => huella(f, 5, 25, 100, 180, 400, 20))));
"""
        frames = json.loads(subprocess.check_output(["node", "-e", js], text=True))
        self.assertTrue(all(f == dict(x=100, y=400, enApoyo=True) for f in frames[:6]))
        self.assertTrue(all(f == dict(x=180, y=400, enApoyo=True) for f in frames[25:]))
        self.assertTrue(all(not f["enApoyo"] and f["y"] < 400 for f in frames[6:25]))
        self.assertEqual(frames[15], dict(x=140, y=380, enApoyo=False))
        self.assertTrue(all(a["x"] <= b["x"] for a, b in zip(frames, frames[1:])))
        self.assertLess(frames[6]["x"] - frames[5]["x"], 1)
        self.assertLess(frames[25]["x"] - frames[24]["x"], 1)

    def test_phrase_on_both_clocks(self):
        rows = re.findall(r"^\| `(F1\.\w)` [^|]+\| ([\d,]+) \| (\d+) / (\d+) \|", MD, re.M)
        self.assertEqual(len(rows), 6)
        master = {key: float(t.replace(",", ".")) for key, t, _, _ in rows}
        ids = list(master)
        check = CHECKS["verifica_frase"]
        for fps in (45, 60):
            visible = {key: int(a if fps == 60 else b) for key, _, a, b in rows}
            end = 5 * fps
            data, warnings = CHECKS["verifica_deriva"](master, master, visible, fps, end)
            self.assertFalse(warnings)
            self.assertTrue(all(m == a == v for m, a, v, _ in data.values()))
            self.assertEqual(check(0, end, fps, ids, ids, data), 6)
            for invalid in (ids[1:], ids[::-1], ids + ids[:1]):
                with self.assertRaises(ValueError):
                    check(0, end, fps, ids, invalid, data)
            with self.assertRaises(ValueError):
                check(0, end, fps, ids[::5], ids[::5], data)
            shifted = dict(visible)
            shifted[ids[3]] += 3
            with self.assertRaises(ValueError):
                CHECKS["verifica_deriva"](master, master, shifted, fps, end)


class Distribution(unittest.TestCase):
    def test_release_assets(self):
        changes = (ROOT / "CAMBIOS.md").read_text(encoding="utf-8")
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        prefix = "https://github.com/TecMarcX/VIDGEMSKILL/releases/download/v0.0.11/"
        for name in ("README.md", "VIDGEMSKILL.md", APK.name):
            self.assertIn(prefix + name, changes)
            self.assertIn(hashlib.sha256((ROOT / name).read_bytes()).hexdigest(), changes)
        self.assertIn("v0.0.11", readme)
        self.assertIn("](CAMBIOS.md)", readme)
        self.assertNotIn("releases/download/v0.0.10/", readme + changes)

    def test_signed_update_channel(self):
        data = json.loads((ROOT / "vidgem-pro.json").read_text())
        self.assertEqual(data, dict(versionName="1.5.0", versionCode=26,
                                    size=APK.stat().st_size, sha256=hashlib.sha256(APK.read_bytes()).hexdigest()))
        with zipfile.ZipFile(APK) as z:
            code = z.read("classes2.dex")
            for token in ("https://raw.githubusercontent.com/TecMarcX/VIDGEMSKILL/main/",
                          "vidgem-pro.json", "VIDGEMSKILL PRO/", "getPackageArchiveInfo",
                          "getApkContentsSigners", "SHA-256", "getLongVersionCode",
                          "android.intent.action.VIEW", "is_pending", "owner_package_name",
                          json.loads(z.read("assets/AUTORIA.json"))["certificadoPublicoSHA256"]):
                self.assertIn(token.encode(), code, token)
            self.assertNotIn(b"android.permission.MANAGE_EXTERNAL_STORAGE", code)

    def test_profile_controls(self):
        with zipfile.ZipFile(APK) as z:
            code = z.read("classes.dex")
            translations = json.loads(z.read("assets/i18n.json"))
            for label in ("Actualizar MD", "Actualizar app", "Iniciar sesión en Google",
                          "Actualización verificada", "Instalar", "Más tarde"):
                self.assertEqual(len(translations[label]), 3)
                self.assertIn(label.encode(), code + z.read("classes2.dex"), label)
            for old in ("Adjuntar MD", "Agregar cuenta de Google", "android.support.customtabs.extra.ACTION_BUTTON_BUNDLE"):
                self.assertNotIn(old.encode(), code, old)
            toolbar = z.read("res/layout/browser_toolbar.xml")
            self.assertIn("Actualizar MD".encode("utf-8"), toolbar)
            self.assertIn("Todos los perfiles".encode("utf-8"), toolbar)
            self.assertNotIn("TikTok".encode("utf-8"), toolbar)
