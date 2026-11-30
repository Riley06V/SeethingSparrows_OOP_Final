#! /usr/bin/env python3

"""Level select: a button for every level Jason's factory has, with best stars.

Where the stars live:
    This screen doesn't store anything. Every time it draws, it asks
    Game.best_stars(n) for each level. Game (the Singleton) keeps one dict of
    {level: best stars}. PlayingScreen calls Game.record_stars() when a level
    is cleared, and a worse run never lowers the best.
    It's only in memory, not saved to a file, so stars reset when the game closes.
"""

from __future__ import annotations

__author__ = "Riley Valdez"
__date__ = "2026/11/29"
__license__ = "MIT"
__version__ = "0.1.0"
__maintainer__ = "Riley Valdez"

import math
from typing import TYPE_CHECKING, Callable, Sequence

import pygame

from level_factory import Factory
from ui import theme
from ui.background import Background
from ui.buttons import Clickable, menu_button
from ui.end_screens import MAX_STARS, star_points
from ui.screens import Screen

if TYPE_CHECKING:  # pragma: no cover - type hints only
    from ui.game import Game


class LevelSelectScreen(Screen):
    """Title, a grid of level buttons with stars under them, and Back."""

    BACKGROUND_FILE: str = "menu.png"   # same background as the main menu
    PER_ROW: int = 5                    # most buttons in one row
    BUTTON_SIZE: int = 120              # square level buttons
    GAP_X: int = 170                    # center to center, left/right
    GAP_Y: int = 200                    # center to center, row to row (room for stars)
    FIRST_ROW_Y: int = 280

    def __init__(self, game: Game, levels: Sequence[int] | None = None) -> None:
        """levels defaults to every level in Factory.LEVELS (tests can pass their own)."""
        super().__init__(game)
        self.__background = Background(theme.ASSETS_DIR / "backgrounds" / self.BACKGROUND_FILE)
        self.__title: pygame.Surface = theme.outlined_text(
            "SELECT LEVEL", 80, theme.YELLOW, theme.DARK, 6)
        self.__levels: list[int] = sorted(levels if levels is not None else Factory.LEVELS)
        self.__buttons: dict[int, Clickable] = {}
        total = len(self.__levels)
        for i, number in enumerate(self.__levels):
            self.__buttons[number] = menu_button(
                str(number), self.spot(i, total), (self.BUTTON_SIZE, self.BUTTON_SIZE),
                self.__starter(number), primary=True, font_size=56)
        self.__back: Clickable = menu_button(
            "BACK", (theme.WIDTH // 2, theme.HEIGHT - 70), (220, 60), self.back, font_size=26)

    @classmethod
    def per_row(cls, total: int) -> int:
        """Buttons per row, evened out: 6 levels = 3 + 3 instead of 5 + 1."""
        rows = max(1, math.ceil(total / cls.PER_ROW))
        return math.ceil(total / rows)

    @classmethod
    def spot(cls, index: int, total: int) -> tuple[int, int]:
        """Center of button number index out of total. Each row is centered on the screen."""
        per_row = cls.per_row(total)
        row, col = divmod(index, per_row)
        in_row = min(per_row, total - row * per_row)  # last row can be shorter
        row_width = (in_row - 1) * cls.GAP_X
        x = theme.WIDTH // 2 - row_width // 2 + col * cls.GAP_X
        return x, cls.FIRST_ROW_Y + row * cls.GAP_Y

    @property
    def levels(self) -> list[int]:
        """The level numbers shown, in order."""
        return list(self.__levels)

    @property
    def buttons(self) -> list[Clickable]:
        """Level buttons in order, then Back last."""
        return [self.__buttons[n] for n in self.__levels] + [self.__back]

    def __starter(self, number: int) -> Callable[[], None]:
        """Make the click action for one level button."""
        # a separate function per button so each one remembers its own number
        def start() -> None:
            self.game.start_level(number)
        return start

    def back(self) -> None:
        """Back to the main menu."""
        self.game.show_main_menu()

    def handle_event(self, event: pygame.event.Event) -> None:
        """Esc goes back, clicks go to the buttons."""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.back()
            return
        for button in self.buttons:
            if button.handle_event(event):
                break

    def update(self, dt: float) -> None:
        """Nothing moves on this screen."""

    def star_centers(self, index: int) -> list[tuple[int, int]]:
        """Where the 3 little stars go under the button at this index."""
        x, y = self.spot(index, len(self.__levels))
        below = y + self.BUTTON_SIZE // 2 + 40  # under the button's shadow
        return [(x + dx, below) for dx in (-36, 0, 36)]

    def draw(self, surface: pygame.Surface) -> None:
        """Background, title, buttons, then each level's best stars."""
        self.__background.draw(surface)
        surface.blit(self.__title, self.__title.get_rect(center=(theme.WIDTH // 2, 110)))
        for button in self.buttons:
            button.draw(surface)
        for i, number in enumerate(self.__levels):
            earned = self.game.best_stars(number)
            for s, center in enumerate(self.star_centers(i)[:MAX_STARS]):
                color = theme.YELLOW if s < earned else theme.GRAY
                points = star_points(center, 15, 7)
                pygame.draw.polygon(surface, color, points)
                pygame.draw.polygon(surface, theme.DARK, points, 3)
