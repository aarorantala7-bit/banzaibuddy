"""BanzaiBuddy Windows desktop pet application (Tkinter + Pillow + pystray + SAPI)."""

from __future__ import annotations

import random
import sys
import threading
import time
import tkinter as tk
from tkinter import ttk
from typing import Optional

from PIL import ImageTk

from .content import (
    CHAOS_LEVELS,
    VOICE_PRESETS,
    get_chaos_config,
    pick_advice,
    pick_german_line,
    shake_amplitude,
    should_speak_german,
    pick_greeting,
    pick_idle_quip,
    pick_joke,
    pick_random_expression,
    pick_song,
)
from .mascot import (
    CHROMAKEY_HEX,
    EXPRESSIONS,
    MOUTH_FRAMES,
    PET_HEIGHT,
    PET_WIDTH,
    composite_for_chromakey,
    create_tray_icon,
    render_mascot,
)
from .physics import WanderController
from .tts import TTSController, clamp_pitch, clamp_rate

try:
    import pystray  # type: ignore
except Exception:  # pragma: no cover - headless Linux fallback
    pystray = None


def _comic_font(size: int = 11, bold: bool = False) -> tuple:
    family = "Comic Sans MS" if sys.platform == "win32" else "Comic Neue"
    return (family, size, "bold") if bold else (family, size)


