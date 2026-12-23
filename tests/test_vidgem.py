"""Run from the checkout with python3 -m unittest discover -s tests -v."""
import base64
import hashlib
from io import BytesIO
import json
import math
from pathlib import Path
import re
import subprocess
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
MD = (ROOT / "VIDGEMSKILL.md").read_bytes()
SKILL = MD.decode("utf-8")
APK = ROOT / "VIDGEM-PRO-1.5.0.apk"


def historical_file(tag, path="VIDGEMSKILL.md"):
    return subprocess.check_output(["git", "show", f"{tag}:{path}"], cwd=ROOT)


V005 = historical_file("v0.0.5")
V008 = historical_file("v0.0.8")
V009 = historical_file("v0.0.9")


def example(heading, language, index=0):
    section = SKILL.split("### " + heading, 1)[1].split("\n### ", 1)[0]
    return re.findall(r"^```" + language + r"\n(.*?)^```$", section, re.M | re.S)[index]


# Exercise the published implementations directly, without maintaining a second copy.
helpers = {}
for title in ("Referencia mínima para recorte", "Prueba de borde", "Comprobación del reloj",
              "Verificación de líneas y anclajes", "Verificación de la lectura bajo la lupa",
              "Deriva entre voz e imagen",
              "Verificación de la composición", "QA visual cuadro a cuadro",
              "Verificación de cada acción", "Verificación de escenarios"):
    exec(compile(example(title, "python"), title, "exec"), helpers)


class SkillLayout(unittest.TestCase):
    # SHA-256 of the supplied manuscript: 0787b4f480e9dddc91f217d534884b6db39814b8e9482405e90244f135102302.
    # The expected digests below come from the unedited sections, joined with LF.
    def check_section(self, lines, expected):
        self.assertEqual(hashlib.sha256("\n".join(lines).encode()).hexdigest(), expected)

    def test_code_and_examples(self):
        blocks = re.findall(r"^ *```\w+\n.*?^ *```$", SKILL, re.M | re.S)
        self.assertEqual(len(blocks), 35)
        previous = re.findall(r"^ *```\w+\n.*?^ *```$", V009.decode(), re.M | re.S)
        self.assertEqual(len(previous), 32)
        # Only the walk and the neck geometry were revised. Other examples
        # (including the original timing and optical QA) survive verbatim.
        for block in previous:
            if "const stride =" not in block and "PLANTILLA CANÓNICA DE CUELLO" not in block:
                self.assertIn(block, blocks)
        blocks = previous
        checks = [b for b in blocks if re.search(r"def verifica_(lineas|deriva|lupa)\(", b)
                  or b.startswith("```tsx\n// Tarjeta 2.5D con canto extruido continuo")]
        self.assertEqual(len(checks), 4)
        blocks = [b for b in blocks if b not in checks]
        self.assertEqual(blocks, re.findall(r"^ *```\w+\n.*?^ *```$", V008.decode(), re.M | re.S))
        self.assertEqual(len(blocks), 28)
        # Keep checking the original examples against their original digest.
        additions = [b for b in blocks if b.startswith("```sculta")
                     or "def verifica_cobertura_final(" in b]
        self.assertEqual(len(additions), 2)
        blocks = [b for b in blocks if b not in additions]
        self.assertEqual(len(blocks), 26)
        self.check_section(blocks, "e17ac1c03d3d7353cf11799ab8e07dba9858113e3dbc2fca1616807c54538d96")

    def test_pillars_and_controls(self):
        for count, start, end, digest in (
            (13, "Tu prioridad absoluta se sostiene", "## Cascada de renderizado",
             "a9f487a812a75832a792c68d1c76549d5402db7dda52f9430fe304eeb792ac55"),
            (38, "Marca `FAIL` inmediato si falla cualquiera", "### Comprobaciones del control 33",
             "2d2db195d998dcfa340a5072ca76c8237531d1ee68a9a9bbcc311651a2e4be53"),
        ):
            with self.subTest(count=count):
                section = SKILL.split(start, 1)[1].split(end, 1)[0]
                numbers = [int(n) for n in re.findall(r"^(\d+)\. ", section, re.M)]
                self.assertEqual(numbers, list(range(1, count + 1)))
                lines = [s for s in section.splitlines() if re.match(r"^(?:\d+\. | +\- )", s)]
                self.check_section(lines, digest)

    def test_regression_examples(self):
        section = SKILL.split("### Otros casos de regresión de la entrada", 1)[1]
        section = section.split("## Plantilla opcional de encargo", 1)[0]
        rows = [line for line in section.splitlines()
                if line.startswith("| ") and not line.startswith(("| Entrada ", "| ---"))]
        self.assertEqual(len(rows), 52)
        self.check_section(rows, "3783cc8efa8c9047c6844146c4540db307e4f2be9fd321308de196652ffb9aa7")

    def test_tables_are_contiguous(self):
        tables = re.findall(r"(?:^\| [^\n]+\|\n)+", SKILL, re.M)
        self.assertEqual(len(tables), 64)
        for block in tables:
            rows = block.splitlines()
            with self.subTest(header=rows[0]):
                self.assertGreaterEqual(len(rows), 3)
                self.assertRegex(rows[1], r"^\|(?: :?-{3,}:? \|)+$")
                for row in rows:
                    cells = re.split(r"(?<!\\)\|", row[1:-1])
                    self.assertEqual(len(cells), rows[0].count("|") - 1)
                    self.assertTrue(all(c.strip() for c in cells))


