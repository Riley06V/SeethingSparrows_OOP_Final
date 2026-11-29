"""Handles slingshot dragging and launching."""

from pathlib import Path

import pygame
import pymunk


class Slingshot:
    """Manages dragging and launching the bird."""

    def __init__(self, space, bird, x, y, max_drag=100, launch_multiplier=10, ground_y=720):
        self.space = space
        self.bird = bird
        self.position = pymunk.Vec2d(x, y)

        self.ground_y = ground_y
        self.max_drag = max_drag
        self.launch_multiplier = launch_multiplier

        self.dragging = False
        self.launched = False
<<<<<<< Updated upstream
        self.in_space = True
=======
<<<<<<< Updated upstream
>>>>>>> Stashed changes

        # Load slingshot images
        assets_dir = Path(__file__).resolve().parent.parent / "assets"

        self.back_image = pygame.image.load(str(assets_dir / "SlingshotBack.png")).convert_alpha()
        self.front_image = pygame.image.load(str(assets_dir / "SlingshotFront.png")).convert_alpha()

        image_scale = 4

        # Scale slingshot images
        self.back_image = pygame.transform.scale_by(self.back_image, image_scale)

        self.front_image = pygame.transform.scale_by(self.front_image, image_scale)
=======
>>>>>>> Stashed changes

        # Check whether bird is currently in physics space
        body_exists = bird.body in space.bodies
        shape_exists = bird.physics_shape in space.shapes

        if body_exists != shape_exists:
            raise RuntimeError(
                "Bird body and physics shape are out of sync."
            )

        self.in_space = body_exists

        # Remove bird from physics until it is launched
        if self.in_space:
            self.space.remove(
                self.bird.body,
                self.bird.physics_shape
            )
            self.in_space = False

        # Load slingshot images
        assets_dir = (
            Path(__file__).resolve().parent.parent / "assets"
        )

        self.back_image = pygame.image.load(
            str(assets_dir / "SlingshotBack.png")
        ).convert_alpha()

        self.front_image = pygame.image.load(
            str(assets_dir / "SlingshotFront.png")
        ).convert_alpha()

        image_scale = 4

        # Scale slingshot images
        self.back_image = pygame.transform.scale_by(
            self.back_image, image_scale
        )

        self.front_image = pygame.transform.scale_by(
            self.front_image, image_scale
        )

    def handle_event(self, event):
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
                pull = mouse_pos - self.position

                # Restrict to within max_drag
                if pull.length > self.max_drag:
                    pull = pull.normalized() * self.max_drag

                # Update bird position
                self.bird.body.position = self.position + pull

    def launch(self):
        """Launch the bird in the opposite direction of the pull."""

        direction = self.position - self.bird.body.position

        self.dragging = False

        # Return bird to anchor if barely pulled
        if direction.length < 5:
            self.bird.body.position = self.position
            return

<<<<<<< Updated upstream
        # Calculate launch velocity
=======
<<<<<<< Updated upstream
=======
        # Calculate launch velocity
>>>>>>> Stashed changes
>>>>>>> Stashed changes
        velocity = direction * self.launch_multiplier

        # Bird handles adding itself to the physics space
        if self.bird.launch(velocity):
            self.in_space = True
            self.launched = True

    def reset(self):
        """Reset slingshot state."""

        # Remove bird from physics simulation
<<<<<<< Updated upstream
=======
<<<<<<< Updated upstream
        if self.in_space and self.bird.body in self.space.bodies:
            self.space.remove(self.bird.body, self.bird.physics_shape)
=======
>>>>>>> Stashed changes
        if self.in_space:
            self.space.remove(
                self.bird.body,
                self.bird.physics_shape
            )
<<<<<<< Updated upstream
=======
>>>>>>> Stashed changes
>>>>>>> Stashed changes
            self.in_space = False

        self.dragging = False
        self.launched = False

    def draw_back(self, screen):
        """Draw the back portion of the slingshot."""

        image_rect = self.back_image.get_rect()

        # Align bottom of base with ground
        image_rect.midbottom = (
            round(self.position.x),
            self.ground_y
        )

        screen.blit(self.back_image, image_rect)

    def draw_front(self, screen):
        """Draw the front portion of the slingshot."""

        # Use the same position as the back image
        image_rect = self.back_image.get_rect()

        image_rect.midbottom = (
            round(self.position.x),
            self.ground_y
        )

        screen.blit(self.front_image, image_rect.topleft)