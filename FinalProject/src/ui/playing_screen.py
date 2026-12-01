#! /usr/bin/env python3

"""The playing screen: one level being played, built by Jason's level Factory."""

from __future__ import annotations

__author__ = "Riley Valdez"
__date__ = "2026/11/30"
__license__ = "MIT"
__version__ = "0.7.0"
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
from slingshot import Slingshot

if TYPE_CHECKING:  # pragma: no cover - type hints only
    from ui.game import Game


class PlayingScreen(Screen):
    """One level being played."""

    GRAVITY: tuple[float, float] = (0.0, 980.0)  # +y is down on screen, so this pulls down
    SLING_POS: tuple[int, int] = (150, 500)       # where the slingshot holds the bird
    MAX_FLIGHT: float = 10.0  # a bird that still hasn't stopped after this long counts as done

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
        # Mikel's slingshot holds one bird at a time, Jason's level keeps the line of birds
        self.__slingshot = Slingshot(self.__space, self.__level.current_bird(), *self.SLING_POS)
        self.__finished: bool = False  # True once a cleared/failed card went up
        self.__hud = Hud(self.pause, self.restart)  # pause + reset buttons, top-left
        self.__score_board = ScoreBoard()           # score, top-right
        # watcher notices when blocks/cats lose health, particles subscribe to it
        self.__particles = ParticleSystem()
        self.__damage = DamageWatcher(self.__level.objects + self.__level.cats)
        self.__damage.subscribe(self.__particles.on_damage)
        self.__flight_time: float = 0.0  # seconds since the current bird was launched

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
        """The slingshot."""
        return self.__slingshot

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
        self.__slingshot = Slingshot(self.__space, self.__level.current_bird(), *self.SLING_POS)
        self.__score_board.set_score(self.__level.score)  # back to 0
        self.__particles.clear()
        self.__damage.reset()  # everything is back to full health, don't count that as damage
        self.__flight_time = 0.0
        self.__finished = False

    def handle_event(self, event: pygame.event.Event) -> None:
        """R restarts, Esc pauses, HUD buttons first, then ability clicks, then the slingshot."""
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
        if self.__is_ability_click(event):
            self.__slingshot.bird.use_ability()  # fast bird speeds up, basic bird does nothing
            return
        self.__slingshot.handle_event(event)

    def __is_ability_click(self, event: pygame.event.Event) -> bool:
        """A left click while the bird is flying (and the level isn't over)."""
        return (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
                and self.__slingshot.launched and not self.__finished)

    @property
    def birds_left(self) -> int:
        """Birds still waiting in line after the one on the slingshot."""
        return len(self.__level.birds) - self.__level.bird_index - 1

    def update(self, dt: float) -> None:
        """Step the physics, then once the bird stops, decide what happens next."""
        self.__space.step(dt)
        self.__score_board.set_score(self.__level.score)  # goes up as cats get knocked out
        self.__damage.check()          # anything hurt this frame? -> particles burst
        self.__particles.update(dt)
        if self.__finished or not self.__slingshot.launched:
            return  # still aiming, or a card is already up
        self.__flight_time += dt
        if not self.__bird_done():
            return  # bird is still moving
        self.__retire_bird()
        if self.__level.all_cats_dead():
            self.__end(cleared=True)
        elif self.birds_left > 0:
            self.__load_next_bird()
        else:
            self.__end(cleared=False)

    def __bird_done(self) -> bool:
        """The bird stopped, or it's been rolling around too long."""
        return (self.__slingshot.bird.body.is_sleeping
                or self.__flight_time >= self.MAX_FLIGHT)

    def __retire_bird(self) -> None:
        """Poof the used bird so it doesn't stay lying around the level."""
        poof(self.__slingshot.bird, self.__space, self.__particles)
        self.__slingshot.in_space = False  # tell the slingshot it isn't in the space anymore

    def __load_next_bird(self) -> None:
        """Put the next bird in line on the slingshot."""
        # I move the index myself instead of calling get_next_bird(), so running
        # out of birds shows my card instead of closing the window
        self.__level.bird_index += 1
        self.__slingshot = Slingshot(self.__space, self.__level.current_bird(), *self.SLING_POS)
        self.__flight_time = 0.0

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
        """Background, slingshot back, level, slingshot front, particles, HUD + score."""
        surface.blit(self.__background, (0, 0))
        self.__slingshot.draw_back(surface)   # back arm behind the birds
        self.__slingshot.draw_bands(surface)
        self.__slingshot.draw_trajectory(surface)  # Mikel's aiming dots, behind the level
        self.__level.draw_level(surface)
        self.__slingshot.draw_front(surface)  # front arm over the bird, so it sits in the fork
        self.__particles.draw(surface)
        self.__hud.draw(surface)
        self.__score_board.draw(surface)
