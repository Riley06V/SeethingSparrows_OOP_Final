#! /usr/bin/env python3

"""The cards that pop up when a level ends: Level Failed and Level Cleared."""

from __future__ import annotations

__author__ = "Riley Valdez"
__date__ = "2026/11/29"
__license__ = "MIT"
__version__ = "0.1.0"
__maintainer__ = "Riley Valdez"

import math
from typing import TYPE_CHECKING

import pygame

from ui import theme
from ui.buttons import Disabled, menu_button
from ui.overlay import Overlay

if TYPE_CHECKING:  # pragma: no cover - type hints only
    from ui.game import Game
    from ui.playing_screen import PlayingScreen

RED: theme.Color = (214, 64, 52)     # failed banner
GREEN: theme.Color = (96, 176, 64)   # cleared banner
MAX_STARS: int = 3


def stars_for(birds_left: int) -> int:
    """1 star for clearing it, plus 1 for each bird I didn't need (max 3)."""
    return max(1, min(MAX_STARS, 1 + birds_left))


def star_points(center: tuple[int, int], outer: float,
                inner: float) -> list[tuple[float, float]]:
    """The 10 corners of a 5 point star, starting at the top point."""
    cx, cy = center
    points = []
    for i in range(10):
        radius = outer if i % 2 == 0 else inner  # points and dips take turns
        angle = math.radians(-90 + i * 36)       # -90 = straight up, 36 degrees apart
        points.append((cx + radius * math.cos(angle), cy + radius * math.sin(angle)))
    return points


class LevelFailedScreen(Overlay):
    """Out of birds with cats still standing: Retry or Main menu."""

    CARD_SIZE: tuple[int, int] = (460, 300)

    def __init__(self, game: Game, level: PlayingScreen) -> None:
        """Remember the level (for Retry) and lay out the 2 buttons."""
        super().__init__(game, "LEVEL FAILED", RED)
        self.__level: PlayingScreen = level
        cx = theme.WIDTH // 2
        top = self.card.top
        self.add_button(menu_button("RETRY", (cx, top + 130), (300, 70), self.retry,
                                    primary=True, font_size=34))
        self.add_button(menu_button("MAIN MENU", (cx, top + 230), (260, 56), self.main_menu,
                                    font_size=26))

    def retry(self) -> None:
        """Close the card and play the level again."""
        self.game.pop()
        self.__level.restart()

    def main_menu(self) -> None:
        """Leave the level."""
        self.game.show_main_menu()

    def handle_event(self, event: pygame.event.Event) -> None:
        """R retries, everything else goes to the buttons."""
        if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
            self.retry()
            return
        super().handle_event(event)


class LevelClearedScreen(Overlay):
    """Every cat is gone: score, stars, Next level, Replay, Main menu."""

    CARD_SIZE: tuple[int, int] = (460, 520)

    def __init__(self, game: Game, level: PlayingScreen, score: int, stars: int,
                 has_next: bool) -> None:
        """Remember the result and lay out the 3 buttons."""
        super().__init__(game, "LEVEL CLEARED", GREEN)
        if not 1 <= stars <= MAX_STARS:
            raise ValueError(f"stars must be 1-{MAX_STARS}, got {stars}")
        self.__level: PlayingScreen = level
        self.__score: int = score
        self.__stars: int = stars
        self.__score_text: pygame.Surface = theme.outlined_text(f"SCORE  {score:,}", 34, theme.DARK)
        cx = theme.WIDTH // 2
        top = self.card.top
        next_button = menu_button("NEXT LEVEL", (cx, top + 265), (300, 70), self.next_level,
                                  primary=True, font_size=34)
        if not has_next:
            next_button = Disabled(next_button, "NO MORE LEVELS YET")
        self.add_button(next_button)
        self.add_button(menu_button("REPLAY", (cx, top + 385), (260, 56), self.replay,
                                    font_size=26))
        self.add_button(menu_button("MAIN MENU", (cx, top + 465), (260, 56), self.main_menu,
                                    font_size=26))

    @property
    def score(self) -> int:
        """Points from Jason's level when it was cleared."""
        return self.__score

    @property
    def stars(self) -> int:
        """How many stars were earned (1-3)."""
        return self.__stars

    def star_centers(self) -> list[tuple[int, int]]:
        """Where the 3 stars go, in a row under the score."""
        cx, y = theme.WIDTH // 2, self.card.top + 160
        return [(cx + dx, y) for dx in (-80, 0, 80)]

    def next_level(self) -> None:
        """Start the level after this one."""
        self.game.start_level(self.__level.level_number + 1)

    def replay(self) -> None:
        """Close the card and play this level again."""
        self.game.pop()
        self.__level.restart()

    def main_menu(self) -> None:
        """Leave the level."""
        self.game.show_main_menu()

    def handle_event(self, event: pygame.event.Event) -> None:
        """R replays, everything else goes to the buttons."""
        if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
            self.replay()
            return
        super().handle_event(event)

    def draw(self, surface: pygame.Surface) -> None:
        """The normal card, then the score and stars on it."""
        super().draw(surface)
        score_spot = (theme.WIDTH // 2, self.card.top + 85)
        surface.blit(self.__score_text, self.__score_text.get_rect(center=score_spot))
        for i, center in enumerate(self.star_centers()):
            color = theme.YELLOW if i < self.__stars else theme.GRAY  # earned or not
            points = star_points(center, 34, 15)
            pygame.draw.polygon(surface, color, points)
            pygame.draw.polygon(surface, theme.DARK, points, 4)  # dark outline
