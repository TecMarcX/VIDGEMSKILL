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
with zipfile.ZipFile(ROOT / "VIDGEMSKILL-v0.0.5.zip") as previous:
    V005 = previous.read("VIDGEMSKILL.md")


def example(heading, language, index=0):
    section = SKILL.split("### " + heading, 1)[1].split("\n### ", 1)[0]
    return re.findall(r"^```" + language + r"\n(.*?)^```$", section, re.M | re.S)[index]


# Exercise the published implementations directly, without maintaining a second copy.
helpers = {}
for title in ("Referencia mínima para recorte", "Prueba de borde", "Comprobación del reloj",
              "Verificación de la composición", "QA visual cuadro a cuadro",
              "Verificación de cada acción", "Verificación de escenarios"):
    exec(compile(example(title, "python"), title, "exec"), helpers)


class SkillLayout(unittest.TestCase):
    # SHA-256 of the supplied manuscript: 986f120db7b0b2f3de6d9895b406261edef5548495a24c460f1b078935e114ce.
    # The expected digests below come from the unedited sections, joined with LF.
    def check_section(self, lines, expected):
        self.assertEqual(hashlib.sha256("\n".join(lines).encode()).hexdigest(), expected)

    def test_code_and_examples(self):
        blocks = re.findall(r"^ *```\w+\n.*?^ *```$", SKILL, re.M | re.S)
        self.assertEqual(len(blocks), 22)
        self.check_section(blocks, "b27ae9aa91fdfd92d2cbae8537b2932c56f792256202838704b2d4b48f40c811")

    def test_pillars_and_controls(self):
        for count, start, end, digest in (
            (13, "Tu prioridad absoluta se sostiene", "## Cascada de renderizado",
             "a9f487a812a75832a792c68d1c76549d5402db7dda52f9430fe304eeb792ac55"),
            (38, "Marca `FAIL` inmediato si falla cualquiera", "### Comprobaciones del control 33",
             "a0002c483d7eeb449e2db1161df2348dc7976b5ee0df258c279b2c062aa25f16"),
        ):
            with self.subTest(count=count):
                section = SKILL.split(start, 1)[1].split(end, 1)[0]
                numbers = [int(n) for n in re.findall(r"^(\d+)\. ", section, re.M)]
                self.assertEqual(numbers, list(range(1, count + 1)))
                lines = [s for s in section.splitlines() if re.match(r"^(?:\d+\. | +\- )", s)]
                self.check_section(lines, digest)

    def test_regression_examples(self):
        section = SKILL.split("### Otros casos de regresión de la entrada", 1)[1]
        section = section.split("## Lectura de referencias audiovisuales", 1)[0]
        rows = []
        for group in section.split("#### ")[1:]:
            title, body = group.split("\n", 1)
            for line in body.splitlines():
                if line.startswith("| ") and not line.startswith(("| Entrada ", "| ---")):
                    # Restore the shared prefix for the seven entries under this heading.
                    if title == "Acciones en 3D":
                        line = line.replace("| «", "| En 3D «", 1)
                    rows.append(line)
        self.assertEqual(len(rows), 43)
        self.check_section(rows, "856b8eaa2d9ef1aa431b1c0570f4717d91710fd8c40b537f95316d5378b9e0a7")

    def test_tables_are_contiguous(self):
        tables = re.findall(r"(?:^\| [^\n]+\|\n)+", SKILL, re.M)
        self.assertEqual(len(tables), 37)
        for block in tables:
            rows = block.splitlines()
            with self.subTest(header=rows[0]):
                self.assertGreaterEqual(len(rows), 3)
                self.assertRegex(rows[1], r"^\|(?: :?-{3,}:? \|)+$")
                for row in rows:
                    self.assertEqual(row.count("|"), rows[0].count("|"))
                    self.assertTrue(all(c.strip() for c in row[1:-1].split("|")))


