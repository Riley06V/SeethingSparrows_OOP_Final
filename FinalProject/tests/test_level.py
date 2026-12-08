"Unit tests for the Level class."

__author__ = "Mikel Kratzer"
__date__ = "2026/12/04"

import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pygame
from hypothesis import given, strategies as st

from tests.helpers import start_pygame
from level import Level
from objects import Object, Block, Cat, BasicBird


class FakeSpace:
    """Minimal physics space for testing Level."""

    def __init__(self):
        self.bodies = set()
        self.shapes = set()
        self.callbacks = []
        self.collision_callback = None

    def on_collision(self, **kwargs):
        """Handles collisions."""
        self.collision_callback = kwargs["post_solve"]

    def add(self, body, shape):
        """Add a body and shape to the space's bodies and shapes"""
        self.bodies.add(body)
        self.shapes.add(shape)

    def remove(self, body, shape):
        """Remove a body and shape from the space's body and shapes"""
        self.bodies.discard(body)
        self.shapes.discard(shape)

    def add_post_step_callback(self, callback, *args):
        """Manage post-step after collision."""
        self.callbacks.append((callback, args))


class TestLevel(unittest.TestCase):
    """Tests the behavior of Level."""

    @classmethod
    def setUpClass(cls):
        start_pygame()

    def setUp(self):
        self.space = FakeSpace()

        # Use real objects but avoid loading image files
        with patch.object(Object, "get_asset", return_value=pygame.Surface((10, 10))):
            self.block = Block(self.space, 100, 100, 0, 0, "wood", "crate")
            self.cat = Cat(self.space, 200, 100, 0, 0, 15, 1000, 0.5)
            self.bird = BasicBird(self.space, 150, 500, 15, 0.5)
            self.bird2 = BasicBird(self.space, 150, 500, 15, 0.5)

        self.level = Level(self.space, [self.block], 0, [self.bird, self.bird2], [self.cat])

    def test_initialization(self):
        """Initializes level attributes and collision handling."""

        self.assertEqual(self.level.score, 0)
        self.assertEqual(self.level.objects, [self.block])
        self.assertEqual(self.level.birds, [self.bird, self.bird2])
        self.assertEqual(self.level.cats, [self.cat])
        self.assertEqual(self.level.flight_time, 0.0)
        self.assertEqual(self.level.bird_index, 0)
        self.assertEqual(self.level.slingshot_position, (150, 500))
        self.assertIsNone(self.level.slingshot)

        self.assertEqual(self.level.shape_to_obj[self.block.physics_shape], self.block)
        self.assertEqual(self.level.shape_to_obj[self.cat.physics_shape], self.cat)
        self.assertEqual(self.space.collision_callback,
                         self.level._handle_collision)  # pylint: disable=protected-access

    def test_add_objects(self):
        """Adds blocks, birds, and cats to their respective lists."""

        with patch.object(Object, "get_asset", return_value=pygame.Surface((10, 10))):
            new_block = Block(self.space, 300, 100, 0, 0, "stone", "box")
            new_cat = Cat(self.space, 400, 100, 0, 0, 15, 1000, 0.5)
            new_bird = BasicBird(self.space, 150, 500, 15, 0.5)

        self.level.add_block(new_block)
        self.level.add_cat(new_cat)
        self.level.add_bird(new_bird)

        self.assertIn(new_block, self.level.objects)
        self.assertIn(new_cat, self.level.cats)
        self.assertIn(new_bird, self.level.birds)

        self.assertIs(self.level.shape_to_obj[new_block.physics_shape], new_block)
        self.assertIs(self.level.shape_to_obj[new_cat.physics_shape], new_cat)

        # Objects without shapes are still added to their lists
        new_block.physics_shape = None
        new_cat.physics_shape = None

        self.level.add_block(new_block)
        self.level.add_cat(new_cat)

        self.assertIn(new_block, self.level.objects)
        self.assertIn(new_cat, self.level.cats)

    def test_create_slingshot(self):
        """Creates a slingshot using the current bird and position."""
        with patch("level.Slingshot") as slingshot:
            result = self.level.create_slingshot()

        slingshot.assert_called_once_with(self.space, self.bird, 150, 500)
        self.assertEqual(result, slingshot.return_value)

    def test_handle_level_event(self):
        """Tests mouse events while a bird is launched or waiting."""

        self.level.slingshot = MagicMock()
        self.level.slingshot.launched = True
        self.level.slingshot.bird = MagicMock()

        event = pygame.event.Event(pygame.MOUSEBUTTONDOWN, {"button": 1})
        self.level.handle_level_event(event)
        self.level.slingshot.bird.use_ability.assert_called_once()
        self.level.slingshot.handle_event.assert_not_called()

        # An unlaunched bird should pass the event to the slingshot
        self.level.slingshot.launched = False
        self.level.handle_level_event(event)

        self.level.slingshot.handle_event.assert_called_once_with(event)

    def test_handle_level_event_without_slingshot(self):
        """Returns immediately when no slingshot exists."""

        self.level.slingshot = None
        event = pygame.event.Event(pygame.MOUSEBUTTONDOWN, {"button": 1})
        self.level.handle_level_event(event)
        self.assertIsNone(self.level.slingshot)

    def test_current_bird(self):
        """Returns the current bird or raises when none remain."""

        self.assertIs(self.level.current_bird(), self.bird)

        # Move forward in queue to second bird
        self.level.bird_index = 1
        self.assertIs(self.level.current_bird(), self.bird2)

        # No more birds in queue
        self.level.bird_index = len(self.level.birds)
        with self.assertRaises(IndexError):
            self.level.current_bird()

    @given(index=st.integers(min_value=0, max_value=10))
    def test_birds_left(self, index):
        """Calculates the number of birds remaining."""

        self.level.bird_index = index
        expected = max(0, len(self.level.birds) - index - 1)
        self.assertEqual(self.level.birds_left(), expected)

    def test_get_next_bird(self):
        """Advances to the next bird or checks for a loss."""

        # Check next bird is second bird and second index
        self.assertIs(self.level.get_next_bird(), self.bird2)
        self.assertEqual(self.level.bird_index, 1)

        with patch.object(self.level, "check_loss") as check_loss:
            self.assertIsNone(self.level.get_next_bird())

        # Check loss condition happens at end of bird queue
        self.assertEqual(self.level.bird_index, 2)
        check_loss.assert_called_once()

    def test_bird_done(self):
        """Checks whether a launched bird has finished its flight."""

        # No slingshot
        self.assertFalse(self.level.bird_done())

        self.level.slingshot = MagicMock()
        self.level.slingshot.launched = False
        self.assertFalse(self.level.bird_done())

        # Launched and sleeping
        self.level.slingshot.launched = True
        self.level.slingshot.bird.body = SimpleNamespace(is_sleeping=True)
        self.assertTrue(self.level.bird_done())

        # Awake but flight time has reached the maximum
        self.level.slingshot.bird.body.is_sleeping = False
        self.level.flight_time = self.level.MAX_FLIGHT
        self.assertTrue(self.level.bird_done())

        # Awake and still within the flight time
        self.level.flight_time = 0.0
        self.assertFalse(self.level.bird_done())

    def test_retire_bird(self):
        """Removes the active bird and notifies listeners."""

        # No slingshot means nothing happens.
        self.level.retire_bird()
        self.assertEqual(self.level.flight_time, 0.0)

        self.level.slingshot = MagicMock()
        self.level.slingshot.bird = self.bird

        self.space.add(self.bird.body, self.bird.physics_shape)

        listener = MagicMock()
        self.level.on_bird_retired(listener)

        self.level.flight_time = 3.0
        self.level.retire_bird()

        self.assertNotIn(self.bird.body, self.space.bodies)
        self.assertEqual(self.level.flight_time, 0.0)
        listener.assert_called_once_with(self.bird)

    def test_load_next_bird(self):
        """Advances the bird index and creates a new slingshot."""

        with patch.object(self.level, "create_slingshot") as create:
            result = self.level.load_next_bird()

        self.assertEqual(self.level.bird_index, 1)
        self.assertEqual(self.level.flight_time, 0.0)
        self.assertEqual(result, create.return_value)
        self.assertEqual(self.level.slingshot, create.return_value)
        create.assert_called_once()

    def test_collision_threshold_and_damage(self):
        """Tests the impact threshold and resulting block damage."""

        block = self.level.objects[0]
        original_health = block.health

        arbiter = SimpleNamespace(
            total_impulse=SimpleNamespace(length=800),
            shapes=(block.physics_shape,)
        )

        self.level._handle_collision(arbiter, self.space, None)  # pylint: disable=protected-access

        self.assertEqual(block.health, original_health)

        arbiter.total_impulse.length = 100000
        self.level._handle_collision(arbiter, self.space, None)  # pylint: disable=protected-access

        self.assertLess(block.health, original_health)

    def test_collision_with_cat(self):
        """Uses the lower impact threshold for cats."""

        cat = self.level.cats[0]
        original_health = cat.health

        arbiter = SimpleNamespace(
            total_impulse=SimpleNamespace(length=100000),
            shapes=(cat.physics_shape,)
        )

        self.level._handle_collision(arbiter, self.space, None)  # pylint: disable=protected-access

        self.assertLess(cat.health, original_health)

    def test_collision_destruction_and_ignored_objects(self):
        """Tests destruction and ignores objects that cannot take damage."""

        block = self.level.objects[0]
        block.health = 0.01

        arbiter = SimpleNamespace(
            total_impulse=SimpleNamespace(length=100000),
            shapes=(block.physics_shape,)
        )

        self.level._handle_collision(arbiter, self.space, None)  # pylint: disable=protected-access

        self.assertTrue(block.is_destroyed)
        self.assertEqual(len(self.space.callbacks), 1)

        bird = self.level.birds[0]
        arbiter.shapes = (bird.physics_shape,)

        self.level._handle_collision(arbiter, self.space, None)  # pylint: disable=protected-access

        self.assertEqual(len(self.space.callbacks), 1)

    def test_level_update(self):
        """Updates flight time only while a bird is launched."""

        self.assertIsNone(self.level.level_update(1.0))
        self.assertEqual(self.level.flight_time, 0.0)

        self.level.slingshot = MagicMock()
        self.level.slingshot.launched = False

        self.assertIsNone(self.level.level_update(1.0))
        self.assertEqual(self.level.flight_time, 0.0)

        self.level.slingshot.launched = True
        self.level.level_update(1.5)

        self.assertEqual(self.level.flight_time, 1.5)

    def test_remove_object(self):
        """Removes an object's body and shape when possible."""

        self.level._remove_object(self.space, self.block)  # pylint: disable=protected-access
        self.assertNotIn(self.block.body, self.space.bodies)
        self.assertNotIn(self.block.physics_shape, self.space.shapes)

        # Body already absent
        self.level._remove_object(self.space, self.block)  # pylint: disable=protected-access

        # Shape missing
        no_shape = SimpleNamespace(
            body=MagicMock(),
            physics_shape=None
        )
        self.space.bodies.add(no_shape.body)

        self.level._remove_object(self.space, no_shape)  # pylint: disable=protected-access
        self.assertIn(no_shape.body, self.space.bodies)

    def test_cat_status_and_loss_conditions(self):
        """Checks cat status and the level's win/loss conditions."""
        self.assertFalse(self.level.all_cats_dead())

        # Birds remain and cats are alive
        self.assertIsNone(self.level.check_loss())

        # No birds remain and cats are alive
        self.level.bird_index = len(self.level.birds)

        with patch("builtins.print"):
            self.assertTrue(self.level.check_loss())

        # All cats are dead
        self.space.remove(self.cat.body, self.cat.physics_shape)

        self.assertTrue(self.level.all_cats_dead())

        with patch("builtins.print"):
            self.assertFalse(self.level.check_loss())

        # An empty cat list is also considered all dead
        self.level.cats = []
        self.assertTrue(self.level.all_cats_dead())

    def test_reset_stuff(self):
        """Tests resetting the level and restoring physics objects."""

        block = self.level.objects[0]
        cat = self.level.cats[0]
        bird = self.level.birds[0]

        # Remove a block and cat so reset_stuff must restore them
        self.space.remove(block.body, block.physics_shape)
        self.space.remove(cat.body, cat.physics_shape)

        # Remove a bird from the space
        self.space.add(bird.body, bird.physics_shape)

        # Set non-default level values
        self.level.score = 100
        self.level.flight_time = 3.0
        self.level.bird_index = 1

        self.level.reset_stuff()

        self.assertEqual(self.level.score, 0)
        self.assertEqual(self.level.flight_time, 0.0)
        self.assertEqual(self.level.bird_index, 0)

        # Blocks and cats should be restored
        self.assertIn(block.body, self.space.bodies)
        self.assertIn(cat.body, self.space.bodies)

        # Birds should be removed
        self.assertNotIn(bird.body, self.space.bodies)

    def test_draw_level(self):
        """Draws objects and slingshot components in the level."""
        screen = MagicMock()

        self.block.draw = MagicMock()
        self.bird.draw = MagicMock()
        self.cat.draw = MagicMock()

        # Draw without a slingshot
        self.level.slingshot = None
        self.level.draw_level(screen)

        self.block.draw.assert_called_once_with(screen)
        self.bird.draw.assert_called_once_with(screen)
        self.cat.draw.assert_called_once_with(screen)

        # Draw with a slingshot
        self.level.slingshot = MagicMock()
        self.level.draw_level(screen)

        self.level.slingshot.draw_back.assert_called_once_with(screen)
        self.level.slingshot.draw_bands.assert_called_once_with(screen)
        self.level.slingshot.draw_trajectory.assert_called_once_with(screen)
        self.level.slingshot.draw_front.assert_called_once_with(screen)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
