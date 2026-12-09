#! /usr/bin/env python3

"""Unit tests for overlay.py and pause_screen.py."""

from __future__ import annotations

__author__ = "Riley Valdez"
__date__ = "2026/11/28"
__license__ = "MIT"
__version__ = "0.1.0"
__maintainer__ = "Riley Valdez"

import unittest
from unittest.mock import MagicMock

import pygame

from tests.helpers import start_pygame
from ui import theme
from ui.buttons import Button
from ui.overlay import Overlay
from ui.pause_screen import PauseScreen


def click(screen: Overlay, pos: tuple[int, int]) -> None:
    """Press and let go at the same spot."""
    screen.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=pos, button=1))
    screen.handle_event(pygame.event.Event(pygame.MOUSEBUTTONUP, pos=pos, button=1))


class TestOverlay(unittest.TestCase):
    """Tests for the base card (a plain Overlay with one button)."""

    @classmethod
    def setUpClass(cls) -> None:
        start_pygame()

    def setUp(self) -> None:
        self.game = MagicMock()
        self.card = Overlay(self.game, "TEST", theme.ORANGE)
        self.action = MagicMock()
        self.button = Button("OK", self.card.card.center, (200, 60), self.action)
        self.card.add_button(self.button)

    def test_is_overlay(self) -> None:
        """Overlays draw on top of the level."""
        self.assertTrue(self.card.is_overlay)

    def test_card_is_centered(self) -> None:
        """The card sits in the middle, a little low."""
        self.assertEqual(self.card.card.centerx, theme.WIDTH // 2)
        self.assertEqual(self.card.card.size, Overlay.CARD_SIZE)

    def test_card_is_a_copy(self) -> None:
        """Changing the returned rect doesn't move the real card."""
        rect = self.card.card
        rect.x = 0
        self.assertNotEqual(self.card.card.x, 0)

    def test_buttons_list(self) -> None:
        """add_button puts the button on the card."""
        self.assertEqual(self.card.buttons, [self.button])

    def test_button_click(self) -> None:
        """Clicking a card button runs its action."""
        click(self.card, self.button.rect.center)
        self.action.assert_called_once()

    def test_update_does_nothing(self) -> None:
        """update() is fine to call (nothing moves)."""
        self.card.update(0.016)

    def test_draw_dims_the_level(self) -> None:
        """The corner gets darker and the card middle turns into the card color."""
        surface = pygame.Surface((theme.WIDTH, theme.HEIGHT))
        surface.fill((200, 200, 200))
        self.card.draw(surface)
        self.assertLess(surface.get_at((5, 5)).r, 200)  # dimmed corner
        inside = (self.card.card.left + 20, self.card.card.bottom - 20)
        self.assertEqual(surface.get_at(inside)[:3], (246, 242, 234))


class TestPauseScreen(unittest.TestCase):
    """Tests for the pause card's four buttons and Esc."""

    @classmethod
    def setUpClass(cls) -> None:
        start_pygame()

    def setUp(self) -> None:
        self.game = MagicMock()
        self.level = MagicMock()
        self.pause = PauseScreen(self.game, self.level)

    def button(self, label: str) -> tuple[int, int]:
        """Middle of the button with this label."""
        for button in self.pause.buttons:
            if button.label == label:
                return button.rect.center
        raise AssertionError(f"no {label} button")  # pragma: no cover

    def test_four_buttons(self) -> None:
        """Resume, Restart, Main menu, Quit game in that order."""
        labels = [b.label for b in self.pause.buttons]
        self.assertEqual(labels, ["RESUME", "RESTART", "MAIN MENU", "QUIT GAME"])

    def test_resume(self) -> None:
        """Resume closes the card."""
        click(self.pause, self.button("RESUME"))
        self.game.pop.assert_called_once()

    def test_restart(self) -> None:
        """Restart closes the card and resets the level."""
        click(self.pause, self.button("RESTART"))
        self.game.pop.assert_called_once()
        self.level.restart.assert_called_once()

    def test_main_menu(self) -> None:
        """Main menu leaves the level."""
        click(self.pause, self.button("MAIN MENU"))
        self.game.show_main_menu.assert_called_once()

    def test_quit(self) -> None:
        """Quit game closes everything."""
        click(self.pause, self.button("QUIT GAME"))
        self.game.quit.assert_called_once()

    def test_escape_resumes(self) -> None:
        """Esc on the pause card goes back to the level."""
        self.pause.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))
        self.game.pop.assert_called_once()

    def test_other_key(self) -> None:
        """Other keys don't do anything."""
        self.pause.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_q))
        self.game.pop.assert_not_called()

    def test_buttons_fit_on_card(self) -> None:
        """All four buttons are inside the card."""
        for button in self.pause.buttons:
            with self.subTest(label=button.label):
                self.assertTrue(self.pause.card.contains(button.rect))


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
