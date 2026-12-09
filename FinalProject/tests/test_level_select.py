#! /usr/bin/env python3

"""Unit tests for level_select.py."""

__author__ = "Riley Valdez"
__date__ = "2026/12/08"
__license__ = "MIT"
__version__ = "0.1.0"
__maintainer__ = "Riley Valdez"

import unittest
from unittest.mock import MagicMock

import pygame
from hypothesis import given
from hypothesis import strategies as st

from tests.helpers import start_pygame
from level_factory import Factory
from ui.level_select import LevelSelectScreen


class TestLevelSelect(unittest.TestCase):
    """Tests for the level select screen (Game is a mock)."""

    @classmethod
    def setUpClass(cls) -> None:
        start_pygame()

    def setUp(self) -> None:
        self.game = MagicMock()
        self.game.best_stars.return_value = 2
        self.select = LevelSelectScreen(self.game, [3, 1, 2])

    def click(self, label: str) -> None:
        """Press and let go on the button with this label."""
        for button in self.select.buttons:
            if button.label == label:
                pos = button.rect.center
        self.select.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=pos, button=1))
        self.select.handle_event(pygame.event.Event(pygame.MOUSEBUTTONUP, pos=pos, button=1))

    def test_default_levels(self) -> None:
        """No list given means every level the Factory has."""
        select = LevelSelectScreen(self.game)
        self.assertEqual(select.levels, sorted(Factory.LEVELS))

    def test_buttons_sorted_back_last(self) -> None:
        """Level buttons come out sorted, then Back."""
        labels = [b.label for b in self.select.buttons]
        self.assertEqual(labels, ["1", "2", "3", "BACK"])

    def test_click_level(self) -> None:
        """Clicking a level button starts that level."""
        self.click("2")
        self.game.start_level.assert_called_once_with(2)

    def test_back_button(self) -> None:
        """Back goes to the main menu."""
        self.click("BACK")
        self.game.show_main_menu.assert_called_once()

    def test_escape_and_other_keys(self) -> None:
        """Esc goes back, any other key does nothing."""
        self.select.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_a))
        self.game.show_main_menu.assert_not_called()
        self.select.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))
        self.game.show_main_menu.assert_called_once()

    def test_rows_even_out(self) -> None:
        """6 levels split 3 + 3, not 5 + 1."""
        self.assertEqual(LevelSelectScreen.per_row(6), 3)
        self.assertEqual(LevelSelectScreen.per_row(5), 5)

    @given(st.integers(min_value=1, max_value=40))
    def test_rows_fit(self, total: int) -> None:
        """Rows never go over the max and always have room for every level."""
        per_row = LevelSelectScreen.per_row(total)
        self.assertLessEqual(per_row, LevelSelectScreen.PER_ROW)
        rows = -(-total // per_row)  # round up
        self.assertGreaterEqual(rows * per_row, total)

    def test_spot_centered(self) -> None:
        """A lone button sits in the middle, the next row is lower."""
        self.assertEqual(LevelSelectScreen.spot(0, 1)[0], 1280 // 2)
        self.assertGreater(LevelSelectScreen.spot(5, 6)[1], LevelSelectScreen.spot(0, 6)[1])

    def test_star_centers(self) -> None:
        """3 stars go under the button, middle one lined up with it."""
        stars = self.select.star_centers(0)
        x, y = LevelSelectScreen.spot(0, 3)
        self.assertEqual(len(stars), 3)
        self.assertEqual(stars[1][0], x)
        self.assertGreater(stars[0][1], y)

    def test_update_and_draw(self) -> None:
        """Update does nothing and draw asks Game for every level's stars."""
        surface = pygame.Surface((1280, 720))
        self.select.update(0.016)
        self.select.draw(surface)
        self.assertEqual(self.game.best_stars.call_count, 3)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
