from objects import Object,Ball,Block, Damageable, Cat, Bird
from slingshot import Slingshot
import pygame
import sys

class Level:

    IMPACT_THRESHOLD = 800.0   # Ignore gentle resting contact
    DAMAGE_SCALE = 0.05        # Tune this up/down to adjust lethality

    def __init__(self, space, object_list, score, bird_q, pig_list) -> None:
        # self.objects = object_list
        # self.score = score
        # self.birds = bird_q
        self.bird_index = 0
        self.objects = object_list
        self.score = score
        self.birds = bird_q
        self.pigs = pig_list
        self.space = space
        self.shape_to_obj = {}
        self.space.on_collision(post_solve=self._handle_collision)
        
    
    def add_block(self,block:Block) -> None:
        self.objects.append(block)
        self.shape_to_obj[block.physics_shape] = block

    def add_bird(self,bird:Ball) -> None:
        self.birds.append(bird)
        
    def add_pig(self, pig:Ball) -> None:
        self.pigs.append(pig)
        self.shape_to_obj[pig.physics_shape] = pig

    def current_bird(self) -> Bird :
        if self.bird_index < len(self.birds):
            return self.birds[self.bird_index]
        return None

    def get_next_bird(self):
        self.bird_index +=1
        if self.bird_index < len(self.birds):
            return self.birds[self.bird_index]
        else:
            self.check_loss(self.space, True)

    def _handle_collision(self, arbiter, space, _data) -> None:
        
        # if not any(bird.launched for bird in self.birds):
        #     return
        impulse = arbiter.total_impulse.length
        if impulse < self.IMPACT_THRESHOLD:
            return

        for shape in arbiter.shapes:
            obj = self.shape_to_obj.get(shape)
            if isinstance(obj, Damageable) and not obj.is_destroyed:
                threshold = 150.0 if isinstance(obj, Cat) else self.IMPACT_THRESHOLD
                damage = ((impulse - self.IMPACT_THRESHOLD) * self.DAMAGE_SCALE) / obj.resistance
                obj.take_damage(damage)

                if obj.is_destroyed:
                    self.score += obj.points
                    print(self.score)
                    space.add_post_step_callback(self._remove_object, obj)

    def _remove_object(self, space, obj) -> None:
        if obj.body in space.bodies:
            space.remove(obj.body, obj.physics_shape)

    def all_cats_dead(self) -> bool:
        return all(pig.body not in self.space.bodies for pig in self.pigs)

    
    def level_score(self):
        
        pass

    

    def check_loss(self, space, bool) -> None:
        if bool == True:
            print("you have lost")
            pygame.quit()
            sys.exit()
        else:
            if self.all_cats_dead():
                print("You win!")
                pygame.quit()
                sys.exit()
            
        
    def reset_stuff(self) -> None:
    
        self.score = 0.0
        self.bird_index = 0
        for obj in self.objects:
            obj.reset()
            if obj.body not in self.space.bodies:
                self.space.add(obj.body, obj.physics_shape)

        for pig in self.pigs:
            pig.reset()
            if pig.body not in self.space.bodies:
                self.space.add(pig.body, pig.physics_shape)

        for bird in self.birds:
            bird.reset()
            if bird.body in self.space.bodies:
                self.space.remove(bird.body, bird.physics_shape)

    def draw_level(self, screen) -> None:

        for obj in self.objects:
            obj.draw(screen)
        for bird in self.birds:
            bird.draw(screen)
        for pig in self.pigs:
            pig.draw(screen)
