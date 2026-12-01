"""Handles slingshot dragging and launching."""

from pathlib import Path
import math

import pygame
import pymunk


class Slingshot:
    """Manages dragging and launching the bird."""

    def __init__(self, space, bird, x, y, max_drag=100,
                 launch_multiplier=10, ground_y=720):
        self.space = space
        self.bird = bird
        self.position = pymunk.Vec2d(x, y)

        # Bird's resting position relative to the slingshot.
        self.bird_offset = pymunk.Vec2d(-15, 50)

        self.position = pymunk.Vec2d(x, y)
        self.bird_position = self.position + self.bird_offset

        self.bird.body.position = self.bird_position

        self.ground_y = ground_y
        self.max_drag = max_drag
        self.launch_multiplier = launch_multiplier

        self.dragging = False
        self.launched = False

        # Check whether bird is currently in physics space
        body_exists = bird.body in space.bodies
        shape_exists = bird.physics_shape in space.shapes

        if body_exists != shape_exists:
            raise RuntimeError("Bird body and physics shape are out of sync.")

        self.in_space = body_exists

        # Remove bird from physics until it is launched
        if self.in_space:
            self.space.remove(
                self.bird.body,
                self.bird.physics_shape
            )
            self.in_space = False

        # Load slingshot images
        assets_dir = Path(__file__).resolve().parent.parent / "assets"

        self.back_image = pygame.image.load(str(assets_dir / "SlingshotBack.png")).convert_alpha()
        self.front_image = pygame.image.load(str(assets_dir / "SlingshotFront.png")).convert_alpha()

    def handle_event(self, event) -> None:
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
        if self.bird.launch(velocity):
            self.in_space = True
            self.launched = True

    def reset(self) -> None:
        """Reset slingshot state."""

        # Remove bird from physics simulation
        if self.in_space:
            self.space.remove(self.bird.body, self.bird.physics_shape)
            self.in_space = False

        self.dragging = False
        self.launched = False

    def draw_back(self, screen: pygame.Surface) -> None:
        """Draw the back portion of the slingshot."""

        image_rect = self.back_image.get_rect()

        # Align bottom of base with ground
        image_rect.midbottom = (self.position.x, self.ground_y)

        screen.blit(self.back_image, image_rect)

    def draw_front(self, screen: pygame.Surface) -> None:
        """Draw the front portion of the slingshot."""

        # Align front image with back image
        x_offset = -31.0
        y_offset = -5.0
        image_rect = self.back_image.get_rect()
        image_rect.midbottom = (self.position.x + x_offset, self.ground_y + y_offset)

        screen.blit(self.front_image, image_rect.topleft)

    def draw_bands(self, screen: pygame.Surface) -> None:
        """Draw the slingshot bands."""

        left_anchor = self.bird_position + (-25, 5)
        right_anchor = self.bird_position + (25, 5)

        band_color = (70, 40, 20)
        band_width = 8

        if not self.launched:
            # Connect both bands to the bird before launch.
            bird_position = self.bird.body.position

            pygame.draw.line(screen, band_color, left_anchor, bird_position, band_width)
            pygame.draw.line(screen, band_color, right_anchor, bird_position, band_width)
        else:
            # Return the bands to their resting position.
            resting_point = self.bird_position + (0, 5)

            arc_rect = pygame.Rect(left_anchor.x, resting_point.y - 20,
                                   right_anchor.x - left_anchor.x, 40)

            pygame.draw.arc(screen, band_color, arc_rect, math.pi, 2*math.pi, band_width)

    def draw_trajectory(self, screen: pygame.Surface) -> None:
        """Draw the projected trajectory while dragging the bird."""

        if not self.dragging:
            return

        direction = self.bird_position - self.bird.body.position
        v = direction * self.launch_multiplier  # velocity
        g = self.space.gravity  # gravity
        x_0 = self.bird.body.position  # starting position

        for dt in range(1, 20):  # dt = time step
            t = dt * 0.1  # time
            x = x_0 + v*t + 0.5*g*t**2  # position
            if x.y >= self.ground_y:  # do not let trajectory go through the floor
                break

            # draw the dot
            pygame.draw.circle(screen, (100, 100, 100), (int(x.x), int(x.y)), 3)
