"""Integration tests for the timing and complete-export examples in the skill.

The generated MP4 is a small calibration target. Its geometry and pulse times
are known exactly. These assertions cover the signals in that fixture only.
"""
from array import array
from copy import deepcopy
import hashlib
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
import wave

SOURCE = (Path(__file__).resolve().parents[1] / "VIDGEMSKILL.md").read_text(encoding="utf-8")
EXAMPLES = {}
for name in ("Verificación de la composición", "Comprobación de la cadencia fija",
             "Comprobación del reloj de todas las técnicas",
             "Comprobación de la cobertura de la última exportación"):
    section = SOURCE.split("### " + name, 1)[1]
    program = re.search(r"^```python\n(.*?)^```$", section, re.M | re.S).group(1)
    exec(compile(program, name, "exec"), EXAMPLES)

coverage = EXAMPLES["verifica_cobertura_final"]
controls = ("posición", "contacto", "sincronía")


def log(digest, start, end, events, defects=()):
    return dict(sha256=digest, inicio=start, fin=end, indices=list(range(start, end)),
                controles=controls, hitos=events, fallos=list(defects),
                evidencia=f"Inspección de [{start},{end})")


def review(digest, evidence, defects=()):
    return dict(sha256=digest, revisado=True, evidencia=evidence, fallos=list(defects))