class Distribution(unittest.TestCase):
    def test_v005_preserves_v004_lines_in_order(self):
        with zipfile.ZipFile(ROOT / "VIDGEMSKILL-v0.0.4.zip") as archive:
            original = archive.read("VIDGEMSKILL.md").splitlines(keepends=True)
        self.assertEqual(len(original), 760)
        current = iter(V005.splitlines(keepends=True))
        for index, line in enumerate(original, start=1):
            self.assertIn(line, current, f"Original line {index} changed or removed")
        self.assertGreater(len(V005.splitlines()), len(original))

    def test_apk_and_plain_text(self):
        self.assertEqual((ROOT / "VIDGEMSKILL.txt").read_bytes(), MD)
        with zipfile.ZipFile(APK) as z:
            self.assertIsNone(z.testzip())
            # The signed 1.7.4 bundle ships v0.0.5. Its updater downloads the current MD.
            self.assertEqual(z.read("assets/VIDGEMSKILL.md"), V005)
            self.assertEqual(z.read("assets/LICENCIA-TecMarcX.txt"),
                             (ROOT / "Licencia-VIDGEM-PRO.txt").read_bytes())
            self.assertFalse(any(p.lower().endswith((".p12", ".jks", ".keystore", ".pem"))
                                 for p in z.namelist()))
            topics = json.loads(z.read("assets/temas.json"))
            self.assertEqual(len(topics), 31)
            for topic in topics:
                self.assertIn(topic["target"], SKILL)

    def test_credits_and_distribution(self):
        link = f"https://github.com/TecMarcX/VIDGEMSKILL/releases/download/v0.0.6/{APK.name}"
        for doc in ("README.md", "index.html"):
            self.assertIn(link, (ROOT / doc).read_text(encoding="utf-8"))
        self.assertEqual(list(ROOT.glob("VIDGEM-PRO-*.apk")), [APK])
        with zipfile.ZipFile(APK) as current:
            # Preserve the baseline resources without distributing a second installer.
            resources = hashlib.sha256()
            for path in sorted(current.namelist()):
                if path not in {"AndroidManifest.xml", "classes.dex"} and not path.startswith("META-INF/"):
                    resources.update(path.encode() + b"\0" + hashlib.sha256(current.read(path)).digest())
            self.assertEqual(resources.hexdigest(),
                             "a5170f25e2ef0f00ff9d38a538b886cd6912d1b5789d724f3ed021a65bc44716")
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
        with zipfile.ZipFile(ROOT / "VIDGEMSKILL-v0.0.6.zip") as archive:
            self.assertEqual(sorted(archive.namelist()),
                             ["LICENSE", "README.md", "VIDGEMSKILL.md", "index.html"])
            for path in archive.namelist():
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

    def test_mixed_technique_and_word_timing(self):
        verify = helpers["verifica_composicion"]
        plan = dict(id="entrega", inicio=0, fin=60, lectura=[5, 55], escala="accion",
                    tecnica="2D+3D", foco="mano", apoyos=["ficha", "bandeja"],
                    respuesta="la ficha se frena", enfasis={"e": ["palabra", "ficha", 1.0]})
        seen = dict(plan, incidencias=[], enfasis={"e": ["palabra", "ficha", 22, 30, 49, 55]})
        self.assertEqual(verify([plan], [seen], 30, 60), (1, 1))
        for change in (dict(apoyos=["bandeja"]), dict(tecnica="3D"), dict(lectura=[7, 55]),
                       dict(incidencias=["mano tapada"]), dict(enfasis={}),
                       dict(enfasis={"e": ["palabra", "ficha", 22, 33, 49, 55]})):
            with self.subTest(change=change), self.assertRaises(ValueError):
                verify([plan], [dict(seen, **change)], 30, 60)

    def test_action_and_location(self):
        actions = helpers["verifica_guion_3d"]
        locations = helpers["verifica_escenarios_3d"]
        units = ["ajusta la bicicleta", "la prueba"]
        plan = [
            dict(id="a", sujeto="mecánica", accion="ajusta", resultado="cadena tensa",
                 inicio=0, fin=30, segundo=0.5, origen=units[0], lugar="taller"),
            dict(id="b", sujeto="mecánica", accion="pedalea", resultado="bici en marcha",
                 inicio=30, fin=60, segundo=1.5, origen=units[1], lugar="pista", despues_de=["a"]),
        ]
        seen = [dict(p, hito=h, prueba=[h - 5, h, h + 5]) for p, h in zip(plan, (15, 45))]
        route = [(0, 30, "taller", "banco"), (30, 60, "pista", "curva")]
        self.assertEqual(actions(plan, seen, [], 30, 60), 2)
        self.assertEqual(locations(units, plan, seen, route, 0, 60), 2)
        with self.assertRaises(ValueError):
            actions(plan, seen[:1], [], 30, 60)
        with self.assertRaises(ValueError):
            actions(plan, seen, ["sustituto"], 30, 60)
        for wrong in ((31, 60, "pista", "curva"), (30, 60, "pista", "banco")):
            with self.subTest(wrong=wrong), self.assertRaises(ValueError):
                locations(units, plan, seen, [route[0], wrong], 0, 60)

    def test_frame_cadence_and_flashes(self):
        verify = helpers["verifica_senal_3d"]
        frames = [(i, i / 30, y, 0, 0) for i, y in enumerate((0, 2, 0, 15))]
        self.assertEqual(verify(frames, 4, 30, 1, 10), [(2, 0), (3, 15)])
        for bad in (frames[:3], frames[1:], [*frames[:3], (3, 2 / 30, 2, 0, 0)]):
            with self.assertRaises(ValueError):
                verify(bad, 4, 30, 1, 10)
