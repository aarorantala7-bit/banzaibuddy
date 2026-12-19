"""Comprehensive unit tests for BanzaiBuddy."""

from __future__ import annotations

import ast
import os
import random
import tempfile
import time
import unittest
from pathlib import Path

from banzaibuddy import content, mascot, physics, tts

REPO_ROOT = Path(__file__).resolve().parent.parent
PKG_DIR = REPO_ROOT / "banzaibuddy"

FORBIDDEN_IMPORTS = {
    "socket",
    "urllib",
    "http",
    "requests",
    "httpx",
    "aiohttp",
    "ftplib",
    "smtplib",
    "webbrowser",
    "winreg",
    "subprocess",
    "shutil",
    "ssl",
}


class TestHarmlessGuarantee(unittest.TestCase):
    """Ensure zero network, registry, subprocess, or persistence imports exist."""

    def test_no_forbidden_imports_in_package(self) -> None:
        py_files = list(PKG_DIR.rglob("*.py")) + [REPO_ROOT / "main.py"]
        self.assertGreaterEqual(len(py_files), 6)
        for path in py_files:
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        top = alias.name.split(".")[0]
                        self.assertNotIn(
                            top,
                            FORBIDDEN_IMPORTS,
                            f"Forbidden import '{alias.name}' in {path}",
                        )
                elif isinstance(node, ast.ImportFrom) and node.module:
                    top = node.module.split(".")[0]
                    self.assertNotIn(
                        top,
                        FORBIDDEN_IMPORTS,
                        f"Forbidden from-import '{node.module}' in {path}",
                    )


class TestContentPools(unittest.TestCase):
    def test_content_pool_sizes(self) -> None:
        self.assertGreaterEqual(len(content.CURSED_JOKES), 15)
        self.assertGreaterEqual(len(content.TERRIBLE_LIFE_ADVICE), 15)
        self.assertGreaterEqual(len(content.BAD_SONGS), 5)
        self.assertGreaterEqual(len(content.GREETINGS), 3)

    def test_chaos_levels_and_voice_presets(self) -> None:
        for lvl in ("Chill", "Unhinged", "Full Cursed"):
            self.assertIn(lvl, content.CHAOS_LEVELS)
            cfg = content.get_chaos_config(lvl)
            self.assertLess(cfg.idle_min_s, cfg.idle_max_s)
            self.assertIn(lvl, content.IDLE_QUIPS)
            self.assertGreaterEqual(len(content.IDLE_QUIPS[lvl]), 4)
            expr = content.pick_random_expression(lvl, random.Random(42))
            self.assertIn(expr, mascot.EXPRESSIONS)

        for preset in ("Classic Bonzi", "Chipmunk", "Demon", "Slow Robot"):
            self.assertIn(preset, content.VOICE_PRESETS)
            p, r = content.VOICE_PRESETS[preset]
            self.assertEqual(p, tts.clamp_pitch(p))
            self.assertEqual(r, tts.clamp_rate(r))

    def test_songs_have_valid_expressions(self) -> None:
        for song in content.BAD_SONGS:
            self.assertGreaterEqual(len(song), 3)
            for line, _pd, _rd, expr in song:
                self.assertTrue(line.strip())
                self.assertIn(expr, mascot.EXPRESSIONS)


