"""Handles slingshot dragging and launching."""

__author__ = "Mikel Kratzer"
__date__ = "2026/12/01"

from pathlib import Path
import math

import pygame
import pymunk

from objects import Bird


class Slingshot:
    """Manages slingshot interaction, bird launching, and drawing."""

    def __init__(self,
                 space: pymunk.Space,
                 bird: Bird,
                 x: float, y: float,
                 max_drag: float = 100,
                 launch_multiplier: float = 10,
                 ground_y: float = 720) -> None:

        self.space: pymunk.Space = space
        self.bird: Bird = bird
        self.position: pymunk.Vec2d = pymunk.Vec2d(x, y)

        # Bird's resting position relative to the slingshot.
        self.bird_offset: pymunk.Vec2d = pymunk.Vec2d(-15, 50)
        self.bird_position: pymunk.Vec2d = self.position + self.bird_offset

        self.bird.body.position = self.bird_position

        self.ground_y: float = ground_y
        self.max_drag: float = max_drag
        self.launch_multiplier: float = launch_multiplier

        self.dragging: bool = False
        self.launched: bool = False

        # Check whether bird is currently in physics space
        body_exists = bird.body in space.bodies
        shape_exists = bird.physics_shape in space.shapes

        if body_exists != shape_exists:
            raise RuntimeError("Bird body and physics shape are out of sync.")

        self.in_space: bool = body_exists

        # Remove bird from physics until it is launched
        if self.in_space:
            self.remove_bird_from_space()
            self.in_space = False

        # Load slingshot images
        assets_dir = Path(__file__).resolve().parent.parent / "assets"

        self.back_image: pygame.Surface = pygame.image.load(
            str(assets_dir / "SlingshotBack.png")).convert_alpha()
        self.front_image: pygame.Surface = pygame.image.load(
            str(assets_dir / "SlingshotFront.png")).convert_alpha()

    def handle_event(self, event: pygame.event.Event) -> None:
        """Handle mouse input for dragging and releasing the bird."""

        if self.launched:
            return

        # Start dragging when clicking on the bird
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                mouse_pos = pymunk.Vec2d(*event.pos)
                bird_pos = self.bird.body.position

                if mouse_pos.get_distance(bird_pos) <= self.bird.radius:
                    self.dragging = True

        # Launch when releasing the mouse
        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1 and self.dragging:
                self.launch()

        # Move bird while dragging
        elif event.type == pygame.MOUSEMOTION:
            if self.dragging:
                mouse_pos = pymunk.Vec2d(*event.pos)

                # Calculate pull distance
                pull = mouse_pos - self.bird_position

                # Restrict to within max_drag
                if pull.length > self.max_drag:
                    pull = pull.normalized() * self.max_drag

                # Update bird position
                self.bird.body.position = self.bird_position + pull

    def remove_bird_from_space(self) -> None:
        """Remove the bird's body and shape from the physics space."""

        if self.bird.physics_shape is None:
            raise RuntimeError("Bird does not have a physics shape.")

        self.space.remove(self.bird.body, self.bird.physics_shape)

    def launch(self) -> None:
        """Launch the bird in the opposite direction of the pull."""

        direction = self.bird_position - self.bird.body.position
        self.dragging = False

        # Return bird to anchor if barely pulled
        if direction.length < 5:
            self.bird.body.position = self.bird_position
            return

        # Calculate launch velocity
        velocity = direction * self.launch_multiplier

        # Let the bird handle its own launch
        if self.bird.launch((velocity.x, velocity.y)):
            self.in_space = True
            self.launched = True

    def reset(self) -> None:
        """Reset slingshot state, remove bird from physics."""

        # Remove bird from physics
        if self.in_space:
            self.remove_bird_from_space()
            self.in_space = False

        self.dragging = False
        self.launched = False

    def draw_back(self, screen: pygame.Surface) -> None:
        """Draw the back portion of the slingshot."""

        image_rect = self.back_image.get_rect()

        # Align bottom of base with ground
        image_rect.midbottom = (round(self.position.x), round(self.ground_y))

        screen.blit(self.back_image, image_rect)

    def draw_front(self, screen: pygame.Surface) -> None:
        """Draw the front portion of the slingshot."""

        # Align front image with back image
        x_offset = -31.0
        y_offset = -5.0
        image_rect = self.back_image.get_rect()
        image_rect.midbottom = (round(self.position.x + x_offset), round(self.ground_y + y_offset))

        screen.blit(self.front_image, image_rect.topleft)

    def draw_bands(self, screen: pygame.Surface) -> None:
        """Draw the slingshot bands."""

        # define left and rich anchors to attach to
        left_anchor = self.bird_position + (-25, 5)
        right_anchor = self.bird_position + (25, 5)

        band_color = (70, 40, 20)  # dark brown
        band_width = 8

        if not self.launched:
            bird_position = self.bird.body.position

            # draw lines connecting to the bird before launch
            pygame.draw.line(screen, band_color, left_anchor, bird_position, band_width)
            pygame.draw.line(screen, band_color, right_anchor, bird_position, band_width)
        else:
            # Return the bands to their resting position after launch
            resting_point = self.bird_position + (0, 5)

            # draw a smooth arc between anchors
            arc_rect = pygame.Rect(left_anchor.x, resting_point.y - 20,
                                   right_anchor.x - left_anchor.x, 40)
            pygame.draw.arc(screen, band_color, arc_rect, math.pi, 2 * math.pi, band_width)

    def draw_trajectory(self, screen: pygame.Surface) -> None:
        """Draw the projected trajectory while dragging the bird."""

        if not self.dragging:
            return

        direction = self.bird_position - self.bird.body.position
        velocity = direction * self.launch_multiplier
        gravity = self.space.gravity
        initial_pos = self.bird.body.position

        # Calculate and draw trajectory points at regular time intervals
        for dt in range(1, 20):  # dt = time step
            time = dt * 0.1
            pos = initial_pos + velocity * time + 0.5 * gravity * time**2
            if pos.y >= self.ground_y:  # do not let trajectory go through the floor
                break

            # draw the dot
            pygame.draw.circle(screen, (100, 100, 100), (int(pos.x), int(pos.y)), 3)
