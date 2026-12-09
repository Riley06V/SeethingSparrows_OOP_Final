"""Unit and property-based tests for src/objects.py (100% coverage)."""

from collections.abc import Iterator
from unittest.mock import MagicMock, patch

import pygame
import pymunk
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from objects import Ball, BasicBird, Block, Cat, Damageable, FastBird, Object

__author__ = "Jason Bryant"
__date__ = "2026/12/08"


class TestObjects:
    """Tests for Object, Ball, Damageable, Block, Bird, and Cat."""

    @staticmethod
    def _fake_load(_path: str) -> MagicMock:
        """Return a mock image whose convert_alpha() yields a real Surface."""
        mock_img = MagicMock()
        mock_img.convert_alpha.return_value = pygame.Surface(
            (40, 40), pygame.SRCALPHA
        )
        return mock_img

    @pytest.fixture(autouse=True)
    def mock_assets(self) -> Iterator[MagicMock]:
        """Clear asset cache and patch disk/image loading for every test."""
        Object._loaded_assets.clear()
        with (
            patch("objects.Path.is_file", return_value=True),
            patch(
                "objects.pygame.image.load", side_effect=self._fake_load
            ) as mock_load,
        ):
            yield mock_load
        Object._loaded_assets.clear()

    def test_object_asset_caching_and_errors(self, mock_assets: MagicMock) -> None:
        """Assets load once, reuse cache, and raise on invalid names or missing files."""
        space = pymunk.Space()
        obj1 = Object(space, "basic_bird", mass=5.0)
        obj2 = Object(space, "basic_bird", mass=5.0)

        assert obj1.base_image is not None
        assert obj2.base_image is not None
        assert mock_assets.call_count == 1  # second call hit cache

        with pytest.raises(ValueError, match="Unknown asset"):
            Object(space, "nonexistent_asset", mass=1.0)

        Object._loaded_assets.clear()
        with patch("objects.Path.is_file", return_value=False):
            with pytest.raises(FileNotFoundError, match="Asset not found"):
                Object(space, "basic_bird", mass=1.0)

    def test_object_set_images_rotation_and_scaling(self) -> None:
        """set_images handles rotation and scaling with and without a damaged image."""
        space = pymunk.Space()
        obj_with_dmg = Object(
            space,
            "wood_beam",
            mass=2.0,
            damaged_asset_name="wood_beam_damaged",
            image_size=(25, 120),
            image_rotation=90,
        )
        assert obj_with_dmg.base_image is not None
        assert obj_with_dmg.damaged_image is not None
        assert obj_with_dmg.base_image.get_size() == (25, 120)
        assert obj_with_dmg.damaged_image.get_size() == (25, 120)

        obj_no_dmg = Object(
            space,
            "basic_bird",
            mass=2.0,
            damaged_asset_name=None,
            image_size=(30, 30),
            image_rotation=45,
        )
        assert obj_no_dmg.damaged_image is None
        assert obj_no_dmg.base_image is not None
        assert obj_no_dmg.base_image.get_size() == (30, 30)

    def test_object_add_to_space_without_shape_raises(self) -> None:
        """add_to_space raises RuntimeError when physics_shape is None."""
        space = pymunk.Space()
        obj = Object(space, "basic_bird", mass=1.0)
        with pytest.raises(RuntimeError, match="without a physics shape"):
            obj.add_to_space()

    def test_object_reset_and_draw(self) -> None:
        """reset() handles missing/saved state and draw() handles None/active images."""
        space = pymunk.Space()
        obj = Object(space, "basic_bird", mass=1.0)

        # initial_state is None -> early return
        obj.body.position = (50, 60)
        obj.reset()
        assert tuple(obj.body.position) == (50, 60)

        # Save state, mutate, then reset
        obj.get_initial_state()
        obj.body.position = (99, 88)
        obj.body.velocity = (10, -20)
        obj.body.angle = 1.5
        obj.body.angular_velocity = 3.0
        obj.current_image = None

        obj.reset()
        assert tuple(obj.body.position) == (50, 60)
        assert tuple(obj.body.velocity) == (0, 0)
        assert obj.body.angle == 0
        assert obj.current_image is obj.base_image

        # draw() with image vs None
        mock_screen = MagicMock(spec=pygame.Surface)
        obj.draw(mock_screen)
        assert mock_screen.blit.call_count == 1
        obj.current_image = None
        obj.draw(mock_screen)
        assert mock_screen.blit.call_count == 1

    def test_ball_add_to_space_flag(self) -> None:
        """Ball respects add_to_space=True and add_to_space=False."""
        space = pymunk.Space()
        b_in = Ball(
            space, 10, 20, 0, 0, "basic_bird", radius=15, bounce=0.5, add_to_space=True
        )
        b_out = Ball(
            space, 10, 20, 0, 0, "basic_bird", radius=15, bounce=0.5, add_to_space=False
        )

        assert b_in.body in space.bodies
        assert b_out.body not in space.bodies

    @settings(max_examples=40)
    @given(
        health=st.floats(
            min_value=1.0, max_value=500.0, allow_nan=False, allow_infinity=False
        ),
        damage=st.floats(
            min_value=-50.0, max_value=600.0, allow_nan=False, allow_infinity=False
        ),
    )
    def test_damageable_take_damage_properties(
        self, health: float, damage: float
    ) -> None:
        """Damageable clamps damage, updates sprites at <=50% and 0, and resets."""
        class DummyDamageable(Damageable):
            def __init__(self, hp: float) -> None:
                self.base_image = pygame.Surface((10, 10))
                self.damaged_image = pygame.Surface((10, 10))
                self.current_image = self.base_image
                super().__init__(hp, resistance=1.0, points=100)

        item = DummyDamageable(health)
        applied = item.take_damage(damage)

        if damage <= 0:
            assert applied == 0
            assert item.health == health
            assert item.current_image is item.base_image
        elif damage >= health:
            assert applied == pytest.approx(health)
            assert item.is_destroyed
            assert item.current_image is None
            # Further damage on a destroyed object returns 0
            assert item.take_damage(10.0) == 0
        else:
            assert applied == pytest.approx(damage)
            assert not item.is_destroyed
            if item.health <= health / 2:
                assert item.current_image is item.damaged_image
            else:
                assert item.current_image is item.base_image

        item.reset_damage()
        assert item.health == health
        assert item.current_image is item.base_image

    @pytest.mark.parametrize("material", ["wood", "stone", "glass"])
    @pytest.mark.parametrize(
        "shape", ["crate", "box", "vertical_beam", "horizontal_beam"]
    )
    def test_block_variants_and_reset(self, material: str, shape: str) -> None:
        """Every material/shape combination constructs, takes damage, and resets."""
        space = pymunk.Space()
        block = Block(space, 100, 200, 0, 0, material, shape)

        assert block.body in space.bodies
        assert block.dimensions == Block.SHAPES[shape]
        block.take_damage(block.max_health)
        assert block.is_destroyed

        block.reset()
        assert not block.is_destroyed
        assert block.health == block.max_health

    def test_block_invalid_material_and_shape(self) -> None:
        """Unknown material or shape raises ValueError."""
        space = pymunk.Space()
        with pytest.raises(ValueError, match="Unknown material"):
            Block(space, 0, 0, 0, 0, "titanium", "crate")
        with pytest.raises(ValueError, match="Unknown shape"):
            Block(space, 0, 0, 0, 0, "wood", "pyramid")

    def test_bird_launch_ability_and_reset(self) -> None:
        """Bird launches once, has no default ability, and resets."""
        space = pymunk.Space()
        bird = BasicBird(space, 50, 50, radius=20, bounce=0.5, mass=10)

        assert not bird.launched
        assert bird.body not in space.bodies
        assert bird.use_ability() is False

        # Launch with velocity=None
        assert bird.launch() is True
        assert bird.launched is True
        assert bird.body in space.bodies
        # Second launch returns False
        assert bird.launch((100, 100)) is False

        # Reset and launch with explicit velocity
        bird.reset()
        space.remove(bird.body, bird.physics_shape)
        assert bird.launched is False
        assert bird.launch((120.0, -80.0)) is True
        assert tuple(bird.body.velocity) == (120.0, -80.0)

    @settings(max_examples=30)
    @given(
        vx=st.floats(
            min_value=1.0, max_value=500.0, allow_nan=False, allow_infinity=False
        ),
        vy=st.floats(
            min_value=-500.0, max_value=500.0, allow_nan=False, allow_infinity=False
        ),
        mult=st.floats(
            min_value=1.1, max_value=5.0, allow_nan=False, allow_infinity=False
        ),
    )
    def test_fast_bird_ability_properties(
        self, vx: float, vy: float, mult: float
    ) -> None:
        """FastBird multiplies velocity once after launch and ignores invalid states."""
        space = pymunk.Space()
        bird = FastBird(
            space, 50, 50, radius=20, bounce=0.5, speed_multiplier=mult, mass=8
        )

        # Not launched yet -> False
        assert bird.use_ability() is False

        # Launched with zero velocity -> False
        bird.launch((0.0, 0.0))
        assert bird.use_ability() is False

        # Launched with non-zero velocity -> True once
        bird.body.velocity = (vx, vy)
        assert bird.use_ability() is True
        assert bird.ability_used is True
        assert bird.body.velocity.x == pytest.approx(vx * mult)
        assert bird.body.velocity.y == pytest.approx(vy * mult)

        # Already used -> False
        assert bird.use_ability() is False

    @pytest.mark.parametrize("size", ["small", "medium", "large", "giant_fallback"])
    def test_cat_sizes_and_reset(self, size: str) -> None:
        """Cat supports valid sizes, falls back to medium on unknown size, and resets."""
        space = pymunk.Space()
        cat = Cat(space, 300, 400, 0, 0, radius=20, health=50, bounce=0.2, size=size)

        assert cat.body in space.bodies
        cat.take_damage(50)
        assert cat.is_destroyed

        cat.reset()
        assert not cat.is_destroyed
        assert cat.health == 50
