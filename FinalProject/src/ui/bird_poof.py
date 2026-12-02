#! /usr/bin/env python3

"""Gets rid of used birds with a puff of feathers.

Once a launched bird stops moving, it disappears and leaves a burst of
particles in its own color, so old birds don't pile up in the level.
"""

from __future__ import annotations

__author__ = "Riley Valdez"
__date__ = "2026/11/30"
__license__ = "MIT"
__version__ = "0.1.0"
__maintainer__ = "Riley Valdez"

import pygame
import pymunk

from objects import Bird
from ui import theme
from ui.particles import ParticleSystem


def feather_color(bird: Bird) -> theme.Color:
    """Average color of the bird's sprite, skipping the see-through pixels."""
    if bird.base_image is None:
        return theme.WHITE
    # shrink to 8x8 first so I only have to look at 64 pixels
    small = pygame.transform.scale(bird.base_image, (8, 8))
    solid = [small.get_at((x, y)) for x in range(8) for y in range(8)]
    solid = [pixel for pixel in solid if pixel.a > 200]
    if not solid:
        return theme.WHITE
    return (sum(p.r for p in solid) // len(solid),
            sum(p.g for p in solid) // len(solid),
            sum(p.b for p in solid) // len(solid))


def poof(bird: Bird, space: pymunk.Space, particles: ParticleSystem) -> None:
    """Take a used bird out of the level with a puff of feathers."""
    pos = (bird.body.position.x, bird.body.position.y)
    if bird.body in space.bodies and bird.physics_shape is not None:
        space.remove(bird.body, bird.physics_shape)
    bird.current_image = None  # Object.draw skips anything without an image
    color = feather_color(bird)
    shade = (color[0] * 2 // 3, color[1] * 2 // 3, color[2] * 2 // 3)  # darker version
    particles.burst(pos, color, 20, speed=260)
    particles.burst(pos, shade, 10, speed=170)  # darker bits so it shows up on the sky too


def is_gone(bird: Bird) -> bool:
    """True once poof() has hidden this bird (bird.reset() brings it back)."""
    return bird.current_image is None