class Coverage(unittest.TestCase):
    def setUp(self):
        sha = "a" * 64
        self.args = dict(sha256=sha, previstos=10, decodificados=10,
                         tramos=[log(sha, 0, 5, ["A"]), log(sha, 4, 9, ["B"]),
                                 log(sha, 8, 10, ["C"])],
                         hitos=["A", "B", "C"], controles=controls,
                         audio=review(sha, "0..10"), cierre=review(sha, "8..10"))

    def test_overlap_and_unordered_segments(self):
        self.args["tramos"].reverse()
        self.assertEqual(coverage(**self.args), 10)

    def test_single_frame_blind_spots(self):
        for index in range(10):
            with self.subTest(frame=index):
                args = deepcopy(self.args)
                args["tramos"] = [log(args["sha256"], 0, 10, args["hitos"])]
                # Duplicate a neighbour so the total count stays correct.
                args["tramos"][0]["indices"][index] = (index + 1) % 10
                with self.assertRaises(ValueError):
                    coverage(**args)

    def test_failure_anywhere_blocks_delivery(self):
        for row in range(3):
            for field, value in [("sha256", "b" * 64), ("fallos", ["pulso tarde"]),
                                 ("controles", controls[:-1]), ("evidencia", ""),
                                 ("indices", []), ("hitos", []), ("inicio", -1)]:
                with self.subTest(row=row, field=field):
                    args = deepcopy(self.args)
                    args["tramos"][row][field] = value
                    with self.assertRaises(ValueError):
                        coverage(**args)
        for key in ("cierre", "audio"):
            for field, value in [("revisado", False), ("sha256", "c" * 64),
                                 ("fallos", ["clic"]), ("evidencia", "")]:
                with self.subTest(key=key, field=field):
                    args = deepcopy(self.args)
                    args[key][field] = value
                    with self.assertRaises(ValueError):
                        coverage(**args)

    def test_truncation_holes_and_missing_events(self):
        sha = self.args["sha256"]
        for overrides in [dict(decodificados=9), dict(tramos=[]), dict(controles=[]),
                          dict(tramos=[log(sha, 0, 5, ["A", "B", "C"]), log(sha, 6, 10, [])]),
                          dict(tramos=[log(sha, 0, 9, ["A", "B", "C"])]),
                          dict(tramos=[log(sha, 0, 11, ["A", "B", "C"])]),
                          dict(hitos=["A", "B", "C", "D"])]:
            with self.subTest(case=overrides), self.assertRaises(ValueError):
                coverage(**{**self.args, **overrides})

    def test_timing_boundaries(self):
        for fps in (45, 60):
            n = 90 * fps
            self.assertEqual(EXAMPLES["cuadro_global"](90, fps), n)
            for f in (0, 2 * fps, n // 2, n - 2, n - 1):
                self.assertEqual(EXAMPLES["verifica_ancla"](f / fps, fps, f, n), 0)
            with self.assertRaises(ValueError):
                EXAMPLES["verifica_ancla"](90, fps, n - 1, n)
            for offset in (-3, 3):
                with self.assertRaises(ValueError):
                    EXAMPLES["verifica_ancla"](2, fps, fps * 2 + offset, n)


WIDTH, HEIGHT, HZ, LENGTH = 144, 256, 48000, 8
BEATS = (1, 4, 7)


def encode(folder, fps, damaged):
    """Produce a moving two-piece joint, a sync flash and a reference sound."""
    file = folder / ("error.mp4" if damaged else "repaired.mp4")
    samples = array("h", [0]) * (HZ * LENGTH)
    for second in BEATS:
        for i in range(HZ // 10):
            samples[second * HZ + i] = int(14000 * math.sin(2 * math.pi * 880 * i / HZ))
    if damaged:
        samples[HZ // 12] = 30000
    if sys.byteorder != "little":
        samples.byteswap()
    with wave.open(str(folder / "audio.wav"), "wb") as wav:
        wav.setparams((1, 2, HZ, 0, "NONE", ""))
        wav.writeframes(samples.tobytes())
    n = LENGTH * fps
    times = []
    with (folder / "frames.gray").open("wb") as raw:
        for f in range(n):
            times.append((f, fps, f / fps))
            frame = bytearray([20]) * (WIDTH * HEIGHT)
            x = 46 + round(19 * math.sin(math.pi * f / fps))
            gap = 12 if damaged and f in (0, n // 2, n - 2, n - 1) else 0
            for y in range(120, 136):
                start = y * WIDTH + x
                frame[start:start + 30] = bytes([195]) * 30
                end = start + 30 + gap
                frame[end:end + 16] = bytes([245]) * 16
            if f in [b * fps + (3 if damaged and b == 1 else 0) for b in BEATS]:
                for y in range(16, 32):
                    start = y * WIDTH + 64
                    frame[start:start + 16] = bytes([245]) * 16
            raw.write(frame)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray",
                    "-s", f"{WIDTH}x{HEIGHT}", "-framerate", str(fps), "-i", folder / "frames.gray",
                    "-i", folder / "audio.wav", "-c:v", "libx264", "-threads", "2", "-crf", "15",
                    "-pix_fmt", "yuv420p", "-video_track_timescale", "90000",
                    "-c:a", "aac", "-b:a", "160k", file], check=True)
    return file, times


def inspect(file, fps, times):
    sha = hashlib.sha256(file.read_bytes()).hexdigest()
    data = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames", "-show_frames",
        "-show_entries", "stream=avg_frame_rate,time_base,nb_read_frames,duration_ts:"
        "frame=best_effort_timestamp", "-of", "json", file]))
    n = LENGTH * fps
    planes = [{"tecnica": "3D" if fps == 45 else "2.5D"}]
    total = EXAMPLES["verifica_cadencia_fija"](planes, data["streams"][0], data["frames"], n, times)
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", file, "-map", "0:v:0",
                                   "-fps_mode", "passthrough", "-pix_fmt", "gray", "-f", "rawvideo", "-"])
    audio = array("h")
    audio.frombytes(subprocess.check_output(["ffmpeg", "-v", "error", "-i", file, "-map", "0:a:0",
                                             "-f", "s16le", "-ac", "1", "-ar", str(HZ), "-"]))
    if sys.byteorder != "little":
        audio.byteswap()
    if len(raw) != total * WIDTH * HEIGHT or not HZ * LENGTH <= len(audio) < HZ * LENGTH + 1024:
        raise ValueError("Unexpected decoded length")
    # Scan every sample, including leading and trailing silence.
    onsets, clicks = [], []
    for i, value in enumerate(audio):
        if abs(value) < 4000:
            continue
        second = i // HZ
        if second in BEATS and i % HZ <= HZ // 10 + 4:
            if len(onsets) < BEATS.index(second) + 1:
                onsets.append(i / HZ)
        else:
            clicks.append(i)
    if len(onsets) != len(BEATS):
        raise ValueError("Missing pulse")
    flash, gaps, visited = [], [], []
    for frame in range(total):
        base = frame * WIDTH * HEIGHT
        row = base + 128 * WIDTH
        active = [x for x in range(WIDTH) if raw[row + x] > 110]
        expected = 46 + round(19 * math.sin(math.pi * frame / fps))
        if active != list(range(expected, expected + 46)):
            gaps.append(frame)
        if raw[base + 24 * WIDTH + 72] > 128:
            flash.append(frame)
        visited.append(frame)
    if len(flash) != len(BEATS):
        raise ValueError("Missing flash")
    off = []
    for onset, target in zip(onsets, flash):
        try:
            EXAMPLES["verifica_ancla"](onset, fps, target, total)
        except ValueError:
            off.append(target)
    segments = []
    for start in range(0, n, fps):
        end = start + fps
        item = log(sha, start, end, [f for f in flash if start <= f < end],
                   [f for f in gaps + off if start <= f < end])
        item["indices"] = visited[start:end]
        segments.append(item)
    result = dict(sha256=sha, previstos=n, decodificados=total, tramos=segments,
                  hitos=[beat * fps for beat in BEATS], controles=controls,
                  audio=review(sha, f"{len(audio)} samples", clicks),
                  cierre=review(sha, f"{n - 5 * fps}..{n - 1}", [f for f in gaps if f >= n - 5 * fps]))
    return result, gaps, off, clicks


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "Requires FFmpeg and ffprobe")
class EncodedMedia(unittest.TestCase):
    def test_detect_repair_and_recheck_whole_export(self):
        for fps in (45, 60):
            with self.subTest(fps=fps), TemporaryDirectory() as tmp:
                folder = Path(tmp)
                n = LENGTH * fps
                bad, gaps, off, clicks = inspect(*self.arguments(folder, fps, True))
                self.assertEqual(gaps, [0, n // 2, n - 2, n - 1])
                self.assertEqual(off, [fps + 3])
                self.assertTrue(clicks)
                with self.assertRaises(ValueError):
                    coverage(**bad)
                fixed, gaps, off, clicks = inspect(*self.arguments(folder, fps, False))
                self.assertEqual((gaps, off, clicks), ([], [], []))
                self.assertNotEqual(bad["sha256"], fixed["sha256"])
                self.assertEqual(coverage(**fixed), n)
                # A good segment from the previous export still invalidates the new review.
                fixed["tramos"][2] = bad["tramos"][2]
                with self.assertRaises(ValueError):
                    coverage(**fixed)

    @staticmethod
    def arguments(folder, fps, damaged):
        path, times = encode(folder, fps, damaged)
        return path, fps, times

