"""Retro robotic Windows SAPI TTS engine with safe non-Windows fallback."""

from __future__ import annotations

import queue
import sys
import threading
import time
from dataclasses import dataclass
from typing import Callable, List, Optional, Tuple
from xml.sax.saxutils import escape as xml_escape

SVSF_DEFAULT = 0
SVSF_ASYNC = 1
SVSF_PURGE_BEFORE_SPEAK = 2
SVSF_IS_XML = 8


def clamp_pitch(pitch: int) -> int:
    """Clamp SAPI XML pitch to [-10, 10]."""
    return max(-10, min(10, int(pitch)))


def clamp_rate(rate: int) -> int:
    """Clamp SAPI speech rate to [-10, 10]."""
    return max(-10, min(10, int(rate)))


def build_sapi_xml(text: str, pitch: int = 0) -> str:
    """Build safe SAPI XML payload with escaped text and pitch control."""
    safe_text = xml_escape(str(text))
    p = clamp_pitch(pitch)
    return f'<pitch absmiddle="{p}">{safe_text}</pitch>'


def estimate_duration_seconds(text: str, rate: int = 0) -> float:
    """Estimate speech duration in seconds for fallback timing & animation."""
    words = max(1, len(str(text).split()))
    r = clamp_rate(rate)
    # Roughly 2.6 words/sec at rate 0, scaled by rate
    wps = max(1.0, 2.6 + (r * 0.18))
    return max(0.7, min(18.0, (words / wps) + 0.35))


def _find_voice_for_lang(speaker, lang: Optional[str]):
    """Return an installed SAPI voice token matching lang (e.g. "de"), else None."""
    if not lang or speaker is None:
        return None
    lang = lang.lower()
    lcids = {"de": {"407", "807", "c07"}}.get(lang, set())
    words = {"de": ("de-", "german", "deutsch")}.get(lang, (lang + "-",))
    try:
        voices = speaker.GetVoices()
        count = int(voices.Count)
    except Exception:
        return None
    for i in range(count):
        try:
            v = voices.Item(i)
            try:
                code = str(v.GetAttribute("Language") or "").lower()
            except Exception:
                code = ""
            if any(c in code.split(";") for c in lcids):
                return v
            desc = str(v.GetDescription() or "").lower()
            if any(w in desc for w in words):
                return v
        except Exception:
            continue
    return None


def _select_voice_for_lang(speaker, lang: Optional[str]):
    """Switch speaker to a lang voice if installed. Returns the previous voice to restore, or None."""
    voice = _find_voice_for_lang(speaker, lang)
    if voice is None:
        return None
    try:
        previous = speaker.Voice
        speaker.Voice = voice
        return previous
    except Exception:
        return None


@dataclass
class _SpeechJob:
    segments: List[Tuple[str, int, int]]
    on_segment_start: Optional[Callable[[int, str], None]] = None
    on_all_done: Optional[Callable[[], None]] = None
    lang: Optional[str] = None


