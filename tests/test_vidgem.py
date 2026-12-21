"""Run from the checkout with python3 -m unittest discover -s tests -v."""
import base64
import hashlib
import json
import math
from pathlib import Path
import re
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
MD = (ROOT / "VIDGEMSKILL.md").read_bytes()
SKILL = MD.decode("utf-8")
APK = ROOT / "VIDGEM-PRO-1.7.4.apk"


def example(heading, language, index=0):
    section = SKILL.split("### " + heading, 1)[1].split("\n### ", 1)[0]
    return re.findall(r"^```" + language + r"\n(.*?)^```$", section, re.M | re.S)[index]


# Exercise the published implementations directly, without maintaining a second copy.
helpers = {}
for title in ("Referencia mínima para recorte", "Prueba de borde", "Comprobación del reloj"):
    exec(compile(example(title, "python"), title, "exec"), helpers)


class Distribution(unittest.TestCase):
    def test_original_lines_in_order(self):
        with zipfile.ZipFile(ROOT / "VIDGEMSKILL-v0.0.4.zip") as archive:
            original = archive.read("VIDGEMSKILL.md").splitlines(keepends=True)
        self.assertEqual(len(original), 760)
        current = iter(MD.splitlines(keepends=True))
        for index, line in enumerate(original, start=1):
            self.assertIn(line, current, f"Original line {index} changed or removed")
        self.assertGreater(len(MD.splitlines()), len(original))

    def test_apk_and_plain_text(self):
        self.assertEqual((ROOT / "VIDGEMSKILL.txt").read_bytes(), MD)
        with zipfile.ZipFile(APK) as z:
            self.assertIsNone(z.testzip())
            self.assertEqual(z.read("assets/VIDGEMSKILL.md"), MD)
            self.assertEqual(z.read("assets/LICENCIA-TecMarcX.txt"),
                             (ROOT / "Licencia-VIDGEM-PRO.txt").read_bytes())
            self.assertFalse(any(p.lower().endswith((".p12", ".jks", ".keystore", ".pem"))
                                 for p in z.namelist()))
            topics = json.loads(z.read("assets/temas.json"))
            self.assertEqual(len(topics), 31)
            for topic in topics:
                self.assertIn(topic["target"], SKILL)

    def test_credits_and_distribution(self):
        link = f"https://github.com/TecMarcX/VIDGEMSKILL/releases/download/v0.0.5/{APK.name}"
        for doc in ("README.md", "index.html"):
            self.assertIn(link, (ROOT / doc).read_text(encoding="utf-8"))
        with zipfile.ZipFile(APK) as current, zipfile.ZipFile(ROOT / "VIDGEM-PRO-1.7.3.apk") as old:
            self.assertEqual(set(current.namelist()), set(old.namelist()))
            for path in old.namelist():
                if path not in {"AndroidManifest.xml", "classes.dex"} and not path.startswith("META-INF/"):
                    self.assertEqual(current.read(path), old.read(path), path)
            code = current.read("classes.dex")
            for value in ("Dar un café ☕", "Copiar dirección", "USDT (ERC20) · Ethereum · Binance",
                          "0x8ad2e67b81d55d8eee63e6f71dd3bfd33e67e3e3",
                          "https://api.github.com/repos/TecMarcX/VIDGEMSKILL/contents/VIDGEMSKILL.md"):
                self.assertIn(value.encode(), code, value)

    def test_sync_limits(self):
        self.assertNotIn(b"\0", MD)
        self.assertLessEqual(len(MD), 524288)
        encoded = base64.encodebytes(MD).decode("ascii")
        response = dict(type="file", encoding="base64", size=len(MD),
                        path="VIDGEMSKILL.md", content=encoded)
        self.assertLess(len(json.dumps(response)) + 4096, 819200)
        self.assertEqual(base64.b64decode(encoded), MD)

    def test_published_zip(self):
        with zipfile.ZipFile(ROOT / "VIDGEMSKILL-v0.0.5.zip") as archive:
            self.assertEqual(sorted(archive.namelist()),
                             ["LICENSE", "README.md", "VIDGEMSKILL.md", "index.html"])
            # The released ZIP retains its original docs, including the 1.7.3 links.
            archived_docs = {
                "README.md": "776116e4b006d1d958f5de338652233fb46a290c2da36028074b71eaf4e15249",
                "index.html": "aae5a3cdb33335b55a89de0eecf65a98c396722b780e709d33c6ce405e75c3d0",
            }
            for path, digest in archived_docs.items():
                self.assertEqual(hashlib.sha256(archive.read(path)).hexdigest(), digest)
            for path in ("LICENSE", "VIDGEMSKILL.md"):
                self.assertEqual(archive.read(path), (ROOT / path).read_bytes())

    def test_json_and_selected_prompt(self):
        title = "Ensayo A"
        payload = json.loads(example(title, "json"))
        ideas = json.loads(example(title, "json", 1))
        self.assertEqual(len(ideas), 3)
        self.assertEqual(len({i["eje"] for i in ideas}), 3)
        for item in ideas:
            self.assertEqual(set(item), {"tema", "enfoque", "eje"})
            self.assertTrue(6 <= len(item["tema"].split()) <= 18)
            self.assertLessEqual(len(item["enfoque"].split()), 24)
            self.assertTrue(2 <= len(item["eje"].split()) <= 5)
        fields = dict(line.split(": ", 1) for line in example(title, "text").splitlines())
        self.assertEqual(fields["TEMA"], ideas[0]["tema"])
        self.assertEqual(fields["ENFOQUE"], ideas[0]["enfoque"])
        self.assertEqual(fields["MOOD"], payload["gustos"])
        self.assertEqual(fields["DURACION"], payload["duracion_minima_en_segundos"] + "s a más")
        self.assertEqual(fields["Marca"], "sin marca de agua")

    def test_api_batch(self):
        batch = json.loads(example("Ensayo C", "json"))
        self.assertEqual(set(batch), {"perfil_2", "perfil_5"})
        for profile, ideas in batch.items():
            self.assertEqual(len(ideas), 3)
            for idea in ideas:
                fields = {"tema", "enfoque", "eje"}
                if profile == "perfil_5":
                    fields.add("referencia")
                    self.assertIs(type(idea["referencia"]), int)
                    self.assertIn(idea["referencia"], range(3))
                self.assertEqual(set(idea), fields)
                self.assertTrue(6 <= len(idea["tema"].split()) <= 18)
                self.assertLessEqual(len(idea["enfoque"].split()), 24)
                self.assertTrue(2 <= len(idea["eje"].split()) <= 5)

    def test_long_development(self):
        idea = json.loads(example("Ensayo D", "json"))
        self.assertEqual(set(idea), {"tema", "enfoque", "eje", "desarrollo_del_prompt"})
        self.assertTrue(100 <= len(idea["desarrollo_del_prompt"].split()) <= 150)

    def test_literals_survive(self):
        text = example("Ensayo B", "text")
        literal = text.split("Texto literal: ")[1].split(" · Ambiente:")[0]
        self.assertEqual(json.loads(literal), 'El cartel dice: "haz música".')
        self.assertIn("sin música", text.split("\nEXTRAS: ")[1])


