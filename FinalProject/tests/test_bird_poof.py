#! /usr/bin/env python3

"""Unit tests for bird_poof.py."""

__author__ = "Riley Valdez"
__date__ = "2026/12/08"
__license__ = "MIT"
__version__ = "0.1.0"
__maintainer__ = "Riley Valdez"

import unittest
from unittest.mock import MagicMock

import pygame

from tests.helpers import blank_image, start_pygame
from ui import theme
from ui.bird_poof import feather_color, is_gone, poof


class TestBirdPoof(unittest.TestCase):
    """Tests for the feather puff when a bird is used up."""

    @classmethod
    def setUpClass(cls) -> None:
        start_pygame()

    def test_no_image_is_white(self) -> None:
        """A bird with no sprite gets white feathers."""
        self.assertEqual(feather_color(MagicMock(base_image=None)), theme.WHITE)

    def test_see_through_image_is_white(self) -> None:
        """A sprite that's all see-through also gets white feathers."""
        self.assertEqual(feather_color(MagicMock(base_image=blank_image())), theme.WHITE)

    def test_solid_color(self) -> None:
        """A solid red sprite gives red feathers."""
        image = blank_image()
        image.fill((255, 0, 0, 255))
        self.assertEqual(feather_color(MagicMock(base_image=image)), (255, 0, 0))

    def test_poof_hides_bird(self) -> None:
        """poof hides the bird and sends out two bursts."""
        bird = MagicMock(base_image=None)
        bird.body.position = pygame.Vector2(100, 200)
        particles = MagicMock()
        self.assertFalse(is_gone(bird))
        poof(bird, particles)
        self.assertTrue(is_gone(bird))
        self.assertEqual(particles.burst.call_count, 2)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
