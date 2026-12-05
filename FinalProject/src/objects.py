"""Definitions for all game objects."""

__author__ = "Mikel Kratzer"
__date__ = "2026/12/01"

import math
from pathlib import Path
from typing import ClassVar, TypedDict

import pygame
import pymunk


class PhysicsState(TypedDict):
    """Stores an object's initial physics state."""

    position: pymunk.Vec2d
    velocity: pymunk.Vec2d
    angle: float
    angular_velocity: float


class Object:
    """Base class for all game objects."""

    # Guarantees each image is loaded only once.
    _loaded_assets: ClassVar[dict[str, pygame.Surface]] = {}

    def __init__(self,
                 space: pymunk.Space,
                 asset_name: str,
                 mass: float,
                 moment: float = 1,
                 damaged_asset_name: str | None = None,
                 image_size: tuple[int, int] | None = None,
                 image_rotation: float = 0) -> None:

        self.mass: float = mass
        self.space: pymunk.Space = space

        # Pymunk setup
        self.body: pymunk.Body = pymunk.Body(mass, moment)
        self.physics_shape: pymunk.Shape | None = None

        # Initialize image attributes
        self.base_image: pygame.Surface | None = None
        self.damaged_image: pygame.Surface | None = None
        self.current_image: pygame.Surface | None = self.base_image

        # Load and prepare images
        surface = self.get_asset(asset_name)
        damaged_surface = (self.get_asset(damaged_asset_name)
                           if damaged_asset_name is not None else None)

        self.set_images(surface, damaged_surface, size=image_size, rotation=image_rotation)

        # Initial physics state for resetting
        self.initial_state: PhysicsState | None = None

    def get_asset(self, name: str) -> pygame.Surface:
        """Return a cached asset surface, loading it the first time it is requested."""

        assets = {
            # Birds
            "basic_bird": "LeaderBird.png",
            "fast_bird": "FastBird.png",

            # Cats
            "small_cat": "SmallCat.png",
            "small_cat_damaged": "Damaged_SmallCat.png",
            "medium_cat": "MediumCat.png",
            "medium_cat_damaged": "Damaged_MediumCat.png",
            "large_cat": "LargeCat.png",
            "large_cat_damaged": "Damaged_LargeCat.png",

            # Wood blocks
            "wood_crate": "Wood_Crate.png",
            "wood_crate_damaged": "Damaged_Wood_Crate.png",
            "wood_box": "Wood_Box.png",
            "wood_box_damaged": "Damaged_Wood_Box.png",
            "wood_beam": "WoodTwoByFour.png",
            "wood_beam_damaged": "Damaged_WoodTwoByFour.png",

            # Stone blocks
            "stone_crate": "Stone_Crate.png",
            "stone_crate_damaged": "Damaged2_Stone_Crate.png",
            "stone_box": "Stone_Box.png",
            "stone_box_damaged": "Damaged2_Stone_Box.png",
            "stone_beam": "StoneTwoByFour.png",
            "stone_beam_damaged": "Damaged2_StoneTwoByFour.png",

            # Glass blocks
            "glass_crate": "Glass_Crate.png",
            "glass_crate_damaged": "Damaged_Glass_Crate.png",
            "glass_box": "Glass_Box.png",
            "glass_box_damaged": "Damaged_Glass_Box.png",
            "glass_beam": "GlassTwoByFour.png",
            "glass_beam_damaged": "Damaged_GlassTwoByFour.png"
        }

        if name not in assets:
            raise ValueError(f"Unknown asset: {name}")

        if name not in Object._loaded_assets:
            # looks in FinalProject/src/assets/
            path = Path(__file__).resolve().parent.parent / "assets" / assets[name]
            if not path.is_file():
                raise FileNotFoundError(f"Asset not found: {path}")

            # convert_alpha requires the Pygame display to be initialized
            Object._loaded_assets[name] = pygame.image.load(str(path)).convert_alpha()

        return Object._loaded_assets[name]

    def set_images(self, surface: pygame.Surface,
                   damaged_surface: pygame.Surface | None = None,
                   size: tuple[int, int] | None = None,
                   rotation: float = 0) -> None:
        """Set normal and damaged images, optionally rotating and scaling them."""

        normal_image = surface.copy()
        damaged_image = (damaged_surface.copy()
                         if damaged_surface is not None else None)

        # case when object rotates the image (vertical_beam)
        if rotation:
            normal_image = pygame.transform.rotate(normal_image, rotation)
            if damaged_image is not None:
                damaged_image = pygame.transform.rotate(damaged_image, rotation)

        # sizes image to fit the shape
        if size is not None:
            size = (int(size[0]), int(size[1]))
            normal_image = pygame.transform.scale(normal_image, size)

            if damaged_image is not None:
                damaged_image = pygame.transform.scale(damaged_image, size)

        self.base_image = normal_image
        self.damaged_image = damaged_image
        self.current_image = self.base_image

    def get_initial_state(self) -> None:
        """Save the initial physics state for resetting."""

        self.initial_state = {
            "position": pymunk.Vec2d(*self.body.position),
            "velocity": pymunk.Vec2d(*self.body.velocity),
            "angle": self.body.angle,
            "angular_velocity": self.body.angular_velocity
        }

    def add_to_space(self) -> None:
        """Add the object's body and shape to the physics space."""

        if self.physics_shape is None:
            raise RuntimeError("Cannot add an object without a physics shape.")

        self.space.add(self.body, self.physics_shape)

    def reset(self) -> None:
        """Restore the object's initial physics state."""

        if self.initial_state is None:
            return

        self.body.position = self.initial_state["position"]
        self.body.velocity = self.initial_state["velocity"]
        self.body.angle = self.initial_state["angle"]
        self.body.angular_velocity = self.initial_state["angular_velocity"]

        # Clear accumulated forces and torque
        self.body.force = pymunk.Vec2d(0, 0)
        self.body.torque = 0

        # Restore the normal image. Damageable subclasses restore health too.
        self.current_image = self.base_image

        # Wake body
        self.body.activate()

    def draw(self, screen: pygame.Surface) -> None:
        """Draw the object on the screen."""

        if self.current_image is None:
            return

        rotated_image = pygame.transform.rotate(
            self.current_image,
            math.degrees(-self.body.angle)
        )

        image_rect = rotated_image.get_rect()
        image_rect.center = (
            round(self.body.position.x),
            round(self.body.position.y)
        )

        screen.blit(rotated_image, image_rect)


