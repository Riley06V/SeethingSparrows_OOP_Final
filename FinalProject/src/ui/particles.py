#! /usr/bin/env python3

"""Little bursts of debris when blocks and cats take damage.

DamageWatcher is the Observer subject: every frame it compares each object's
health to last frame and tells its subscribers when something got hurt.
ParticleSystem is one subscriber that turns those hits into particles.
"""

from __future__ import annotations

__author__ = "Riley Valdez"
__date__ = "2026/11/29"
__license__ = "MIT"
__version__ = "0.1.0"
__maintainer__ = "Riley Valdez"

import math
import random
from dataclasses import dataclass
from typing import Callable, Sequence

import pygame

from objects import Cat, Damageable
from ui import theme

# Called with (the object that got hit, how much health it lost, whether it broke)
DamageListener = Callable[[Damageable, float, bool], None]

MATERIAL_COLORS: dict[str, theme.Color] = {
    "wood": (156, 102, 54),
    "stone": (128, 128, 138),
    "glass": (104, 176, 226),  # darker than the glass sprite so it shows against the sky
}
CAT_COLOR: theme.Color = (58, 46, 72)  # dark purple fur, same as the cat sprites


def color_for(thing: Damageable) -> theme.Color:
    """What color the debris should be for this object."""
    if isinstance(thing, Cat):
        return CAT_COLOR
    material = getattr(thing, "material", "")  # only blocks have a material
    return MATERIAL_COLORS.get(material, theme.WHITE)


@dataclass
class Particle:
    """One square bit of debris."""

    x: float
    y: float
    vx: float
    vy: float
    life: float       # seconds left
    max_life: float   # seconds it started with (for shrinking)
    color: theme.Color
    size: float

    @property
    def alive(self) -> bool:
        """False once its time is up."""
        return self.life > 0

    def update(self, dt: float, gravity: float) -> None:
        """Move, fall and count down."""
        self.vy += gravity * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.life -= dt

    def current_size(self) -> int:
        """Shrinks from full size to nothing as its life runs out."""
        return max(0, round(self.size * self.life / self.max_life))


class ParticleSystem:
    """All the particles on screen."""

    GRAVITY: float = 900.0      # a bit lighter than the level's 980 so bits hang a moment
    MIN_HIT: float = 3.0        # smaller scrapes than this don't make a puff
    MAX_PARTICLES: int = 400    # cap so a huge collapse can't slow the game down

    def __init__(self, rng: random.Random | None = None) -> None:
        """rng can be given a seed so tests are repeatable."""
        # plain random is fine here, it only picks how the debris looks (not security)
        self.__rng: random.Random = rng if rng is not None else random.Random()  # nosec B311
        self.__particles: list[Particle] = []

    @property
    def particles(self) -> tuple[Particle, ...]:
        """The live particles (read only)."""
        return tuple(self.__particles)

    def burst(self, pos: tuple[float, float], color: theme.Color, count: int,
              speed: float = 220.0) -> None:
        """Throw count particles out from pos in random directions."""
        room = self.MAX_PARTICLES - len(self.__particles)
        for _ in range(max(0, min(count, room))):
            angle = self.__rng.uniform(0, 2 * math.pi)
            push = self.__rng.uniform(0.3, 1.0) * speed
            life = self.__rng.uniform(0.35, 0.8)
            self.__particles.append(Particle(
                pos[0], pos[1],
                math.cos(angle) * push, math.sin(angle) * push - speed * 0.4,  # a little upward
                life, life, color, self.__rng.uniform(4, 8)))

    def on_damage(self, thing: Damageable, amount: float, destroyed: bool) -> None:
        """Subscriber for DamageWatcher: small puff for a hit, big burst when it breaks."""
        pos = (thing.body.position.x, thing.body.position.y)  # type: ignore[attr-defined]
        if destroyed:
            self.burst(pos, color_for(thing), 24, speed=320)
        elif amount >= self.MIN_HIT:
            self.burst(pos, color_for(thing), 6)

    def update(self, dt: float) -> None:
        """Move everything and drop the ones that ran out of time."""
        for particle in self.__particles:
            particle.update(dt, self.GRAVITY)
        self.__particles = [p for p in self.__particles if p.alive]

    def clear(self) -> None:
        """Remove every particle (level restart)."""
        self.__particles.clear()

    def draw(self, surface: pygame.Surface) -> None:
        """Squares, so they match the pixel art."""
        for p in self.__particles:
            size = p.current_size()
            if size > 0:
                pygame.draw.rect(surface, p.color,
                                 (round(p.x - size / 2), round(p.y - size / 2), size, size))


class DamageWatcher:
    """Watches health on blocks and cats and tells subscribers when it drops."""

    def __init__(self, things: Sequence[Damageable]) -> None:
        """Remember every object's health right now."""
        self.__things: list[Damageable] = list(things)
        self.__listeners: list[DamageListener] = []
        self.__last: list[float] = [thing.health for thing in self.__things]

    @property
    def listener_count(self) -> int:
        """How many subscribers there are."""
        return len(self.__listeners)

    def subscribe(self, listener: DamageListener) -> None:
        """Add a function to call whenever something gets hurt."""
        self.__listeners.append(listener)

    def check(self) -> None:
        """Compare health to last frame and notify about anything that dropped."""
        for i, thing in enumerate(self.__things):
            lost = self.__last[i] - thing.health
            if lost > 0:
                for listener in self.__listeners:
                    listener(thing, lost, thing.is_destroyed)
            self.__last[i] = thing.health

    def reset(self) -> None:
        """Forget old health (after a level restart puts everything back to full)."""
        self.__last = [thing.health for thing in self.__things]