class Animation(unittest.TestCase):
    def test_clipped_triangle_with_attributes(self):
        clip = helpers["recorta_z"]
        tri = [(0, 1, -1, 0), (1, 0, 3, 1), (-1, 0, 3, 1)]
        result = clip(tri, 1, 5)
        self.assertEqual(len(result), 4)
        self.assertEqual([p[3] for p in result if p[2] == 1], [.5, .5])
        self.assertEqual(clip(tri, 4, 5), [])
        self.assertEqual(clip(result, 1, 3), result)
        self.assertTrue(all(1 <= p[2] <= 2 for p in clip(tri, 1, 2)))
        self.assertEqual(clip([], 1, 2), [])

    def test_projection(self):
        project = helpers["proyecta_camara"]
        self.assertEqual(project((0, 0, 2), 1080, 1920, 90), (540, 960, .5))
        for depth in (1, 2, 4):
            x, y, iz = project((.5, .5, depth), 1080, 1920, 90)
            self.assertAlmostEqual(x - 540, 480 / depth)
            self.assertAlmostEqual(960 - y, 480 / depth)
            self.assertEqual(iz, 1 / depth)
        for z in (-1, 0, math.nan, math.inf):
            with self.assertRaises(ValueError):
                project((0, 0, z), 1080, 1920, 45)

    def test_sharp_blurred_and_double_edge(self):
        width = helpers["ancho_borde_10_90"]
        sharp = [0] * 6 + [255] * 6
        blurred = [0] * 4 + [32, 64, 128, 192, 224] + [255] * 4
        self.assertAlmostEqual(width(sharp), .8)
        self.assertAlmostEqual(width(sharp), width(sharp[::-1]))
        self.assertGreater(width(blurred) - width(sharp), 1)
        for bad in ([10] * 12, [0] * 5 + [200, 45] + [255] * 5,
                    [0, 255], [0] * 5 + [math.nan] + [255] * 5):
            with self.assertRaises(ValueError):
                width(bad)

    def test_global_clock(self):
        frame = helpers["cuadro_global"]
        anchor = helpers["verifica_ancla"]
        for fps in (30, 60):
            for seconds, expected in zip((1.6, 3.2, 4.8, 6.4), (48, 96, 144, 192)):
                pos = expected * fps // 30
                self.assertEqual(frame(seconds, fps), pos)
                for offset in range(-2, 3):
                    self.assertEqual(anchor(seconds, fps, pos + offset, fps * 8, pos - 10), offset)
        self.assertEqual(frame(3600, "30000/1001"), 107892)
        for impact, total, prep in ((51, 200, 38), (45, 200, 38), (48, 48, 38),
                                    (48, 200, 41), (48, 200, 35)):
            with self.assertRaises(ValueError):
                anchor(1.6, 30, impact, total, prep)