class TTSController:
    """Threaded Windows SAPI.SpVoice TTS controller with instant purge/cancel."""

    def __init__(
        self,
        pitch: int = 3,
        rate: int = -1,
        muted: bool = False,
        force_fallback: bool = False,
    ) -> None:
        self.pitch = clamp_pitch(pitch)
        self.rate = clamp_rate(rate)
        self.muted = bool(muted)
        self._force_fallback = bool(force_fallback)
        self._queue: "queue.Queue[Optional[_SpeechJob]]" = queue.Queue()
        self._cancel_event = threading.Event()
        self._shutdown_event = threading.Event()
        self._speaking = False
        self._lock = threading.Lock()
        self._backend = "fallback"
        self._thread = threading.Thread(
            target=self._worker_loop, name="BanzaiTTS", daemon=True
        )
        self._thread.start()

    @property
    def is_speaking(self) -> bool:
        with self._lock:
            return self._speaking

    @property
    def backend(self) -> str:
        return self._backend

    def set_voice(self, pitch: int, rate: int) -> None:
        self.pitch = clamp_pitch(pitch)
        self.rate = clamp_rate(rate)

    def set_muted(self, muted: bool) -> None:
        self.muted = bool(muted)
        if self.muted:
            self.stop_speaking()

    def stop_speaking(self) -> None:
        """Immediately cancel current utterance and drain queued speech."""
        self._cancel_event.set()
        while True:
            try:
                self._queue.get_nowait()
            except queue.Empty:
                break

    def speak(
        self,
        text: str,
        pitch: Optional[int] = None,
        rate: Optional[int] = None,
        on_start: Optional[Callable[[], None]] = None,
        on_done: Optional[Callable[[], None]] = None,
        lang: Optional[str] = None,
    ) -> None:
        p = self.pitch if pitch is None else clamp_pitch(pitch)
        r = self.rate if rate is None else clamp_rate(rate)
        self.speak_sequence(
            [(str(text), p, r)],
            on_segment_start=(lambda _i, _t: on_start()) if on_start else None,
            on_all_done=on_done,
            lang=lang,
        )

    def speak_sequence(
        self,
        segments: List[Tuple[str, int, int]],
        on_segment_start: Optional[Callable[[int, str], None]] = None,
        on_all_done: Optional[Callable[[], None]] = None,
        lang: Optional[str] = None,
    ) -> None:
        self.stop_speaking()
        self._cancel_event.clear()
        job = _SpeechJob(
            segments=segments,
            on_segment_start=on_segment_start,
            on_all_done=on_all_done,
            lang=lang,
        )
        self._queue.put(job)

    def shutdown(self, timeout: float = 1.5) -> None:
        self._shutdown_event.set()
        self.stop_speaking()
        self._queue.put(None)
        if self._thread.is_alive():
            self._thread.join(timeout=timeout)

    def _init_sapi(self):
        if self._force_fallback or sys.platform != "win32":
            return None, None
        try:
            import pythoncom  # type: ignore
            import win32com.client  # type: ignore

            pythoncom.CoInitialize()
            voice = win32com.client.Dispatch("SAPI.SpVoice")
            self._backend = "sapi"
            return pythoncom, voice
        except Exception:
            self._backend = "fallback"
            return None, None

    def _worker_loop(self) -> None:
        pythoncom, voice = self._init_sapi()
        try:
            while not self._shutdown_event.is_set():
                try:
                    job = self._queue.get(timeout=0.1)
                except queue.Empty:
                    continue
                if job is None:
                    break
                self._run_job(job, voice)
        finally:
            if voice is not None:
                try:
                    voice.Speak("", SVSF_ASYNC | SVSF_PURGE_BEFORE_SPEAK)
                except Exception:
                    pass
            if pythoncom is not None:
                try:
                    pythoncom.CoUninitialize()
                except Exception:
                    pass

    def _run_job(self, job: _SpeechJob, voice) -> None:
        with self._lock:
            self._speaking = True
        try:
            for idx, (text, pitch, rate) in enumerate(job.segments):
                if self._cancel_event.is_set() or self._shutdown_event.is_set():
                    break
                if job.on_segment_start is not None:
                    try:
                        job.on_segment_start(idx, text)
                    except Exception:
                        pass

                if self.muted or voice is None:
                    self._simulate_speech(text, rate)
                else:
                    self._speak_sapi(voice, text, pitch, rate, job.lang)
        finally:
            with self._lock:
                self._speaking = False
            if job.on_all_done is not None and not self._shutdown_event.is_set():
                try:
                    job.on_all_done()
                except Exception:
                    pass

    def _speak_sapi(self, voice, text: str, pitch: int, rate: int, lang: Optional[str] = None) -> None:
        previous = _select_voice_for_lang(voice, lang)
        try:
            voice.Rate = clamp_rate(rate)
            xml_payload = build_sapi_xml(text, pitch)
            voice.Speak(
                xml_payload,
                SVSF_ASYNC | SVSF_PURGE_BEFORE_SPEAK | SVSF_IS_XML,
            )
            while not self._shutdown_event.is_set():
                if self._cancel_event.is_set() or self.muted:
                    try:
                        voice.Speak("", SVSF_ASYNC | SVSF_PURGE_BEFORE_SPEAK)
                    except Exception:
                        pass
                    break
                done = voice.WaitUntilDone(50)
                if done:
                    break
        except Exception:
            self._simulate_speech(text, rate)
        finally:
            if previous is not None:
                try:
                    voice.Voice = previous
                except Exception:
                    pass

    def _simulate_speech(self, text: str, rate: int) -> None:
        duration = estimate_duration_seconds(text, rate)
        end_t = time.monotonic() + duration
        while time.monotonic() < end_t:
            if self._cancel_event.is_set() or self._shutdown_event.is_set():
                break
            time.sleep(0.05)
