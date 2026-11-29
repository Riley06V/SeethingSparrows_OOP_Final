"""Learning how to use a mouse when controlling a game."""
import pygame

pygame.init()

screen = pygame.display.set_mode((800, 600))
clock = pygame.time.Clock()

player = pygame.Rect(375, 275, 50, 50)

dragging = False

running = True

while running:
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1 and player.collidepoint(event.pos):
                dragging = True

        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:
                dragging = False

        elif event.type == pygame.MOUSEMOTION:
            if dragging:
                player.center = event.pos

    screen.fill((255, 255, 255))

    pygame.draw.rect(screen, (0, 100, 255), player)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