class Ball(Object):
    """A circular physics object (birds and pigs)."""

    def __init__(self,
                 space: pymunk.Space,
                 x: float, y: float,
                 v_x: float, v_y: float,
                 asset_name: str,
                 radius: float,
                 bounce: float,
                 mass: float = 1,
                 damaged_asset_name: str | None = None,
                 add_to_space: bool = True) -> None:

        moment = pymunk.moment_for_circle(mass, 0, radius)
        image_size = (int(2 * radius), int(2 * radius))

        super().__init__(space, asset_name, mass, moment, damaged_asset_name, image_size)

        self.radius: float = radius
        self.bounce: float = bounce

        # Circular physics setup
        self.physics_shape = pymunk.Circle(self.body, radius)
        self.physics_shape.elasticity = bounce
        self.physics_shape.friction = 0.5

        # Initial position and velocity
        self.body.position = pymunk.Vec2d(x, y)
        self.body.velocity = pymunk.Vec2d(v_x, v_y)

        if add_to_space:
            self.add_to_space()
        self.get_initial_state()


class Damageable:
    """Mixin for objects that can receive damage."""

    # These image attributes are supplied by Object
    base_image: pygame.Surface | None
    damaged_image: pygame.Surface | None
    current_image: pygame.Surface | None

    def __init__(self, health: float, resistance: float, points: int) -> None:

        self.max_health: float = health
        self.health: float = health
        self.resistance: float = resistance
        self.points: int = points

        self.update_image()

    @property
    def is_destroyed(self) -> bool:
        """Return whether the object has been destroyed."""

        return self.health <= 0

    def take_damage(self, amount: float) -> float:
        """Reduce the object's health and update its image."""

        if amount <= 0 or self.is_destroyed:
            return 0

        damage = min(amount, self.health)
        self.health -= damage
        self.update_image()

        return damage

    def update_image(self) -> None:
        """Choose an image based on the object's remaining health."""

        if self.health <= 0:
            self.current_image = None
        elif self.health <= self.max_health / 2:
            self.current_image = self.damaged_image
        else:
            self.current_image = self.base_image

    def reset_damage(self) -> None:
        """Restore health and the normal image."""

        self.health = self.max_health
        self.update_image()