class SpeechBubbleWindow:
    """Classic yellow Comic Sans speech bubble floating above BanzaiBuddy."""

    BG_FILL = "#FFF7B2"
    BORDER = "#1C140D"
    TEXT_COLOR = "#1A120B"

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.win = tk.Toplevel(root)
        self.win.overrideredirect(True)
        self.win.attributes("-topmost", True)
        self.win.configure(bg=CHROMAKEY_HEX)
        try:
            self.win.attributes("-transparentcolor", CHROMAKEY_HEX)
        except tk.TclError:
            pass

        self.canvas = tk.Canvas(
            self.win,
            bg=CHROMAKEY_HEX,
            highlightthickness=0,
            bd=0,
        )
        self.canvas.pack()
        self.visible = False
        self.width = 260
        self.height = 110
        self._hide_after_id: Optional[str] = None
        self.win.withdraw()

    def bind_quit(self, callback) -> None:
        self.win.bind("<Escape>", lambda _e: callback())
        self.win.bind("<Control-q>", lambda _e: callback())
        self.win.bind("<Control-Q>", lambda _e: callback())

    def show(self, text: str, pet_x: int, pet_y: int) -> None:
        if self._hide_after_id is not None:
            try:
                self.root.after_cancel(self._hide_after_id)
            except tk.TclError:
                pass
            self._hide_after_id = None

        self.canvas.delete("all")
        max_text_w = 248
        pad_x = 16
        pad_y = 12
        tail_h = 18

        tmp_id = self.canvas.create_text(
            0,
            0,
            text=text,
            font=_comic_font(11, bold=True),
            width=max_text_w,
            anchor="nw",
        )
        bbox = self.canvas.bbox(tmp_id) or (0, 0, 120, 32)
        self.canvas.delete(tmp_id)

        text_w = max(90, bbox[2] - bbox[0])
        text_h = max(24, bbox[3] - bbox[1])
        box_w = text_w + pad_x * 2
        box_h = text_h + pad_y * 2
        self.width = box_w + 8
        self.height = box_h + tail_h + 8

        self.canvas.config(width=self.width, height=self.height)
        x0, y0, x1, y1 = 4, 4, box_w + 4, box_h + 4
        r = 14

        # Rounded rectangle + speech tail polygon
        pts = [
            x0 + r, y0,
            x1 - r, y0,
            x1, y0,
            x1, y0 + r,
            x1, y1 - r,
            x1, y1,
            x1 - r, y1,
            (x0 + x1) // 2 + 16, y1,
            (x0 + x1) // 2 + 2, y1 + tail_h,
            (x0 + x1) // 2 - 8, y1,
            x0 + r, y1,
            x0, y1,
            x0, y1 - r,
            x0, y0 + r,
            x0, y0,
        ]
        self.canvas.create_polygon(
            pts,
            fill=self.BG_FILL,
            outline=self.BORDER,
            width=2.5,
            smooth=False,
        )
        self.canvas.create_text(
            x0 + pad_x,
            y0 + pad_y,
            text=text,
            font=_comic_font(11, bold=True),
            fill=self.TEXT_COLOR,
            width=max_text_w,
            anchor="nw",
        )

        self.visible = True
        self.reposition(pet_x, pet_y)
        self.win.deiconify()
        self.win.lift()

    def reposition(self, pet_x: int, pet_y: int) -> None:
        if not self.visible:
            return
        sw = self.root.winfo_screenwidth()
        bx = int(pet_x + (PET_WIDTH // 2) - (self.width // 2))
        bx = max(8, min(sw - self.width - 8, bx))
        by = int(pet_y - self.height + 10)
        if by < 8:
            by = int(pet_y + PET_HEIGHT - 8)
        self.win.geometry(f"{self.width}x{self.height}+{bx}+{by}")

    def schedule_hide(self, delay_ms: int = 2200) -> None:
        if self._hide_after_id is not None:
            try:
                self.root.after_cancel(self._hide_after_id)
            except tk.TclError:
                pass
        self._hide_after_id = self.root.after(delay_ms, self.hide)

    def hide(self) -> None:
        self._hide_after_id = None
        self.visible = False
        try:
            self.win.withdraw()
        except tk.TclError:
            pass


class BanzaiBuddyApp:
    """Main desktop pet controller."""

    def __init__(self) -> None:
        self.root = tk.Tk()
        self.root.title("BanzaiBuddy")
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.configure(bg=CHROMAKEY_HEX)
        try:
            self.root.attributes("-transparentcolor", CHROMAKEY_HEX)
        except tk.TclError:
            pass

        self.rng = random.Random()
        self.chaos_var = tk.StringVar(value="Unhinged")
        self.voice_var = tk.StringVar(value="Classic Bonzi")
        self.expression_var = tk.StringVar(value="smug")
        self.mute_var = tk.BooleanVar(value=False)
        self.freeze_var = tk.BooleanVar(value=False)

        pitch, rate = VOICE_PRESETS["Classic Bonzi"]
        self.tts = TTSController(pitch=pitch, rate=rate, muted=False)

        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        self.physics = WanderController(sw, sh, PET_WIDTH, PET_HEIGHT)

        px, py = self.physics.int_position()
        self.root.geometry(f"{PET_WIDTH}x{PET_HEIGHT}+{px}+{py}")

        self.canvas = tk.Canvas(
            self.root,
            width=PET_WIDTH,
            height=PET_HEIGHT,
            bg=CHROMAKEY_HEX,
            highlightthickness=0,
            bd=0,
        )
        self.canvas.pack()
        self._tk_img: Optional[ImageTk.PhotoImage] = None
        self._canvas_img_id = self.canvas.create_image(0, 0, anchor="nw")

        self.bubble = SpeechBubbleWindow(self.root)
        self.bubble.bind_quit(self.quit_app)

        # Animation state
        self._expression = "smug"
        self._mouth = "closed"
        self._pupil_left = (0.0, 0.0)
        self._pupil_right = (0.0, 0.0)
        self._drag_offset = (0, 0)
        self._last_tick = time.monotonic()
        self._next_idle_at = time.monotonic() + 18.0
        self._next_eye_twitch_at = time.monotonic() + 0.4
        self._next_mouth_flip_at = time.monotonic()
        self._alive = True
        self._tick_after_id: Optional[str] = None
        self._tray_icon = None

        self._build_context_menu()
        self._bind_events()
        self._start_tray_icon()
        self._render_frame()

        # Friendly cursed greeting shortly after launch
        self.root.after(450, lambda: self.say_line(pick_greeting(self.rng), expression="smug"))
        self._schedule_tick()

    def _build_context_menu(self) -> None:
        self.menu = tk.Menu(self.root, tearoff=0)
        self.menu.add_command(label="Tell a cursed joke", command=self.action_joke)
        self.menu.add_command(label="Terrible life advice", command=self.action_advice)
        self.menu.add_command(label="Sing a bad song", command=self.action_sing)
        self.menu.add_command(label="Say custom text...", command=self.action_custom_text)
        self.menu.add_command(label="Random German line", command=self.action_german)
        self.menu.add_separator()

        expr_menu = tk.Menu(self.menu, tearoff=0)
        for expr in EXPRESSIONS:
            label = expr.replace("_", " ").title()
            expr_menu.add_radiobutton(
                label=label,
                value=expr,
                variable=self.expression_var,
                command=lambda e=expr: self.set_expression(e),
            )
        self.menu.add_cascade(label="Expression", menu=expr_menu)

        chaos_menu = tk.Menu(self.menu, tearoff=0)
        for level in CHAOS_LEVELS:
            chaos_menu.add_radiobutton(
                label=level,
                value=level,
                variable=self.chaos_var,
                command=self._on_chaos_changed,
            )
        self.menu.add_cascade(label="Chaos level", menu=chaos_menu)

        voice_menu = tk.Menu(self.menu, tearoff=0)
        for preset in VOICE_PRESETS:
            voice_menu.add_radiobutton(
                label=preset,
                value=preset,
                variable=self.voice_var,
                command=lambda p=preset: self._apply_voice_preset(p),
            )
        self.menu.add_cascade(label="Voice preset", menu=voice_menu)

        self.menu.add_separator()
        self.menu.add_checkbutton(
            label="Mute",
            variable=self.mute_var,
            command=self._sync_mute,
        )
        self.menu.add_checkbutton(
            label="Freeze wandering",
            variable=self.freeze_var,
            command=self._sync_freeze,
        )
        self.menu.add_separator()
        self.menu.add_command(label="Quit BanzaiBuddy", command=self.quit_app)

    def _bind_events(self) -> None:
        self.canvas.bind("<ButtonPress-1>", self._on_drag_start)
        self.canvas.bind("<B1-Motion>", self._on_drag_move)
        self.canvas.bind("<ButtonRelease-1>", self._on_drag_end)
        self.canvas.bind("<Double-Button-1>", lambda _e: self.action_joke())
        self.canvas.bind("<Button-3>", self._on_right_click)
        self.root.bind("<Escape>", lambda _e: self.quit_app())
        self.root.bind("<Control-q>", lambda _e: self.quit_app())
        self.root.bind("<Control-Q>", lambda _e: self.quit_app())
        self.root.protocol("WM_DELETE_WINDOW", self.quit_app)

    def _start_tray_icon(self) -> None:
        if pystray is None:
            return
        try:
            icon_img = create_tray_icon(64)
            menu = pystray.Menu(
                pystray.MenuItem(
                    "Show / Bring to front",
                    lambda _icon, _item: self.root.after(0, self.bring_to_front),
                ),
                pystray.MenuItem(
                    "Mute",
                    lambda _icon, _item: self.root.after(0, self.toggle_mute),
                    checked=lambda _item: self.mute_var.get(),
                ),
                pystray.MenuItem(
                    "Freeze wandering",
                    lambda _icon, _item: self.root.after(0, self.toggle_freeze),
                    checked=lambda _item: self.freeze_var.get(),
                ),
                pystray.Menu.SEPARATOR,
                pystray.MenuItem(
                    "Quit BanzaiBuddy",
                    lambda _icon, _item: self.root.after(0, self.quit_app),
                ),
            )
            self._tray_icon = pystray.Icon("BanzaiBuddy", icon_img, "BanzaiBuddy", menu)
            threading.Thread(
                target=self._tray_icon.run, name="BanzaiTray", daemon=True
            ).start()
        except Exception:
            self._tray_icon = None

    def bring_to_front(self) -> None:
        if not self._alive:
            return
        self.root.deiconify()
        self.root.attributes("-topmost", True)
        self.root.lift()
        self.root.focus_force()

    def toggle_mute(self) -> None:
        self.mute_var.set(not self.mute_var.get())
        self._sync_mute()

    def _sync_mute(self) -> None:
        self.tts.set_muted(self.mute_var.get())

    def toggle_freeze(self) -> None:
        self.freeze_var.set(not self.freeze_var.get())
        self._sync_freeze()

    def _sync_freeze(self) -> None:
        self.physics.frozen = bool(self.freeze_var.get())

    def _on_chaos_changed(self) -> None:
        cfg = get_chaos_config(self.chaos_var.get())
        self._next_idle_at = time.monotonic() + self.rng.uniform(
            cfg.idle_min_s * 0.5, cfg.idle_max_s * 0.8
        )
        if cfg.name == "Full Cursed":
            self.set_expression("vibrating_chaos")
            self.say_line("FULL CURSED MODE ACTIVATED! HOLD ONTO YOUR FLOPPY DISKS!", expression="vibrating_chaos")

    def _apply_voice_preset(self, preset: str) -> None:
        pitch, rate = VOICE_PRESETS.get(preset, (3, -1))
        self.tts.set_voice(pitch, rate)
        self.say_line(f"Voice preset set to {preset}!", expression="sunglasses")

    def set_expression(self, expression: str) -> None:
        if expression in EXPRESSIONS:
            self._expression = expression
            self.expression_var.set(expression)
            self._render_frame()

    def _on_drag_start(self, event: tk.Event) -> None:
        self.physics.dragging = True
        self._drag_offset = (event.x, event.y)
        self.root.focus_force()

    def _on_drag_move(self, event: tk.Event) -> None:
        if not self.physics.dragging:
            return
        nx = event.x_root - self._drag_offset[0]
        ny = event.y_root - self._drag_offset[1]
        px, py = self.physics.set_position(nx, ny)
        self.root.geometry(f"{PET_WIDTH}x{PET_HEIGHT}+{px}+{py}")
        self.bubble.reposition(px, py)

    def _on_drag_end(self, _event: tk.Event) -> None:
        self.physics.dragging = False

    def _on_right_click(self, event: tk.Event) -> None:
        self.root.focus_force()
        try:
            self.menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.menu.grab_release()

    def say_line(
        self,
        text: str,
        expression: Optional[str] = None,
        pitch: Optional[int] = None,
        rate: Optional[int] = None,
        lang: Optional[str] = None,
    ) -> None:
        text = text.strip()
        if not text:
            return
        cfg = get_chaos_config(self.chaos_var.get())
        expr = expression or pick_random_expression(cfg.name, self.rng)
        self.set_expression(expr)

        wobble = self.rng.randint(-cfg.pitch_wobble, cfg.pitch_wobble) if cfg.pitch_wobble else 0
        final_pitch = clamp_pitch((self.tts.pitch if pitch is None else pitch) + wobble)
        final_rate = clamp_rate(self.tts.rate if rate is None else rate)

        self.physics.speaking = True
        px, py = self.physics.int_position()
        self.bubble.show(text, px, py)

        def _done() -> None:
            if not self._alive:
                return
            self.root.after(0, self._on_speech_done)

        self.tts.speak(text, pitch=final_pitch, rate=final_rate, on_done=_done, lang=lang)

    def _on_speech_done(self) -> None:
        self.physics.speaking = False
        self._mouth = "closed"
        self.bubble.schedule_hide(2200)
        self._render_frame()

    def action_german(self) -> None:
        self.say_line(pick_german_line(self.rng), expression="banana", lang="de")

    def action_joke(self) -> None:
        if should_speak_german(self.rng):
            self.action_german()
            return
        self.say_line(pick_joke(self.rng), expression=pick_random_expression(self.chaos_var.get(), self.rng))

    def action_advice(self) -> None:
        self.say_line(pick_advice(self.rng), expression="smug")

    def action_sing(self) -> None:
        song = pick_song(self.rng)
        segments = []
        expressions = []
        for line, p_delta, r_delta, expr in song:
            segments.append(
                (
                    line,
                    clamp_pitch(self.tts.pitch + p_delta),
                    clamp_rate(self.tts.rate + r_delta),
                )
            )
            expressions.append(expr)

        self.physics.speaking = True

        def _on_seg(idx: int, line_text: str) -> None:
            if not self._alive:
                return
            expr = expressions[idx] if idx < len(expressions) else "banana"

            def _ui() -> None:
                if not self._alive:
                    return
                self.set_expression(expr)
                px, py = self.physics.int_position()
                self.bubble.show(line_text, px, py)

            self.root.after(0, _ui)

        def _on_done() -> None:
            if not self._alive:
                return
            self.root.after(0, self._on_speech_done)

        self.tts.speak_sequence(segments, on_segment_start=_on_seg, on_all_done=_on_done)

    def action_custom_text(self) -> None:
        dlg = tk.Toplevel(self.root)
        dlg.title("Make BanzaiBuddy Speak")
        dlg.attributes("-topmost", True)
        dlg.resizable(False, False)
        dlg.configure(bg="#ECE9D8", padx=12, pady=10)

        tk.Label(
            dlg,
            text="What should BanzaiBuddy say?",
            font=_comic_font(11, bold=True),
            bg="#ECE9D8",
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 6))

        entry = tk.Entry(dlg, width=42, font=_comic_font(10))
        entry.grid(row=1, column=0, columnspan=2, pady=(0, 10))
        entry.focus_set()

        pitch_var = tk.IntVar(value=self.tts.pitch)
        rate_var = tk.IntVar(value=self.tts.rate)
        expr_var = tk.StringVar(value=self._expression)

        tk.Label(dlg, text="Pitch (-10..+10):", bg="#ECE9D8").grid(row=2, column=0, sticky="w")
        tk.Scale(dlg, from_=-10, to=10, orient="horizontal", variable=pitch_var, bg="#ECE9D8", length=200).grid(row=2, column=1, sticky="ew")

        tk.Label(dlg, text="Speed (-10..+10):", bg="#ECE9D8").grid(row=3, column=0, sticky="w")
        tk.Scale(dlg, from_=-10, to=10, orient="horizontal", variable=rate_var, bg="#ECE9D8", length=200).grid(row=3, column=1, sticky="ew")

        tk.Label(dlg, text="Expression:", bg="#ECE9D8").grid(row=4, column=0, sticky="w", pady=(4, 0))
        ttk.Combobox(dlg, textvariable=expr_var, values=list(EXPRESSIONS), state="readonly", width=18).grid(row=4, column=1, sticky="w", pady=(4, 0))

        def _submit(_event=None) -> None:
            txt = entry.get().strip()
            p = pitch_var.get()
            r = rate_var.get()
            ex = expr_var.get()
            dlg.destroy()
            if txt:
                self.tts.set_voice(p, r)
                self.say_line(txt, expression=ex, pitch=p, rate=r)

        entry.bind("<Return>", _submit)
        dlg.bind("<Escape>", lambda _e: dlg.destroy())

        btn_row = tk.Frame(dlg, bg="#ECE9D8")
        btn_row.grid(row=5, column=0, columnspan=2, pady=(12, 0), sticky="e")
        tk.Button(btn_row, text="Speak!", command=_submit, width=10).pack(side="left", padx=4)
        tk.Button(btn_row, text="Cancel", command=dlg.destroy, width=8).pack(side="left")

    def _schedule_tick(self) -> None:
        if not self._alive:
            return
        self._tick_after_id = self.root.after(40, self._tick)

    def _tick(self) -> None:
        if not self._alive:
            return
        now = time.monotonic()
        dt = now - self._last_tick
        self._last_tick = now

        cfg = get_chaos_config(self.chaos_var.get())

        # Physics wandering step
        px, py = self.physics.step(dt, chaos_level=cfg.name)
        self.root.geometry(f"{PET_WIDTH}x{PET_HEIGHT}+{px}+{py}")
        if self.bubble.visible:
            self.bubble.reposition(px, py)

        # Googly / twitchy eyes
        if now >= self._next_eye_twitch_at:
            spread = 2.5 + 6.0 * cfg.eye_twitch
            self._pupil_left = (
                self.rng.uniform(-spread, spread),
                self.rng.uniform(-spread * 0.7, spread * 0.7),
            )
            self._pupil_right = (
                self.rng.uniform(-spread, spread),
                self.rng.uniform(-spread * 0.7, spread * 0.7),
            )
            self._next_eye_twitch_at = now + self.rng.uniform(0.18, max(0.35, 1.4 - cfg.eye_twitch))

        # Speaking mouth animation
        if self.physics.speaking and now >= self._next_mouth_flip_at:
            self._mouth = self.rng.choice(MOUTH_FRAMES)
            self._next_mouth_flip_at = now + self.rng.uniform(0.08, 0.16)
        elif not self.physics.speaking:
            self._mouth = "closed"

        # Autonomous idle chatter
        if not self.physics.speaking and not self.physics.dragging and now >= self._next_idle_at:
            self._next_idle_at = now + self.rng.uniform(cfg.idle_min_s, cfg.idle_max_s)
            if should_speak_german(self.rng):
                self.action_german()
            else:
                self.say_line(pick_idle_quip(cfg.name, self.rng))

        self._render_frame()
        self._schedule_tick()

    def _render_frame(self) -> None:
        cfg = get_chaos_config(self.chaos_var.get())
        jit = shake_amplitude(cfg.name, self._expression)
        jx = self.rng.randint(-jit, jit) if jit > 0 else 0
        jy = self.rng.randint(-jit, jit) if jit > 0 else 0

        rgba = render_mascot(
            expression=self._expression,
            mouth=self._mouth,
            pupil_left=self._pupil_left,
            pupil_right=self._pupil_right,
            jitter=(jx, jy),
        )
        rgb = composite_for_chromakey(rgba)
        self._tk_img = ImageTk.PhotoImage(rgb)
        self.canvas.itemconfig(self._canvas_img_id, image=self._tk_img)

    def quit_app(self) -> None:
        if not self._alive:
            return
        self._alive = False
        if self._tick_after_id is not None:
            try:
                self.root.after_cancel(self._tick_after_id)
            except tk.TclError:
                pass
        self.tts.shutdown(timeout=1.0)
        if self._tray_icon is not None:
            try:
                self._tray_icon.stop()
            except Exception:
                pass
        try:
            self.bubble.win.destroy()
        except Exception:
            pass
        try:
            self.root.destroy()
        except Exception:
            pass

    def run(self) -> None:
        self.root.mainloop()


def main() -> None:
    app = BanzaiBuddyApp()
    app.run()
