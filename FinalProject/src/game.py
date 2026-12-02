#! /usr/bin/env python3

"""The Game manager (Singleton) that owns the window and the screen stack.

Only one window and one clock should ever exist, so ``Game()`` always
returns the same object, like the manager classes in A1-A3.

Screens live on a stack. Full screens replace the top; overlays (pause,
level cleared) are pushed on top and popped off again, so the game under a
pause menu is kept exactly as it was.

Game is also the one place player progress lives: the best stars for each
level (record_stars / best_stars). PlayingScreen writes them, LevelSelectScreen
reads them. They're kept in memory only, so they reset when the game closes.
"""

from __future__ import annotations

__author__ = "Riley Valdez"
__date__ = "2026/11/29"
__license__ = "MIT"
__version__ = "0.2.0"
__maintainer__ = "Riley Valdez"

from typing import Any

import pygame

from ui import theme
from ui.screens import Screen


class EmptyScreenStackError(IndexError):
    """Raised when something needs a screen but the stack is empty."""


class Game:
    """Singleton: owns the window, clock, screen stack and best stars."""

    _instance: Game | None = None  # the one shared Game, None until it's made

    def __new__(cls, *args: Any, **kwargs: Any) -> Game:
        """Create the one Game the first time; return it every time after."""
        # __new__ runs before __init__ and picks which object you get back.
        # This is the Singleton part: build once, then keep returning that one.
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self) -> None:
        """Open the window once (later calls do nothing)."""
        # Python still runs __init__ on every Game(), so this flag stops a
        # second Game() from opening another window or wiping the stack.
        if self._initialized:
            return
        self._initialized: bool = True
        pygame.init()
        self.__surface: pygame.Surface = pygame.display.set_mode((theme.WIDTH, theme.HEIGHT))
        pygame.display.set_caption(theme.TITLE)
        self.__clock: pygame.time.Clock = pygame.time.Clock()
        # last item is the active screen, e.g. [PlayingScreen, PauseScreen]
        self.__stack: list[Screen] = []
        self.__running: bool = False
        self.__best_stars: dict[int, int] = {}  # {level: best stars}, e.g. {1: 3, 2: 1}

    @classmethod
    def reset_instance(cls) -> None:
        """Forget the singleton (used by tests to start fresh)."""
        cls._instance = None

    # ---- window and screen stack ----

    @property
    def surface(self) -> pygame.Surface:
        """The window's drawing surface."""
        return self.__surface

    @property
    def running(self) -> bool:
        """True while the main loop is going."""
        return self.__running

    @property
    def screens(self) -> tuple[Screen, ...]:
        """The stack, bottom first (a copy, so it can't be edited from outside)."""
        return tuple(self.__stack)

    @property
    def top(self) -> Screen:
        """The active screen.

        Raises:
            EmptyScreenStackError: if no screen has been shown yet.
        """
        if not self.__stack:
            raise EmptyScreenStackError("no screen on the stack")
        return self.__stack[-1]

    def push(self, screen: Screen) -> None:
        """Put a screen on top (used for overlays)."""
        self.__stack.append(screen)

    def pop(self) -> Screen:
        """Remove and return the top screen (e.g. closing the pause menu).

        Raises:
            EmptyScreenStackError: if the stack is empty.
        """
        if not self.__stack:
            raise EmptyScreenStackError("no screen to pop")
        return self.__stack.pop()

    def replace(self, screen: Screen) -> None:
        """Clear the stack and show only ``screen`` (used for full screens)."""
        self.__stack.clear()
        self.__stack.append(screen)

    # ---- going to screens ----
    # These import inside the method on purpose: those screens import Game
    # too, so importing them at the top of this file would be an import loop.

    def show_main_menu(self) -> None:
        """Go to the main menu."""
        from ui.main_menu import MainMenuScreen
        self.replace(MainMenuScreen(self))

    def show_level_select(self) -> None:
        """Go to the level select screen."""
        from ui.level_select import LevelSelectScreen
        self.replace(LevelSelectScreen(self))

    def start_level(self, level: int = 1) -> None:
        """Start playing a level."""
        from ui.playing_screen import PlayingScreen
        self.replace(PlayingScreen(self, level))

    # ---- player progress ----

    def best_stars(self, level: int) -> int:
        """Most stars earned on a level so far (0 if never cleared)."""
        return self.__best_stars.get(level, 0)

    def record_stars(self, level: int, stars: int) -> None:
        """Remember stars for a level, only if they beat the old best."""
        self.__best_stars[level] = max(stars, self.best_stars(level))

    # ---- main loop ----

    def quit(self) -> None:
        """Stop the main loop after this frame."""
        self.__running = False

    def visible_screens(self) -> list[Screen]:
        """Screens to draw this frame: the top full screen and overlays above it."""
        # walk down past overlays to the first full screen, draw from there up
        # e.g. [Menu, Playing, Pause(overlay)] -> [Playing, Pause]
        start: int = len(self.__stack) - 1
        while start > 0 and self.__stack[start].is_overlay:
            start -= 1
        return self.__stack[max(start, 0):]

    def step(self, events: list[pygame.event.Event], dt: float) -> None:
        """Run one frame: only the top screen gets input; all visible draw."""
        for event in events:
            if event.type == pygame.QUIT:  # the window's X button
                self.quit()
        active: Screen = self.top
        for screen in self.visible_screens():
            if screen is active:
                screen.frame(events, dt, self.__surface)  # input, update, draw
            else:
                screen.draw(self.__surface)  # under an overlay: drawn but frozen

    def run(self) -> None:
        """Main loop: show the menu, then step until quit."""
        if not self.__stack:
            self.show_main_menu()
        self.__running = True
        while self.__running:
            # seconds since last frame (tick caps it at 60 FPS), so physics
            # moves the same speed even if a frame runs slow
            dt: float = self.__clock.tick(theme.FPS) / 1000
            self.step(pygame.event.get(), dt)
            pygame.display.flip()
        pygame.quit()
