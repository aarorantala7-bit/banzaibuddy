"""Autonomous wandering and hopping physics for BanzaiBuddy."""

from __future__ import annotations

import math
import random
from typing import Tuple


class WanderController:
    """Manages bounded screen wandering, gentle hopping, and pause states."""

    def __init__(
        self,
        screen_w: int,
        screen_h: int,
        pet_w: int,
        pet_h: int,
        margin: int = 16,
        x: float | None = None,
        y: float | None = None,
        rng: random.Random | None = None,
    ) -> None:
        self.screen_w = max(pet_w + margin * 2, int(screen_w))
        self.screen_h = max(pet_h + margin * 2, int(screen_h))
        self.pet_w = int(pet_w)
        self.pet_h = int(pet_h)
        self.margin = int(margin)
        self._rng = rng or random.Random()

        default_x = self.screen_w - self.pet_w - max(40, margin)
        default_y = self.screen_h - self.pet_h - max(72, margin)
        self.x = float(default_x if x is None else x)
        self.y = float(default_y if y is None else y)
        self._clamp()

        self.vx = 0.0
        self.vy = 0.0
        self.hop_phase = 0.0
        self.hop_offset = 0.0
        self._state_timer = 1.5
        self._moving = False

        self.frozen = False
        self.dragging = False
        self.speaking = False

    @property
    def min_x(self) -> float:
        return float(self.margin)

    @property
    def max_x(self) -> float:
        return float(self.screen_w - self.pet_w - self.margin)

    @property
    def min_y(self) -> float:
        return float(self.margin)

    @property
    def max_y(self) -> float:
        return float(self.screen_h - self.pet_h - self.margin)

    def _clamp(self) -> None:
        self.x = max(self.min_x, min(self.max_x, self.x))
        self.y = max(self.min_y, min(self.max_y, self.y))

    def set_position(self, x: float, y: float) -> Tuple[int, int]:
        self.x = float(x)
        self.y = float(y)
        self.hop_offset = 0.0
        self._clamp()
        return self.int_position()

    def int_position(self) -> Tuple[int, int]:
        ry = max(self.min_y, min(self.max_y, self.y - self.hop_offset))
        return int(round(self.x)), int(round(ry))

    def step(self, dt: float, chaos_level: str = "Unhinged") -> Tuple[int, int]:
        dt = max(0.0, min(0.25, float(dt)))
        if self.frozen or self.dragging or self.speaking:
            self.hop_offset = max(0.0, self.hop_offset - 80.0 * dt)
            return self.int_position()

        speed_mult = {"Chill": 0.7, "Unhinged": 1.15, "Full Cursed": 1.75}.get(
            chaos_level, 1.0
        )

        self._state_timer -= dt
        if self._state_timer <= 0.0:
            if self._moving:
                self._moving = False
                self.vx = 0.0
                self.vy = 0.0
                self._state_timer = self._rng.uniform(1.8, 4.5) / speed_mult
            else:
                self._moving = True
                angle = self._rng.uniform(0.0, math.tau)
                speed = self._rng.uniform(55.0, 115.0) * speed_mult
                self.vx = math.cos(angle) * speed
                self.vy = math.sin(angle) * speed * 0.65
                self._state_timer = self._rng.uniform(1.6, 3.8)

        if self._moving:
            self.x += self.vx * dt
            self.y += self.vy * dt

            if self.x < self.min_x:
                self.x = self.min_x
                self.vx = abs(self.vx)
            elif self.x > self.max_x:
                self.x = self.max_x
                self.vx = -abs(self.vx)

            if self.y < self.min_y:
                self.y = self.min_y
                self.vy = abs(self.vy)
            elif self.y > self.max_y:
                self.y = self.max_y
                self.vy = -abs(self.vy)

            self.hop_phase += dt * 7.5 * speed_mult
            self.hop_offset = abs(math.sin(self.hop_phase)) * (10.0 * min(1.5, speed_mult))
        else:
            self.hop_offset = max(0.0, self.hop_offset - 60.0 * dt)

        self._clamp()
        return self.int_position()