class Distribution(unittest.TestCase):
    def test_v005_preserves_v004_lines_in_order(self):
        original = historical_file("v0.0.4").splitlines(keepends=True)
        self.assertEqual(len(original), 760)
        current = iter(V005.splitlines(keepends=True))
        for index, line in enumerate(original, start=1):
            self.assertIn(line, current, f"Original line {index} changed or removed")
        self.assertGreater(len(V005.splitlines()), len(original))

    def test_v008_preserved_in_order(self):
        self.assertEqual(len(V008.splitlines()), 2554)
        current = iter(V009.splitlines(keepends=True))
        for index, line in enumerate(V008.splitlines(keepends=True), start=1):
            self.assertIn(line, current, f"v0.0.8 line {index} changed or removed")

    def test_apk_and_skill_downloads(self):
        self.assertFalse((ROOT / "VIDGEMSKILL.txt").exists())
        self.assertFalse(list(ROOT.glob("VIDGEMSKILL-*.zip")))
        self.assertFalse(list(ROOT.glob("*.html")))
        with zipfile.ZipFile(APK) as z:
            self.assertIsNone(z.testzip())
            # The offline fallback must match the release asset byte for byte.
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
        link = f"https://github.com/TecMarcX/VIDGEMSKILL/releases/download/v0.0.10/{APK.name}"
        self.assertIn(link, (ROOT / "README.md").read_text(encoding="utf-8"))
        self.assertEqual(list(ROOT.glob("VIDGEM-PRO-*.apk")), [APK])
        with zipfile.ZipFile(APK) as current:
            # Preserve the original assets and logo, apart from the two updated texts.
            resources = hashlib.sha256()
            for path in sorted(current.namelist()):
                if path in ("assets/i18n.json", "assets/VIDGEMSKILL.md"):
                    continue
                if ((path.startswith("assets/") and not path.startswith("assets/motion/"))
                        or path == "res/drawable-nodpi/vidgem_pro.png"):
                    resources.update(path.encode() + b"\0" + hashlib.sha256(current.read(path)).digest())
            self.assertEqual(resources.hexdigest(),
                             "20d0c2087444c6d2b8bc1624d2c57528be3c83569f068a3004c76f9f613d794b")
            code = current.read("classes.dex")
            for value in ("Dar un café ☕", "Copiar dirección", "USDT · Ethereum (ERC20)",
                          "Dirección de Binance · Solo red ERC20",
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
        # The already published skill includes the documentation from the 1.7.5 release.
        snapshot = historical_file("v0.0.8", "VIDGEMSKILL-v0.0.8.zip")
        self.assertEqual(hashlib.sha256(snapshot).hexdigest(),
                         "496be967364c59cf1696928c56b92e5ee3300d276e8cebc250f0cadd7d842cbf")
        with zipfile.ZipFile(BytesIO(snapshot)) as archive:
            self.assertEqual(sorted(archive.namelist()),
                             ["LICENSE", "README.md", "VIDGEMSKILL.md", "index.html"])
            self.assertEqual(archive.read("LICENSE"), (ROOT / "LICENSE").read_bytes())
            self.assertEqual(hashlib.sha256(archive.read("VIDGEMSKILL.md")).hexdigest(),
                             "173ecb03579f1a251bec37ec9ff47c56dc95062a7c653884a917080d585fc4d8")
            for path in ("README.md", "index.html"):
                self.assertIn(b"VIDGEM-PRO-1.7.5.apk", archive.read(path))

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
        for fps in (30, 45, 60):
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

    def test_line_anchors_in_motion(self):
        verify = helpers["verifica_lineas"]
        tip, dot = ("demanda", "punta"), ("demanda", "dato")
        for f in range(90):
            p = (260 + f / 3, 550 - f / 2)
            plan = {tip: p, dot: p}
            self.assertEqual(verify(f, plan, {tip: p, dot: (p[0] + 1, p[1])})[dot], 1)
        self.assertEqual(verify(90, {tip: None}, {tip: None}), {})
        shifted = (p[0] + 0.8, p[1] + 0.8)
        for seen in ({tip: p}, {tip: None, dot: p}, {tip: p, dot: (math.nan, 0)},
                     {tip: shifted, dot: shifted}, {**plan, ("extra", "eje"): p}):
            with self.subTest(seen=seen), self.assertRaises(ValueError):
                verify(89, plan, seen)
        apart = {tip: (p[0] - 0.75, p[1]), dot: (p[0] + 0.75, p[1])}
        with self.assertRaisesRegex(ValueError, "separación"):
            verify(89, plan, apart, uniones=[(tip, dot)])
        with self.assertRaises(ValueError):
            verify(89, plan, apart, tolerancia=0)

    def test_lens_tracks_the_entire_spoken_value(self):
        verify = helpers["verifica_lupa"]
        value, unit = ("total", "43"), ("total", "%")
        parts = {value: [(22, 25), (32, 30)], unit: [(33, 25), (37, 30)]}
        seen = {f: (30, 30, 10, parts) for f in range(30, 60)}
        self.assertEqual(verify(30, 60, parts.keys(), seen), 30)
        for bad in ({value: parts[value]}, {**parts, unit: [(41, 31)]},
                    {("otra fila", "43"): parts[value], unit: parts[unit]}):
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, "Cuadro 45"):
                verify(30, 60, parts.keys(), {**seen, 45: (30, 30, 10, bad)})
        for missing in (30, 45, 59):
            with self.assertRaises(ValueError):
                verify(30, 60, parts.keys(), {f: v for f, v in seen.items() if f != missing})

    def test_drift_across_cuts_and_inside_a_clip(self):
        check = helpers["verifica_deriva"]
        plan = dict(inicio=1, corte=5, dato=9, giro=12, final=15)
        for fps in (30, 45, 60):
            total = fps * 16
            visual = {k: s * fps for k, s in plan.items()}
            self.assertEqual(check(plan, plan.copy(), visual, fps, total)[1], [])
            self.assertIsNone(check(plan, None, visual, fps, total)[0]["dato"][1])
            for sign in (-1, 1):
                drift = dict(visual, corte=5*fps+sign, dato=9*fps+sign, giro=12*fps+2*sign)
                rows, warnings = check(plan, plan.copy(), drift, fps, total)
                self.assertIn(("V-A", fps, 12*fps, 2*sign), warnings)
                self.assertEqual(rows["final"][3]["V-A"], 0)
                with self.assertRaisesRegex(ValueError, "dato"):
                    check(plan, plan.copy(), dict(visual, dato=9*fps+3*sign), fps, total)
                with self.assertRaisesRegex(ValueError, "V-A"):
                    check(plan, dict(plan, dato=9-2*sign/fps), dict(visual, dato=9*fps+2*sign), fps, total)
                with self.assertRaises(ValueError):
                    check(plan, dict(plan, dato=9+4*sign/fps), dict(visual, dato=9*fps+4*sign), fps, total)
            for audio, video in (({}, visual), (plan, {}), (dict(plan, extra=2), visual)):
                with self.assertRaises(ValueError):
                    check(plan, audio, video, fps, total)
            with self.assertRaises(ValueError):
                check(plan, plan.copy(), dict(visual, corte=5*fps+2), fps, total, margen=1)

    def test_mixed_technique_and_word_timing(self):
        verify = helpers["verifica_composicion"]
        plan = dict(id="entrega", inicio=0, fin=60, lectura=[5, 55], escala="accion",
                    tecnica="2D+3D", foco="mano", apoyos=["ficha", "bandeja"],
                    respuesta="la ficha se frena", enfasis={"e": ["palabra", "ficha", 1.0]})
        seen = dict(plan, incidencias=[], enfasis={"e": ["palabra", "ficha", 37, 45, 52, 55]})
        self.assertEqual(verify([plan], [seen], 45, 60), (1, 1))
        with self.assertRaisesRegex(ValueError, "45 fps"):
            verify([plan], [seen], 30, 60)
        for change in (dict(apoyos=["bandeja"]), dict(tecnica="3D"), dict(lectura=[7, 55]),
                       dict(incidencias=["mano tapada"]), dict(enfasis={}),
                       dict(enfasis={"e": ["palabra", "ficha", 37, 48, 52, 55]})):
            with self.subTest(change=change), self.assertRaises(ValueError):
                verify([plan], [dict(seen, **change)], 45, 60)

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
