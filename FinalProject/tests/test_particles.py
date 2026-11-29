#! /usr/bin/env python3

"""Unit tests for particles.py (debris bursts and the damage watcher)."""

from __future__ import annotations

__author__ = "Riley Valdez"
__date__ = "2026/11/29"
__license__ = "MIT"
__version__ = "0.1.0"
__maintainer__ = "Riley Valdez"

import random
import unittest
from unittest.mock import MagicMock, patch

import pygame
import pymunk
from hypothesis import given, settings
from hypothesis import strategies as st

from tests.helpers import blank_image, start_pygame
from objects import Block, Cat, Object
from ui import theme
from ui.particles import (CAT_COLOR, MATERIAL_COLORS, DamageWatcher, Particle,
                          ParticleSystem, color_for)


def fake_asset(self: Object, name: str) -> pygame.Surface:
    """Blank image so these tests don't load real sprites."""
    return blank_image(64)


class ObjectsTestCase(unittest.TestCase):
    """Real blocks and cats (with fake images) in a fresh space."""

    def setUp(self) -> None:
        start_pygame()
        patcher = patch.object(Object, "get_asset", fake_asset)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.space = pymunk.Space()


class TestColors(ObjectsTestCase):
    """Debris color matches what got hit."""

    def test_each_material(self) -> None:
        """Wood, stone and glass blocks each get their own color."""
        for material, color in MATERIAL_COLORS.items():
            with self.subTest(material=material):
                block = Block(self.space, 0, 0, 0, 0, material, "crate")
                self.assertEqual(color_for(block), color)

    def test_cat(self) -> None:
        """Cats shed dark fur."""
        cat = Cat(self.space, 0, 0, 0, 0, 20, 100, 0.1)
        self.assertEqual(color_for(cat), CAT_COLOR)

    def test_unknown_thing(self) -> None:
        """Anything else is white."""
        self.assertEqual(color_for(MagicMock(spec=[])), theme.WHITE)


class TestParticle(unittest.TestCase):
    """One particle on its own."""

    def test_falls_and_dies(self) -> None:
        """Gravity speeds it up downward, and it dies when life runs out."""
        p = Particle(0, 0, 10, 0, 0.5, 0.5, theme.WHITE, 6)
        p.update(0.25, 100)
        self.assertEqual(p.vy, 25)
        self.assertGreater(p.x, 0)
        self.assertTrue(p.alive)
        p.update(0.3, 100)
        self.assertFalse(p.alive)

    def test_shrinks(self) -> None:
        """Half its life left = about half its size."""
        p = Particle(0, 0, 0, 0, 1.0, 1.0, theme.WHITE, 8)
        p.update(0.5, 0)
        self.assertEqual(p.current_size(), 4)


class TestParticleSystem(unittest.TestCase):
    """Bursts, updating, the cap and drawing."""

    def setUp(self) -> None:
        start_pygame()
        self.system = ParticleSystem(random.Random(375))  # seeded so it's the same every run

    def test_burst_count(self) -> None:
        """A burst of 10 makes 10 particles at that spot."""
        self.system.burst((100, 200), theme.WHITE, 10)
        self.assertEqual(len(self.system.particles), 10)
        self.assertTrue(all((p.x, p.y) == (100, 200) for p in self.system.particles))

    def test_they_go_away(self) -> None:
        """After a second every particle is gone."""
        self.system.burst((100, 200), theme.WHITE, 10)
        for _ in range(60):
            self.system.update(1 / 60)
        self.assertEqual(self.system.particles, ())

    @settings(max_examples=30, deadline=None)
    @given(st.lists(st.integers(0, 300), max_size=8))
    def test_never_over_cap(self, bursts: list[int]) -> None:
        """No matter how many bursts, there are never more than MAX_PARTICLES."""
        system = ParticleSystem(random.Random(1))
        for count in bursts:
            system.burst((0, 0), theme.WHITE, count)
        self.assertLessEqual(len(system.particles), ParticleSystem.MAX_PARTICLES)

    def test_clear(self) -> None:
        """clear() removes everything."""
        self.system.burst((0, 0), theme.WHITE, 5)
        self.system.clear()
        self.assertEqual(self.system.particles, ())

    def test_on_damage_sizes(self) -> None:
        """Small scrape = nothing, hit = small puff, destroyed = big burst."""
        thing = MagicMock(spec=["body"])
        thing.body.position = pymunk.Vec2d(50, 50)
        self.system.on_damage(thing, 1, False)
        self.assertEqual(len(self.system.particles), 0)
        self.system.on_damage(thing, 20, False)
        self.assertEqual(len(self.system.particles), 6)
        self.system.on_damage(thing, 20, True)
        self.assertEqual(len(self.system.particles), 30)

    def test_draw(self) -> None:
        """Particles show up on the screen where they are."""
        surface = pygame.Surface((200, 200), pygame.SRCALPHA)
        self.system.burst((100, 100), (255, 0, 0), 5)
        self.system.draw(surface)
        self.assertEqual(surface.get_at((100, 100))[:3], (255, 0, 0))


class TestDamageWatcher(ObjectsTestCase):
    """The Observer part: telling subscribers about damage."""

    def setUp(self) -> None:
        super().setUp()
        self.cat = Cat(self.space, 0, 0, 0, 0, 20, 100, 0.1)
        self.block = Block(self.space, 100, 0, 0, 0, "wood", "crate")
        self.watcher = DamageWatcher([self.cat, self.block])
        self.listener = MagicMock()
        self.watcher.subscribe(self.listener)

    def test_subscribe(self) -> None:
        """Subscribing adds a listener."""
        self.assertEqual(self.watcher.listener_count, 1)

    def test_no_damage_no_call(self) -> None:
        """Nothing hurt = nobody gets called."""
        self.watcher.check()
        self.listener.assert_not_called()

    def test_hit(self) -> None:
        """A hit tells the listener what got hit and by how much."""
        self.cat.take_damage(30)
        self.watcher.check()
        self.listener.assert_called_once_with(self.cat, 30, False)

    def test_only_counts_once(self) -> None:
        """The same damage isn't reported again next frame."""
        self.cat.take_damage(30)
        self.watcher.check()
        self.watcher.check()
        self.listener.assert_called_once()

    def test_destroyed(self) -> None:
        """Breaking something says so."""
        self.block.take_damage(self.block.max_health)
        self.watcher.check()
        thing, _, destroyed = self.listener.call_args.args
        self.assertIs(thing, self.block)
        self.assertTrue(destroyed)

    def test_every_listener_hears_it(self) -> None:
        """Two subscribers both get told."""
        second = MagicMock()
        self.watcher.subscribe(second)
        self.cat.take_damage(10)
        self.watcher.check()
        self.listener.assert_called_once()
        second.assert_called_once()

    def test_reset_after_restart(self) -> None:
        """Health going back up on restart isn't damage, and later hits still count."""
        self.cat.take_damage(50)
        self.watcher.check()
        self.cat.reset()
        self.watcher.reset()
        self.watcher.check()
        self.assertEqual(self.listener.call_count, 1)
        self.cat.take_damage(10)
        self.watcher.check()
        self.assertEqual(self.listener.call_count, 2)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
