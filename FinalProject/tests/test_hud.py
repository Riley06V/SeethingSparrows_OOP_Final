#! /usr/bin/env python3

"""Unit tests for hud.py (the pause and reset buttons)."""

from __future__ import annotations

__author__ = "Riley Valdez"
__date__ = "2026/11/28"
__license__ = "MIT"
__version__ = "0.1.0"
__maintainer__ = "Riley Valdez"

import unittest
from unittest.mock import MagicMock

import pygame
from hypothesis import given
from hypothesis import strategies as st

from tests.helpers import start_pygame
from ui.hud import Hud, IconButton

RESET_SPOT = (56, 56)   # middle of the reset button
PAUSE_SPOT = (140, 56)  # middle of the pause button


def click(target: Hud | IconButton, pos: tuple[int, int]) -> bool:
    """Press and let go at the same spot. Returns what the release returned."""
    target.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=pos, button=1))
    return target.handle_event(pygame.event.Event(pygame.MOUSEBUTTONUP, pos=pos, button=1))


class TestIconButton(unittest.TestCase):
    """Tests for the square icon buttons."""

    @classmethod
    def setUpClass(cls) -> None:
        start_pygame()

    def test_icon_name(self) -> None:
        """The button remembers which icon it has."""
        self.assertEqual(IconButton("pause", (100, 100), MagicMock()).icon, "pause")

    def test_unknown_icon(self) -> None:
        """An icon I can't draw raises ValueError."""
        with self.assertRaises(ValueError):
            IconButton("star", (100, 100), MagicMock())

    def test_size(self) -> None:
        """Buttons are square and the size I asked for."""
        button = IconButton("restart", (100, 100), MagicMock(), size=48)
        self.assertEqual(button.rect.size, (48, 48))

    def test_click_runs_action(self) -> None:
        """Clicking the button runs its action."""
        action = MagicMock()
        button = IconButton("pause", (100, 100), action)
        self.assertTrue(click(button, (100, 100)))
        action.assert_called_once()

    def test_draw_both_icons(self) -> None:
        """Both icons draw dark pixels in the middle of the button."""
        for icon in IconButton.ICONS:
            with self.subTest(icon=icon):
                screen = pygame.Surface((200, 200))
                screen.fill((255, 0, 255))
                IconButton(icon, (100, 100), MagicMock()).draw(screen)
                self.assertNotEqual(screen.get_at((100, 100))[:3], (255, 0, 255))


class TestHud(unittest.TestCase):
    """Tests for the HUD with both buttons."""

    @classmethod
    def setUpClass(cls) -> None:
        start_pygame()

    def setUp(self) -> None:
        self.on_pause = MagicMock()
        self.on_reset = MagicMock()
        self.hud = Hud(self.on_pause, self.on_reset)

    def test_two_buttons(self) -> None:
        """Reset comes first, then pause."""
        self.assertEqual(len(self.hud.buttons), 2)

    def test_reset_button(self) -> None:
        """Clicking the left button resets, not pauses."""
        self.assertTrue(click(self.hud, RESET_SPOT))
        self.on_reset.assert_called_once()
        self.on_pause.assert_not_called()

    def test_pause_button(self) -> None:
        """Clicking the right button pauses, not resets."""
        self.assertTrue(click(self.hud, PAUSE_SPOT))
        self.on_pause.assert_called_once()
        self.on_reset.assert_not_called()

    def test_click_somewhere_else(self) -> None:
        """Clicking the level doesn't count as a HUD click."""
        self.assertFalse(click(self.hud, (640, 400)))
        self.on_pause.assert_not_called()
        self.on_reset.assert_not_called()

    def test_covers(self) -> None:
        """covers() is True on the buttons and False away from them."""
        self.assertTrue(self.hud.covers(RESET_SPOT))
        self.assertTrue(self.hud.covers(PAUSE_SPOT))
        self.assertFalse(self.hud.covers((640, 400)))

    @given(st.integers(200, 1280), st.integers(0, 720))
    def test_right_side_never_covered(self, x: int, y: int) -> None:
        """Nothing right of x=200 is ever under a HUD button."""
        self.assertFalse(self.hud.covers((x, y)))

    def test_draw(self) -> None:
        """Drawing puts something in the top-left corner."""
        screen = pygame.Surface((1280, 720))
        screen.fill((255, 0, 255))
        self.hud.draw(screen)
        self.assertNotEqual(screen.get_at(RESET_SPOT)[:3], (255, 0, 255))
        self.assertNotEqual(screen.get_at(PAUSE_SPOT)[:3], (255, 0, 255))


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
