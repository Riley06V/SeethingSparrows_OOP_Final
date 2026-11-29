
"""Pymunk Ball Simulation."""

from pathlib import Path
import pygame
import pymunk

from objects import BasicBird, FastBird, Ball, Block
from slingshot import Slingshot


WIDTH, HEIGHT = 1280, 720


def main():
    """Main function."""

    # Initialize screen and clock
    pygame.init()

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Seething Sparrows")

    clock = pygame.time.Clock()

    # Locate assets folder
    base_dir = Path(__file__).resolve().parent.parent
    assets_dir = base_dir / "assets"

    # Load background
    background = pygame.image.load(
        str(assets_dir / "background.png")
    ).convert()

    background = pygame.transform.scale(
        background, (WIDTH, HEIGHT)
    )

    # Physics space
    space = pymunk.Space()
    space.gravity = (0.0, 980.0)

    # Enable sleeping so objects fully stop
    space.sleep_time_threshold = 0.5

    # Boundaries
    static_body = pymunk.Body(body_type=pymunk.Body.STATIC)

    walls = [
        pymunk.Segment(
            static_body, (0, 0), (WIDTH, 0), 5
        ),
        pymunk.Segment(
            static_body, (0, HEIGHT), (WIDTH, HEIGHT), 5
        ),
        pymunk.Segment(
            static_body, (0, 0), (0, HEIGHT), 5
        ),
        pymunk.Segment(
            static_body, (WIDTH, 0), (WIDTH, HEIGHT), 5
        )
    ]

    for wall in walls:
        wall.friction = 0.8
        wall.elasticity = 0.5

    space.add(static_body, *walls)

    # --------------------------------------------------
    # Create game objects
    # --------------------------------------------------

    # Bird
    bird = BasicBird(space, 150, 500, radius=20, bounce=0.5)

    # Alternatively, use FastBird:
    # bird = FastBird(space, 150, 500, 20, 0.5)

    # Blocks
    block1 = Block(space, 900, 690, 0, 0, "wood", "crate")

    block2 = Block(space, 960, 690, 0, 0, "stone", "crate")

    block3 = Block(space, 930, 647.5, 0, 0, "wood", "horizontal_beam")

    # Pig (regular Ball, no damage functionality)
    cat = Ball(space, 930, 610, 0, 0, "cat", radius=20, bounce=0.5)

    # Keep track of objects
    objects = [block1, block2, block3, cat]

    # Slingshot
    slingshot = Slingshot(space, bird, 150, 500)

    # --------------------------------------------------
    # Main game loop
    # --------------------------------------------------

    running = True

    while running:

        dt = clock.tick(60) / 1000

        # Event handling
        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:

                if event.key == pygame.K_r:

                    # Reset slingshot and bird
                    slingshot.reset()
                    bird.reset()

                    # Reset other objects
                    for obj in objects:
                        obj.reset()

            # Activate fast bird ability after launch
            if (
                event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1
                and bird.launched
            ):
                bird.use_ability()

            # Handle slingshot dragging and launching
            slingshot.handle_event(event)

        # Update physics
        space.step(dt)

        # --------------------------------------------------
        # Rendering
        # --------------------------------------------------

        screen.blit(background, (0, 0))

        # Slingshot behind bird
        slingshot.draw_back(screen)

        # Draw blocks and pig
        for obj in objects:
            obj.draw(screen)

        # Draw bird
        bird.draw(screen)

        # Slingshot in front of bird
        slingshot.draw_front(screen)

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