class TestTTSEngine(unittest.TestCase):
    def test_clamping_and_xml_escaping(self) -> None:
        self.assertEqual(tts.clamp_pitch(99), 10)
        self.assertEqual(tts.clamp_pitch(-42), -10)
        self.assertEqual(tts.clamp_rate(15), 10)
        self.assertEqual(tts.clamp_rate(-15), -10)

        xml = tts.build_sapi_xml('5 < 10 & "banana" > 0', pitch=50)
        self.assertEqual(
            xml,
            '<pitch absmiddle="10">5 &lt; 10 &amp; "banana" &gt; 0</pitch>',
        )

    def test_duration_estimation(self) -> None:
        slow = tts.estimate_duration_seconds("hello world banana test", rate=-6)
        fast = tts.estimate_duration_seconds("hello world banana test", rate=6)
        self.assertGreater(slow, fast)

    def test_fallback_speak_and_cancel(self) -> None:
        ctrl = tts.TTSController(pitch=3, rate=10, force_fallback=True)
        try:
            started = []
            done = []
            ctrl.speak(
                "banana",
                on_start=lambda: started.append(True),
                on_done=lambda: done.append(True),
            )
            deadline = time.monotonic() + 3.0
            while not done and time.monotonic() < deadline:
                time.sleep(0.05)
            self.assertTrue(started)
            self.assertTrue(done)
            self.assertFalse(ctrl.is_speaking)

            # Test rapid cancel
            ctrl.speak(" ".join(["banana"] * 40), rate=-10)
            time.sleep(0.1)
            ctrl.stop_speaking()
            time.sleep(0.15)
            self.assertFalse(ctrl.is_speaking)
        finally:
            ctrl.shutdown()


class TestMascotRenderer(unittest.TestCase):
    def test_all_expressions_and_mouths_render(self) -> None:
        self.assertEqual(len(mascot.EXPRESSIONS), 5)
        for expr in mascot.EXPRESSIONS:
            for mouth in mascot.MOUTH_FRAMES:
                img = mascot.render_mascot(
                    expression=expr,
                    mouth=mouth,
                    pupil_left=(3.0, -2.0),
                    pupil_right=(-4.0, 2.5),
                    jitter=(2, -1),
                )
                self.assertEqual(img.mode, "RGBA")
                self.assertEqual(img.size, (mascot.PET_WIDTH, mascot.PET_HEIGHT))
                # Ensure non-empty alpha channel
                bbox = img.getbbox()
                self.assertIsNotNone(bbox)

    def test_chromakey_and_tray_icon(self) -> None:
        rgba = mascot.render_mascot(expression="banana", mouth="wide")
        rgb = mascot.composite_for_chromakey(rgba)
        self.assertEqual(rgb.mode, "RGB")
        self.assertEqual(rgb.getpixel((0, 0)), mascot.CHROMAKEY_RGB)

        icon = mascot.create_tray_icon(64)
        self.assertEqual(icon.size, (64, 64))
        self.assertEqual(icon.mode, "RGBA")

        with tempfile.TemporaryDirectory() as tmp:
            ico_path = os.path.join(tmp, "banzaibuddy.ico")
            mascot.save_ico(ico_path)
            self.assertTrue(os.path.exists(ico_path))
            self.assertGreater(os.path.getsize(ico_path), 500)


class TestWanderPhysics(unittest.TestCase):
    def test_bounds_clamping_and_bouncing(self) -> None:
        wc = physics.WanderController(
            screen_w=800,
            screen_h=600,
            pet_w=220,
            pet_h=230,
            margin=16,
            x=400,
            y=300,
            rng=random.Random(123),
        )
        for _ in range(400):
            x, y = wc.step(0.05, chaos_level="Full Cursed")
            self.assertGreaterEqual(x, wc.min_x)
            self.assertLessEqual(x, wc.max_x)
            self.assertGreaterEqual(y, wc.min_y)
            self.assertLessEqual(y, wc.max_y)

    def test_pause_states_stop_movement(self) -> None:
        wc = physics.WanderController(800, 600, 220, 230, x=200, y=200, rng=random.Random(7))
        wc.frozen = True
        pos0 = wc.int_position()
        for _ in range(50):
            self.assertEqual(wc.step(0.05, chaos_level="Full Cursed"), pos0)

        wc.frozen = False
        wc.dragging = True
        for _ in range(50):
            self.assertEqual(wc.step(0.05, chaos_level="Full Cursed"), pos0)

        wc.dragging = False
        wc.speaking = True
        for _ in range(50):
            self.assertEqual(wc.step(0.05, chaos_level="Full Cursed"), pos0)


if __name__ == "__main__":
    unittest.main()
