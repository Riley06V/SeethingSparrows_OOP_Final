"""Unit and property-based tests for src/slingshot.py (100% coverage)."""

from collections.abc import Iterator
from unittest.mock import MagicMock, patch

import pygame
import pymunk
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from objects import BasicBird, Object
from slingshot import Slingshot

__author__ = "Jason Bryant"
__date__ = "2026/12/08"


class TestSlingshot:
    """Tests for Slingshot initialization, input, launching, reset, and drawing."""

    @staticmethod
    def _fake_load(_path: str) -> MagicMock:
        """Return a mock image whose convert_alpha() yields a real Surface."""
        mock_img = MagicMock()
        mock_img.convert_alpha.return_value = pygame.Surface(
            (60, 120), pygame.SRCALPHA
        )
        return mock_img

    @pytest.fixture(autouse=True)
    def mock_pygame_assets(self) -> Iterator[None]:
        """Patch image loading for both objects.py and slingshot.py."""
        Object._loaded_assets.clear()
        with (
            patch("objects.Path.is_file", return_value=True),
            patch("objects.pygame.image.load", side_effect=self._fake_load),
            patch("slingshot.pygame.image.load", side_effect=self._fake_load),
        ):
            yield
        Object._loaded_assets.clear()

    @staticmethod
    def _make_slingshot(
        in_space: bool = False, ground_y: float = 720
    ) -> tuple[pymunk.Space, BasicBird, Slingshot]:
        """Helper to build a fresh Space, BasicBird, and Slingshot."""
        space = pymunk.Space()
        space.gravity = (0, 980)
        bird = BasicBird(space, 100, 500, radius=20, bounce=0.5, mass=10)
        if in_space:
            bird.add_to_space()
        sling = Slingshot(
            space, bird, 150, 500, max_drag=100, launch_multiplier=10, ground_y=ground_y
        )
        return space, bird, sling

    def test_init_removes_bird_already_in_space(self) -> None:
        """If bird starts in the physics space, Slingshot removes it until launch."""
        space, bird, sling = self._make_slingshot(in_space=True)
        assert sling.in_space is False
        assert bird.body not in space.bodies
        assert bird.physics_shape not in space.shapes

    def test_init_raises_when_body_and_shape_out_of_sync(self) -> None:
        """Slingshot raises RuntimeError if only body (or only shape) is in space."""
        space = pymunk.Space()
        bird = BasicBird(space, 100, 500, radius=20, bounce=0.5, mass=10)
        space.add(bird.body)  # body in space, shape missing

        with pytest.raises(RuntimeError, match="out of sync"):
            Slingshot(space, bird, 150, 500)

    def test_handle_event_mouse_lifecycle(self) -> None:
        """Clicking bird starts drag, non-left/outside clicks are ignored, release launches."""
        _space, _bird, sling = self._make_slingshot()
        anchor = sling.bird_position

        # Right-click and far-away left-click do nothing
        sling.handle_event(
            pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=3, pos=tuple(anchor))
        )
        assert sling.dragging is False
        sling.handle_event(
            pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(900, 900))
        )
        assert sling.dragging is False

        # Mouse motion and button up while not dragging do nothing
        sling.handle_event(pygame.event.Event(pygame.MOUSEMOTION, pos=(100, 550)))
        sling.handle_event(
            pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=(100, 550))
        )
        sling.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE))
        assert sling.launched is False

        # Left-click on bird starts dragging
        sling.handle_event(
            pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=tuple(anchor))
        )
        assert sling.dragging is True

        # Drag within max_drag
        target = (anchor.x - 40, anchor.y + 20)
        sling.handle_event(pygame.event.Event(pygame.MOUSEMOTION, pos=target))
        assert sling.bird.body.position.x == pytest.approx(target[0])
        assert sling.bird.body.position.y == pytest.approx(target[1])

        # Release launches the bird
        sling.handle_event(pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=target))
        assert sling.dragging is False
        assert sling.launched is True
        assert sling.in_space is True

        # Events after launch are ignored
        sling.handle_event(
            pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=tuple(anchor))
        )
        assert sling.dragging is False

    @settings(max_examples=40)
    @given(
        dx=st.floats(
            min_value=-400.0, max_value=400.0, allow_nan=False, allow_infinity=False
        ),
        dy=st.floats(
            min_value=-400.0, max_value=400.0, allow_nan=False, allow_infinity=False
        ),
    )
    def test_drag_clamps_to_max_drag(self, dx: float, dy: float) -> None:
        """Dragging never pulls the bird further than max_drag from the anchor."""
        _space, _bird, sling = self._make_slingshot()
        sling.dragging = True
        anchor = sling.bird_position

        sling.handle_event(
            pygame.event.Event(pygame.MOUSEMOTION, pos=(anchor.x + dx, anchor.y + dy))
        )
        dist = sling.bird.body.position.get_distance(anchor)
        assert dist <= sling.max_drag + 1e-6

    def test_remove_bird_from_space_without_shape_raises(self) -> None:
        """remove_bird_from_space raises RuntimeError when bird has no physics shape."""
        _space, bird, sling = self._make_slingshot()
        bird.physics_shape = None
        with pytest.raises(RuntimeError, match="does not have a physics shape"):
            sling.remove_bird_from_space()

    def test_launch_short_pull_snaps_back(self) -> None:
        """Pulling less than 5px cancels the launch and snaps bird back to anchor."""
        _space, bird, sling = self._make_slingshot()
        bird.body.position = sling.bird_position + (2, 2)
        sling.dragging = True

        sling.launch()
        assert sling.dragging is False
        assert sling.launched is False
        assert bird.body.position == sling.bird_position

    def test_launch_when_bird_launch_returns_false(self) -> None:
        """If bird.launch() rejects the launch, slingshot stays unlaunched."""
        _space, bird, sling = self._make_slingshot()
        bird.body.position = sling.bird_position + (-50, 0)

        with patch.object(bird, "launch", return_value=False):
            sling.launch()

        assert sling.launched is False
        assert sling.in_space is False

    def test_reset_in_space_and_not_in_space(self) -> None:
        """reset() removes bird from physics if in_space and clears dragging."""
        space, bird, sling = self._make_slingshot()

        # Reset when not in space
        sling.dragging = True
        sling.reset()
        assert sling.in_space is False
        assert sling.dragging is False

        # Launch, then reset when in space
        bird.body.position = sling.bird_position + (-50, 0)
        sling.launch()
        assert sling.in_space is True
        assert bird.body in space.bodies

        sling.reset()
        assert sling.in_space is False
        assert sling.dragging is False
        assert bird.body not in space.bodies

    def test_draw_back_front_and_bands(self) -> None:
        """draw_back, draw_front, and both branches of draw_bands render cleanly."""
        _space, _bird, sling = self._make_slingshot()
        screen = pygame.Surface((1280, 720))

        mock_screen = MagicMock(spec=pygame.Surface)
        sling.draw_back(mock_screen)
        sling.draw_front(mock_screen)
        assert mock_screen.blit.call_count == 2

        # Unlaunched -> two lines
        with (
            patch("slingshot.pygame.draw.line") as mock_line,
            patch("slingshot.pygame.draw.arc") as mock_arc,
        ):
            sling.launched = False
            sling.draw_bands(screen)
            assert mock_line.call_count == 2
            mock_arc.assert_not_called()

            # Launched -> resting arc
            sling.launched = True
            sling.draw_bands(screen)
            mock_arc.assert_called_once()

    def test_draw_trajectory_branches(self) -> None:
        """draw_trajectory handles not dragging, ground cutoff, and full arc."""
        _space, bird, sling = self._make_slingshot(ground_y=720)
        screen = pygame.Surface((1280, 720))

        with patch("slingshot.pygame.draw.circle") as mock_circle:
            # Not dragging -> early return
            sling.dragging = False
            sling.draw_trajectory(screen)
            mock_circle.assert_not_called()

            # Dragging downward -> hits ground_y and breaks early
            sling.dragging = True
            bird.body.position = sling.bird_position + (-20, -40)  # launches downward
            sling.draw_trajectory(screen)
            assert mock_circle.call_count < 19

            # High ground_y -> completes all 19 points without breaking
            mock_circle.reset_mock()
            sling.ground_y = 100000
            bird.body.position = sling.bird_position + (-80, 80)
            sling.draw_trajectory(screen)
            assert mock_circle.call_count == 19
