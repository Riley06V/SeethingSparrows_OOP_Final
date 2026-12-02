#! /usr/bin/env python3

"""The playing screen: one level being played, built by Jason's level Factory."""

from __future__ import annotations

__author__ = "Riley Valdez"
__date__ = "2026/12/02"
__license__ = "MIT"
__version__ = "0.8.0"
__maintainer__ = "Riley Valdez"

from typing import TYPE_CHECKING

import pygame
import pymunk

from ui import theme
from ui.bird_poof import poof
from ui.end_screens import LevelClearedScreen, LevelFailedScreen, stars_for
from ui.hud import Hud, ScoreBoard
from ui.particles import DamageWatcher, ParticleSystem
from ui.pause_screen import PauseScreen
from ui.screens import Screen
from level import Level
from level_factory import Factory
from objects import Bird
from slingshot import Slingshot

if TYPE_CHECKING:  # pragma: no cover - type hints only
    from game import Game


class PlayingScreen(Screen):
    """One level being played."""

    GRAVITY: tuple[float, float] = (0.0, 980.0)  # +y is down on screen, so this pulls down
   
    def __init__(self, game: Game, level: int = 1) -> None:
        """Build the physics world and ask the Factory for the level."""
        super().__init__(game)
        self.__level_number: int = level
        self.__space = pymunk.Space()
        self.__space.gravity = self.GRAVITY
        self.__space.sleep_time_threshold = 0.5  # still for 0.5s = asleep (used for the end check)
        self.__add_walls()
        background = pygame.image.load(str(theme.ASSETS_DIR / "background.png")).convert()
        self.__background = pygame.transform.scale(background, (theme.WIDTH, theme.HEIGHT))

        # Jason's Factory makes all the birds, blocks and cats for this level number
        built = Factory().create_level(self.__space, level)
        if built is None:
            raise ValueError(f"level {level} doesn't exist yet")
        self.__level: Level = built
        self.__finished: bool = False  # True once a cleared/failed card went up
        self.__hud = Hud(self.pause, self.restart)  # pause + reset buttons, top-left
        self.__score_board = ScoreBoard()           # score, top-right
        # watcher notices when blocks/cats lose health, particles subscribe to it
        self.__particles = ParticleSystem()
        self.__damage = DamageWatcher([*self.__level.objects, *self.__level.cats])
        self.__damage.subscribe(self.__particles.on_damage)
        # Observer Pattern: Level tells when bird is retired
        self.__level.on_bird_retired(self.__poof)

    @property
    def level_number(self) -> int:
        """Which level this is."""
        return self.__level_number

    @property
    def level(self) -> Level:
        """Jason's Level object (birds, blocks, cats)."""
        return self.__level

    @property
    def space(self) -> pymunk.Space:
        """The physics world."""
        return self.__space

    @property
    def slingshot(self) -> Slingshot:
        """The slingshot Jason's Level is using right now."""
        if self.__level.slingshot is None:
            raise ValueError("this level has no slingshot")
        return self.__level.slingshot

    @property
    def finished(self) -> bool:
        """True once the level is over (cleared or failed)."""
        return self.__finished

    def __add_walls(self) -> None:
        """Static walls around the edges of the window."""
        static_body = pymunk.Body(body_type=pymunk.Body.STATIC)  # never moves
        w, h = theme.WIDTH, theme.HEIGHT
        walls = [
            pymunk.Segment(static_body, (0, h), (w, h), 5),  # floor
            pymunk.Segment(static_body, (0, 0), (w, 0), 5),  # ceiling
            pymunk.Segment(static_body, (0, 0), (0, h), 5),  # left
            pymunk.Segment(static_body, (w, 0), (w, h), 5),  # right
        ]
        for wall in walls:
            wall.friction = 0.8    # how grippy
            wall.elasticity = 0.5  # how bouncy
        self.__space.add(static_body, *walls)

    @property
    def hud(self) -> Hud:
        """The pause and reset buttons."""
        return self.__hud

    @property
    def score_board(self) -> ScoreBoard:
        """The score in the top-right corner."""
        return self.__score_board

    @property
    def particles(self) -> ParticleSystem:
        """The debris bits flying around."""
        return self.__particles

    @property
    def damage_watcher(self) -> DamageWatcher:
        """Watches blocks and cats for damage."""
        return self.__damage

    def pause(self) -> None:
        """Put the pause card on top. The level stops updating under it."""
        self.game.push(PauseScreen(self.game, self))

    def restart(self) -> None:
        """Put everything back where the level started."""
        self.__level.reset_stuff()  # Jason's reset for every bird, block and cat (and bird_index)
        self.__level.slingshot = self.__level.create_slingshot()  # first bird back on
        self.__score_board.set_score(self.__level.score)  # back to 0
        self.__particles.clear()
        self.__damage.reset()  # everything is back to full health
        self.__finished = False

    def handle_event(self, event: pygame.event.Event) -> None:
        """R restarts, Esc pauses, HUD buttons first, then the Level (ability or slingshot). """
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                self.restart()
            elif event.key == pygame.K_ESCAPE:
                self.pause()
                return
        if self.__hud.handle_event(event):
            return  # a HUD button got clicked, don't also aim the slingshot
        if event.type == pygame.MOUSEBUTTONDOWN and self.__hud.covers(event.pos):
            return  # pressing on a HUD button shouldn't grab the bird
        if not self.__finished:
            self.__level.handle_level_event(event)  #Checking event to handle
   
    @property
    def birds_left(self) -> int:
        """Birds still waiting in line after the one on the slingshot."""
        return self.__level.birds_left()

    def update(self, dt: float) -> None:
        """Step the physics, then once the bird stops, decide what happens next."""
        self.__space.step(dt)
        self.__score_board.set_score(self.__level.score)  # goes up as cats get knocked out
        self.__damage.check()          # anything hurt this frame? -> particles burst
        self.__particles.update(dt)
        if self.__finished:
            return  # a card is already up
        self.__level.level_update(dt)
        if not self.__level.bird_done():
            return  # still aiming, or the bird is still moving
        self.__level.retire_bird()  # out of physics, then __poof gets called
        if self.__level.all_cats_dead():
            self.__end(cleared=True)
        elif self.birds_left > 0:
            self.__level.load_next_bird()
        else:
            self.__end(cleared=False)

    def __poof(self, bird: Bird) -> None:
        """Jason's level retired this bird: hide it with poof"""
        poof(bird, self.__particles)

    def __end(self, cleared: bool) -> None:
        """Level over: put the cleared or failed card on top."""
        self.__finished = True
        if cleared:
            has_next = self.__level_number + 1 in Factory.LEVELS
            stars = stars_for(self.birds_left)
            self.game.record_stars(self.__level_number, stars)  # for the level select screen
            card = LevelClearedScreen(self.game, self, int(self.__level.score), stars, has_next)
            self.game.push(card)
        else:
            self.game.push(LevelFailedScreen(self.game, self))

    def draw(self, surface: pygame.Surface) -> None:
        """Background, level,  particles, HUD + score."""
        surface.blit(self.__background, (0, 0))
        self.__level.draw_level(surface)
        self.__particles.draw(surface)
        self.__hud.draw(surface)
        self.__score_board.draw(surface)