class Block(Object, Damageable):
    """A destructible rectangular block configured by material and shape."""

    # all materials and their attributes
    MATERIALS: ClassVar[dict[str, dict[str, float]]] = {
        "wood": {
            "density": 0.001,
            "resistance": 1,
            "durability": 100,
            "elasticity": 0.3,
            "friction": 0.8
        },
        "stone": {
            "density": 0.002,
            "resistance": 2,
            "durability": 200,
            "elasticity": 0.1,
            "friction": 0.8
        },
        "glass": {
            "density": 0.0005,
            "resistance": 0.5,
            "durability": 50,
            "elasticity": 0.2,
            "friction": 0.5
        }
    }

    # all shapes and their sizes
    SHAPES: ClassVar[dict[str, tuple[int, int]]] = {
        "crate": (60, 60),
        "box": (40, 40),
        "vertical_beam": (25, 120),
        "horizontal_beam": (120, 25)
    }

    def __init__(self,
                 space: pymunk.Space,
                 x: float, y: float,
                 v_x: float, v_y: float,
                 material: str, shape: str,
                 points: int = 100) -> None:

        self.material: str = material.lower()
        self.shape: str = shape.lower()

        material_properties = self.choose_material(self.material)
        self.dimensions: tuple[int, int] = self.choose_shape(self.shape)
        self.width, self.height = self.dimensions

        # Determine the appropriate normal and damaged asset names.
        if self.shape == "vertical_beam" or self.shape == "horizontal_beam":
            asset_shape = "beam"
        else:
            asset_shape = self.shape

        asset_name = f"{self.material}_{asset_shape}"
        damaged_asset_name = f"{asset_name}_damaged"

        # Determine mass and moment of inertia.
        area = self.width * self.height
        mass = material_properties["density"] * area
        moment = pymunk.moment_for_box(mass, self.dimensions)

        # Rotate the horizontal beam artwork for a vertical beam.
        image_rotation = 90 if self.shape == "vertical_beam" else 0

        super().__init__(space, asset_name, mass, moment, damaged_asset_name,
                         image_size=self.dimensions, image_rotation=image_rotation)

        # Rectangular physics setup
        self.physics_shape = pymunk.Poly.create_box(self.body, self.dimensions)
        self.physics_shape.elasticity = material_properties["elasticity"]
        self.physics_shape.friction = material_properties["friction"]

        # Initial position and velocity
        self.body.position = pymunk.Vec2d(x, y)
        self.body.velocity = pymunk.Vec2d(v_x, v_y)

        # Durability scales with the block's area.
        health = material_properties["durability"] * area / 2000

        Damageable.__init__(self, health, material_properties["resistance"], points)

        self.add_to_space()
        self.get_initial_state()

    def choose_material(self, material: str) -> dict[str, float]:
        """Return the properties associated with a material."""

        if material not in self.MATERIALS:
            raise ValueError(f"Unknown material: {material}")

        return self.MATERIALS[material]

    def choose_shape(self, shape: str) -> tuple[int, int]:
        """Return the dimensions associated with a block shape."""

        if shape not in self.SHAPES:
            raise ValueError(f"Unknown shape: {shape}")

        return self.SHAPES[shape]

    def reset(self) -> None:
        """Restore the block's initial physics state and health."""

        super().reset()
        self.reset_damage()


class Bird(Ball):
    """Base class for birds and their abilities."""

    def __init__(self,
                 space: pymunk.Space,
                 x: float, y: float,
                 asset_name: str,
                 radius: float,
                 bounce: float,
                 mass: float = 1) -> None:

        super().__init__(space, x, y, 0, 0, asset_name, radius, bounce, mass,
                         add_to_space=False)

        self.launched: bool = False
        self.ability_used: bool = False

    def launch(self, velocity: tuple[float, float] | None = None) -> bool:
        """Mark the bird as launched and optionally set its velocity."""

        if self.launched:
            return False

        if velocity is not None:
            self.body.velocity = pymunk.Vec2d(*velocity)

        self.add_to_space()
        self.launched = True
        self.body.activate()

        return True

    def use_ability(self) -> bool:
        """Use the bird's special ability, if it has one."""

        return False

    def reset(self) -> None:
        """Restore the bird and its ability state."""

        super().reset()
        self.launched = False
        self.ability_used = False


class BasicBird(Bird):
    """A bird without a special ability."""

    def __init__(self,
                 space: pymunk.Space,
                 x: float, y: float,
                 radius: float,
                 bounce: float,
                 mass: float = 1) -> None:

        super().__init__(space, x, y, "basic_bird", radius, bounce, mass)


class FastBird(Bird):
    """A bird that can increase its velocity after launch."""

    def __init__(self,
                 space: pymunk.Space,
                 x: float, y: float,
                 radius: float,
                 bounce: float,
                 speed_multiplier: float = 2,
                 mass: float = 1):

        super().__init__(space, x, y, "fast_bird", radius, bounce, mass)

        self.speed_multiplier: float = speed_multiplier

    def use_ability(self) -> bool:
        """Multiply the bird's velocity once after launch."""

        if not self.launched or self.ability_used:
            return False

        velocity = self.body.velocity

        if velocity.length == 0:
            return False

        self.body.velocity = pymunk.Vec2d(
            velocity.x * self.speed_multiplier,
            velocity.y * self.speed_multiplier
        )

        self.ability_used = True
        self.body.activate()

        return True


class Cat(Ball, Damageable):
    """A destructible circular enemy."""

    def __init__(self,
                 space: pymunk.Space,
                 x: float, y: float,
                 v_x: float, v_y: float,
                 radius: float,
                 health: float,
                 bounce: float,
                 size: str = "medium",
                 resistance: float = 1,
                 points: int = 500,
                 mass: float = 1) -> None:

        if size in ["small", "medium", "large"]:
            asset_name = f"{size}_cat"
            damaged_asset_name = f"{size}_cat_damaged"
        else:  # default is medium
            asset_name = "medium_cat"
            damaged_asset_name = "medium_cat_damaged"
        super().__init__(space, x, y, v_x, v_y, asset_name, radius, bounce, mass,
                         damaged_asset_name)

        Damageable.__init__(self, health, resistance, points)

    def reset(self) -> None:
        """Restore the cat's initial physics state and health."""

        super().reset()
        self.reset_damage()
