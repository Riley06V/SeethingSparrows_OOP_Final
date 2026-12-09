from objects import Object, Block, Damageable, Cat, Bird
from slingshot import Slingshot
import typing
import pymunk
import pygame

__author__ = "Jason Bryant"
__date__ = "2026/12/08"
# For the observer design pattern for bird, e.g. Riley's Bird Poof
BirdListener = typing.Callable[[Bird], None]


class Level:

    IMPACT_THRESHOLD = 800.0   # Ignore gentle resting contact
    DAMAGE_SCALE = 0.05        # Tune this up/down to adjust lethality
    MAX_FLIGHT: float = 5.0

    def __init__(self, space: pymunk.Space, object_list: list[Block], score: int, bird_q:
                 list[Bird], cat_list: list[Cat]) -> None:
        """ initializes the level class with all of the needed variables
        """
        SLING_POS: tuple[int, int] = (150, 500)

        self.flight_time: float = 0.0
        self.slingshot_position = SLING_POS
        self.slingshot: Slingshot | None = None
        self.retire_listeners: list[BirdListener] = []  # Observer: told when a bird is retired

        self.bird_index = 0
        self.objects = object_list
        self.score = score
        self.birds = bird_q
        self.cats = cat_list
        self.space = space
        self.shape_to_obj: dict[pymunk.Shape, Object] = {}
        for object in self.objects + self.cats:
            if object.physics_shape is not None:
                self.shape_to_obj[object.physics_shape] = object
        self.space.on_collision(post_solve=self._handle_collision)

    def add_block(self, block: Block) -> None:
        """takes in a block for the level and updates the internal list of blocks
        """

        self.objects.append(block)
        if block.physics_shape is not None:
            self.shape_to_obj[block.physics_shape] = block

    def add_bird(self, bird: Bird) -> None:

        self.birds.append(bird)

    def add_cat(self, cat: Cat) -> None:
        """  adds cat to level
        """

        self.cats.append(cat)
        if cat.physics_shape is not None:
            self.shape_to_obj[cat.physics_shape] = cat

    def create_slingshot(self) -> Slingshot:
        """creates a new instance of slingshot
        for the next bird to be launched from"""
        new_sling = Slingshot(self.space, self.current_bird(), *self.slingshot_position)
        return new_sling

    def handle_level_event(self, event: pygame.event.Event) -> None:
        """handles events that can take place during gameplay
        such as ability use and slingshot use"""
        if self.slingshot is None:
            return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.slingshot.launched:
            self.slingshot.bird.use_ability()
            return
        self.slingshot.handle_event(event)

    def current_bird(self) -> Bird:
        """returns the bird that is currently in use not sure if this is used anywhere though"""
        if self.bird_index < len(self.birds):
            return self.birds[self.bird_index]
        raise IndexError("No birds left in level")

    def get_next_bird(self) -> Bird | None:
        """returns the next bird in the sequence to be launched"""
        self.bird_index += 1
        if self.bird_index < len(self.birds):
            return self.birds[self.bird_index]
        else:
            self.check_loss()
            return None

    def birds_left(self) -> int:
        """returns number of birds left, useful for dertermining terminal state"""
        return max(0, len(self.birds) - self.bird_index - 1)

    def bird_done(self) -> bool:
        """returns a bool determining whether or not the bird should be despawned"""
        if self.slingshot is None or not self.slingshot.launched:
            return False
        return self.slingshot.bird.body.is_sleeping or self.flight_time >= self.MAX_FLIGHT

    def retire_bird(self) -> None:
        """Telling listener's of bird, that bird is removed from physics"""
        if self.slingshot is None:
            return
        self._remove_object(self.space, self.slingshot.bird)  # bird out of physics
        self.flight_time = 0.0
        for listener in self.retire_listeners:
            listener(self.slingshot.bird)

    def on_bird_retired(self, listener: BirdListener) -> None:
        """Subscribe: listener(bird) gets called every time a used bird is retired"""
        self.retire_listeners.append(listener)

    def load_next_bird(self) -> Slingshot:
        """reset bird values and index to next bird then create a new slingshot with that bird"""
        self.bird_index += 1
        self.flight_time = 0.0
        self.slingshot = self.create_slingshot()
        return self.slingshot

    def _handle_collision(self, arbiter: pymunk.Arbiter,
                          space: pymunk.Space, _data: typing.Any) -> None:
        """pymunk stuff to handle collision calculation and deal damage based off of impact"""
        impulse = arbiter.total_impulse.length
        if impulse < self.IMPACT_THRESHOLD:
            return

        for shape in arbiter.shapes:
            obj = self.shape_to_obj.get(shape)
            if isinstance(obj, Damageable) and not obj.is_destroyed:
                if isinstance(obj, Cat):
                    threshold = 150.0
                else:
                    threshold = self.IMPACT_THRESHOLD
                damage = ((impulse - threshold) * self.DAMAGE_SCALE) / obj.resistance
                obj.take_damage(damage)

                if obj.is_destroyed:
                    self.score += obj.points
                    space.add_post_step_callback(self._remove_object, obj)

    def level_update(self, dt: float) -> None:
        """updates flight time during the level
        which determines if a bird should despawn yet or not"""
        if self.slingshot is None or not self.slingshot.launched:
            return None
        self.flight_time += dt

    @staticmethod
    def _remove_object(space: pymunk.Space, obj: Object) -> None:
        """removes the desired object from the space"""
        if obj.body in space.bodies and obj.physics_shape is not None:
            space.remove(obj.body, obj.physics_shape)

    def all_cats_dead(self) -> bool:
        """returns a bool that determines win condition"""
        return all(cat.body not in self.space.bodies for cat in self.cats)

    def check_loss(self) -> bool | None:
        """checks if a terminal state has been reached"""
        if self.bird_index >= len(self.birds) and not self.all_cats_dead():
            print("you have lost")
            return True
        elif self.all_cats_dead():
            print("You win!")
            return False
        else:
            return None

    def reset_stuff(self) -> None:
        """resets all level attributes and objects"""
        self.score = 0
        self.flight_time = 0.0
        self.bird_index = 0
        for obj in self.objects:
            obj.reset()
            if obj.body not in self.space.bodies and obj.physics_shape is not None:
                self.space.add(obj.body, obj.physics_shape)

        for cat in self.cats:
            cat.reset()
            if cat.body not in self.space.bodies and cat.physics_shape is not None:
                self.space.add(cat.body, cat.physics_shape)

        for bird in self.birds:
            bird.reset()
            if bird.body in self.space.bodies and bird.physics_shape is not None:
                self.space.remove(bird.body, bird.physics_shape)

    def draw_level(self, screen: pygame.Surface) -> None:
        """draws all the level components into pygame"""
        if self.slingshot is not None:
            self.slingshot.draw_back(screen)
            self.slingshot.draw_bands(screen)
            self.slingshot.draw_trajectory(screen)

        for obj in self.objects:
            obj.draw(screen)
        for bird in self.birds:
            bird.draw(screen)
        for cat in self.cats:
            cat.draw(screen)
        if self.slingshot is not None:
            self.slingshot.draw_front(screen)
