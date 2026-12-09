#! /usr/bin/env python3

"""Unit tests for end_screens.py (Level Failed and Level Cleared cards)."""

from __future__ import annotations

__author__ = "Riley Valdez"
__date__ = "2026/11/29"
__license__ = "MIT"
__version__ = "0.1.0"
__maintainer__ = "Riley Valdez"

import math
import unittest
from unittest.mock import MagicMock

import pygame
from hypothesis import given
from hypothesis import strategies as st

from tests.helpers import start_pygame
from ui import theme
from ui.end_screens import (MAX_STARS, LevelClearedScreen, LevelFailedScreen, star_points,
                            stars_for)
from ui.overlay import Overlay


def click(card: Overlay, label: str) -> None:
    """Press and let go on the button with this label."""
    for button in card.buttons:
        if button.label == label:
            pos = button.rect.center
            card.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=pos, button=1))
            card.handle_event(pygame.event.Event(pygame.MOUSEBUTTONUP, pos=pos, button=1))
            return
    raise AssertionError(f"no {label} button")  # pragma: no cover


def press(card: Overlay, key: int) -> None:
    """Press a key on the card."""
    card.handle_event(pygame.event.Event(pygame.KEYDOWN, key=key))


class TestStars(unittest.TestCase):
    """The star math."""

    def test_examples(self) -> None:
        """Last bird = 1 star, 1 spare = 2, 2 or more spare = 3."""
        self.assertEqual([stars_for(n) for n in range(5)], [1, 2, 3, 3, 3])

    @given(st.integers(-10, 100))
    def test_always_1_to_3(self, birds_left: int) -> None:
        """No matter how many birds are left, it's 1 to 3 stars."""
        self.assertTrue(1 <= stars_for(birds_left) <= MAX_STARS)

    @given(st.integers(0, 50))
    def test_more_birds_never_fewer_stars(self, birds_left: int) -> None:
        """Saving another bird never loses a star."""
        self.assertGreaterEqual(stars_for(birds_left + 1), stars_for(birds_left))

    def test_star_shape(self) -> None:
        """10 corners, the first one straight up, points farther out than dips."""
        points = star_points((100, 100), 30, 12)
        self.assertEqual(len(points), 10)
        self.assertAlmostEqual(points[0][0], 100)
        self.assertAlmostEqual(points[0][1], 70)
        self.assertAlmostEqual(math.dist(points[1], (100, 100)), 12)


class TestLevelFailed(unittest.TestCase):
    """Retry and Main menu."""

    @classmethod
    def setUpClass(cls) -> None:
        start_pygame()

    def setUp(self) -> None:
        self.game = MagicMock()
        self.level = MagicMock()
        self.card = LevelFailedScreen(self.game, self.level)

    def test_buttons(self) -> None:
        """Retry first, then Main menu."""
        self.assertEqual([b.label for b in self.card.buttons], ["RETRY", "MAIN MENU"])

    def test_is_overlay(self) -> None:
        """It draws on top of the frozen level."""
        self.assertTrue(self.card.is_overlay)

    def test_retry(self) -> None:
        """Retry closes the card and restarts the level."""
        click(self.card, "RETRY")
        self.game.pop.assert_called_once()
        self.level.restart.assert_called_once()

    def test_r_key_retries(self) -> None:
        """R does the same as Retry."""
        press(self.card, pygame.K_r)
        self.level.restart.assert_called_once()

    def test_main_menu(self) -> None:
        """Main menu leaves the level."""
        click(self.card, "MAIN MENU")
        self.game.show_main_menu.assert_called_once()

    def test_other_key(self) -> None:
        """Other keys don't do anything."""
        press(self.card, pygame.K_q)
        self.level.restart.assert_not_called()

    def test_buttons_fit_on_card(self) -> None:
        """Both buttons are inside the card."""
        for button in self.card.buttons:
            with self.subTest(label=button.label):
                self.assertTrue(self.card.card.contains(button.rect))


class TestLevelCleared(unittest.TestCase):
    """Score, stars, Next level, Replay, Main menu."""

    @classmethod
    def setUpClass(cls) -> None:
        start_pygame()

    def setUp(self) -> None:
        self.game = MagicMock()
        self.level = MagicMock()
        self.level.level_number = 1
        self.card = LevelClearedScreen(self.game, self.level, 1500, 2, has_next=True)

    def test_buttons(self) -> None:
        """Next level, Replay, Main menu in that order."""
        labels = [b.label for b in self.card.buttons]
        self.assertEqual(labels, ["NEXT LEVEL", "REPLAY", "MAIN MENU"])

    def test_score_and_stars(self) -> None:
        """The card keeps the score and stars it was given."""
        self.assertEqual(self.card.score, 1500)
        self.assertEqual(self.card.stars, 2)

    def test_bad_stars(self) -> None:
        """0 or 4 stars raises ValueError."""
        for stars in (0, 4):
            with self.subTest(stars=stars):
                with self.assertRaises(ValueError):
                    LevelClearedScreen(self.game, self.level, 0, stars, has_next=True)

    def test_next_level(self) -> None:
        """Next level starts level 2 after level 1."""
        click(self.card, "NEXT LEVEL")
        self.game.start_level.assert_called_once_with(2)

    def test_no_next_level(self) -> None:
        """On the last level, Next level is grayed out and does nothing."""
        card = LevelClearedScreen(self.game, self.level, 0, 1, has_next=False)
        self.assertFalse(card.buttons[0].enabled)
        click(card, "NEXT LEVEL")
        self.game.start_level.assert_not_called()

    def test_replay(self) -> None:
        """Replay closes the card and restarts the level."""
        click(self.card, "REPLAY")
        self.game.pop.assert_called_once()
        self.level.restart.assert_called_once()

    def test_r_key_replays(self) -> None:
        """R does the same as Replay."""
        press(self.card, pygame.K_r)
        self.level.restart.assert_called_once()

    def test_main_menu(self) -> None:
        """Main menu leaves the level."""
        click(self.card, "MAIN MENU")
        self.game.show_main_menu.assert_called_once()

    def test_buttons_fit_on_card(self) -> None:
        """All three buttons are inside the card."""
        for button in self.card.buttons:
            with self.subTest(label=button.label):
                self.assertTrue(self.card.card.contains(button.rect))

    def test_draw_stars(self) -> None:
        """Earned stars are yellow, the rest are gray."""
        surface = pygame.Surface((theme.WIDTH, theme.HEIGHT))
        self.card.draw(surface)
        colors = [surface.get_at(center)[:3] for center in self.card.star_centers()]
        self.assertEqual(colors, [theme.YELLOW, theme.YELLOW, theme.GRAY])


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
