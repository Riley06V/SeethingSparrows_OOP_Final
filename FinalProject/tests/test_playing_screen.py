#! /usr/bin/env python3

"""Unit tests for playing_screen.py."""

__author__ = "Riley Valdez"
__date__ = "2026/11/29"
__license__ = "MIT"
__version__ = "0.6.0"
__maintainer__ = "Riley Valdez"

import unittest
from unittest.mock import MagicMock, PropertyMock, patch

import pygame
import pymunk

from tests.helpers import start_pygame
from ui.end_screens import LevelClearedScreen, LevelFailedScreen
from ui.pause_screen import PauseScreen
from ui.playing_screen import PlayingScreen

RESET_SPOT = (56, 56)   # middle of the HUD reset button
PAUSE_SPOT = (140, 56)  # middle of the HUD pause button


class TestPlayingScreen(unittest.TestCase):
    """Tests for the game screen (Game is a mock)."""

    @classmethod
    def setUpClass(cls) -> None:
        start_pygame()

    def setUp(self) -> None:
        self.game = MagicMock()
        self.screen = PlayingScreen(self.game, 1)

    def launch(self) -> None:
        """Drag the bird back and let go."""
        x, y = self.screen.slingshot.bird_position
        self.screen.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=(x, y), button=1))
        self.screen.handle_event(pygame.event.Event(pygame.MOUSEMOTION, pos=(x - 60, y + 40)))
        self.screen.handle_event(pygame.event.Event(pygame.MOUSEBUTTONUP, pos=(x - 60, y + 40),
                                                    button=1))

    def test_level_setup(self) -> None:
        """Level 1 comes from Jason's Factory with birds, blocks and a cat."""
        self.assertEqual(self.screen.level_number, 1)
        self.assertGreater(len(self.screen.level.birds), 0)
        self.assertGreater(len(self.screen.level.objects), 0)
        self.assertGreater(len(self.screen.level.cats), 0)
        self.assertIs(self.screen.slingshot.bird, self.screen.level.birds[0])

    def test_missing_level(self) -> None:
        """Asking for a level the Factory doesn't have raises an error."""
        with patch("ui.playing_screen.Factory.create_level", return_value=None):
            with self.assertRaises(ValueError):
                PlayingScreen(self.game, 99)

    def test_no_slingshot(self) -> None:
        """If the level has no slingshot, asking for it raises an error."""
        self.screen.level.slingshot = None
        with self.assertRaises(ValueError):
            self.screen.slingshot

    def test_launch(self) -> None:
        """After launching, the bird is in the physics world and moves."""
        self.launch()
        bird = self.screen.slingshot.bird
        self.assertTrue(self.screen.slingshot.launched)
        self.assertIn(bird.body, self.screen.space.bodies)
        start = bird.body.position
        self.screen.update(0.05)
        self.assertNotEqual(bird.body.position, start)

    def bird_stops(self, cats_dead: bool) -> None:
        """Launch, then pretend the bird stopped (and whether every cat is gone)."""
        self.launch()
        with patch.object(pymunk.Body, "is_sleeping", new_callable=PropertyMock,
                          return_value=True), \
                patch.object(self.screen.level, "all_cats_dead", return_value=cats_dead):
            self.screen.update(0.016)

    def test_nothing_while_aiming(self) -> None:
        """No card while the bird is still on the slingshot."""
        self.screen.update(0.016)
        self.game.push.assert_not_called()
        self.assertFalse(self.screen.finished)

    def test_nothing_while_flying(self) -> None:
        """No card while the bird is still moving."""
        self.launch()
        self.screen.update(0.016)
        self.game.push.assert_not_called()

    def test_next_bird(self) -> None:
        """Cats left and birds left: the next bird goes on the slingshot."""
        first = self.screen.slingshot.bird
        self.bird_stops(cats_dead=False)
        self.assertIs(self.screen.slingshot.bird, self.screen.level.birds[1])
        self.assertIsNot(self.screen.slingshot.bird, first)
        self.assertFalse(self.screen.slingshot.launched)
        self.game.push.assert_not_called()

    def test_cleared_with_first_bird(self) -> None:
        """All cats gone with the first bird: cleared card, 3 stars."""
        self.bird_stops(cats_dead=True)
        card = self.game.push.call_args.args[0]
        self.assertIsInstance(card, LevelClearedScreen)
        self.assertEqual(card.stars, 3)
        self.assertTrue(self.screen.finished)
        self.game.record_stars.assert_called_once_with(1, 3)  # for level select

    def test_failed_on_last_bird(self) -> None:
        """Last bird stops and a cat is still there: failed card."""
        self.screen.level.bird_index = len(self.screen.level.birds) - 1
        self.assertEqual(self.screen.birds_left, 0)
        self.bird_stops(cats_dead=False)
        self.assertIsInstance(self.game.push.call_args.args[0], LevelFailedScreen)
        self.assertTrue(self.screen.finished)
        self.game.record_stars.assert_not_called()  # no stars for failing

    def test_card_only_once(self) -> None:
        """After the card goes up, more updates don't push another one."""
        self.bird_stops(cats_dead=True)
        with patch.object(pymunk.Body, "is_sleeping", new_callable=PropertyMock,
                          return_value=True):
            self.screen.update(0.016)
        self.game.push.assert_called_once()

    def test_r_resets(self) -> None:
        """R after a card puts bird 1 back on the slingshot and clears finished."""
        self.bird_stops(cats_dead=True)
        self.screen.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_r))
        self.assertIs(self.screen.slingshot.bird, self.screen.level.birds[0])
        self.assertEqual(
            self.screen.slingshot.bird.body.position,
            self.screen.slingshot.bird_position,
        )
        self.assertFalse(self.screen.slingshot.launched)
        self.assertFalse(self.screen.finished)
        self.assertEqual(self.screen.level.bird_index, 0)

    def test_score_follows_level(self) -> None:
        """The top-right score shows Jason's level score after each update."""
        self.screen.level.score = 600
        self.screen.update(0.016)
        self.assertEqual(self.screen.score_board.score, 600)

    def test_restart_resets_score(self) -> None:
        """Restarting puts the score back to 0."""
        self.screen.level.score = 600
        self.screen.update(0.016)
        self.screen.restart()
        self.assertEqual(self.screen.score_board.score, 0)

    def test_click_mid_flight_uses_ability(self) -> None:
        """Clicking while the bird flies uses its ability."""
        self.launch()
        with patch.object(self.screen.slingshot.bird, "use_ability") as ability:
            self.click((900, 400))
            ability.assert_called_once()

    def test_no_ability_before_launch(self) -> None:
        """Clicking before the launch doesn't use the ability."""
        with patch.object(self.screen.slingshot.bird, "use_ability") as ability:
            self.click((900, 400))
            ability.assert_not_called()

    def test_no_ability_after_level_ends(self) -> None:
        """Once a card is up, clicks don't trigger abilities."""
        self.bird_stops(cats_dead=True)
        with patch.object(self.screen.slingshot.bird, "use_ability") as ability:
            self.click((900, 400))
            ability.assert_not_called()

    def test_hud_click_mid_flight_is_not_ability(self) -> None:
        """Clicking pause while the bird flies pauses, it doesn't boost."""
        self.launch()
        with patch.object(self.screen.slingshot.bird, "use_ability") as ability:
            self.click(PAUSE_SPOT)
            ability.assert_not_called()

    def test_fast_bird_really_speeds_up(self) -> None:
        """Level 2: after bird 1, a click mid-flight doubles the fast bird's speed."""
        self.screen = PlayingScreen(self.game, 2)
        self.bird_stops(cats_dead=False)            # bird 1 done, the fast bird loads
        fast = self.screen.slingshot.bird
        self.assertEqual(type(fast).__name__, "FastBird")
        self.launch()
        before = fast.body.velocity.length
        self.click((900, 400))
        self.assertAlmostEqual(fast.body.velocity.length, before * 2)
        self.click((900, 400))                      # only works once per bird
        self.assertAlmostEqual(fast.body.velocity.length, before * 2)

    def test_particles_subscribed(self) -> None:
        """The particles are listening to the damage watcher."""
        self.assertEqual(self.screen.damage_watcher.listener_count, 1)

    def test_damage_makes_particles(self) -> None:
        """Hurting a cat makes debris fly."""
        self.screen.level.cats[0].take_damage(50)
        self.screen.update(0.016)
        self.assertGreater(len(self.screen.particles.particles), 0)

    def test_restart_clears_particles(self) -> None:
        """Restarting removes the debris and doesn't count the heal as damage."""
        self.screen.level.cats[0].take_damage(50)
        self.screen.update(0.016)
        self.screen.restart()
        self.screen.update(0.016)
        self.assertEqual(self.screen.particles.particles, ())

    def click(self, pos: tuple[int, int]) -> None:
        """Press and let go at the same spot."""
        self.screen.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=pos, button=1))
        self.screen.handle_event(pygame.event.Event(pygame.MOUSEBUTTONUP, pos=pos, button=1))

    def test_escape_pauses(self) -> None:
        """Esc puts the pause card on top of the level."""
        self.screen.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))
        self.game.push.assert_called_once()
        self.assertIsInstance(self.game.push.call_args.args[0], PauseScreen)

    def test_other_key(self) -> None:
        """Other keys don't do anything."""
        self.screen.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_q))
        self.game.push.assert_not_called()
        self.game.show_main_menu.assert_not_called()

    def test_has_hud(self) -> None:
        """The screen has the pause + reset buttons."""
        self.assertEqual(len(self.screen.hud.buttons), 2)

    def test_pause_button(self) -> None:
        """The HUD pause button pushes the pause card."""
        self.click(PAUSE_SPOT)
        self.assertIsInstance(self.game.push.call_args.args[0], PauseScreen)

    def test_reset_button(self) -> None:
        """The HUD reset button puts the bird back."""
        self.launch()
        self.screen.update(0.05)
        self.click(RESET_SPOT)
        self.assertFalse(self.screen.slingshot.launched)
        self.assertEqual(
            self.screen.slingshot.bird.body.position,
            self.screen.slingshot.bird_position,
        )

    def test_press_on_hud_doesnt_aim(self) -> None:
        """Pressing on a HUD button and dragging off doesn't grab the bird."""
        with patch.object(self.screen.slingshot, "handle_event") as sling:
            self.screen.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN,
                                                        pos=PAUSE_SPOT, button=1))
            sling.assert_not_called()

    def test_draw(self) -> None:
        """Drawing the level doesn't crash."""
        self.screen.draw(pygame.Surface((1280, 720)))


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
