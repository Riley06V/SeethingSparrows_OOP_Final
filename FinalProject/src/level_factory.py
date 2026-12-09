# import assets
from level import Level
from objects import Block, Cat, BasicBird, FastBird, Bird
from typing import Any
import pymunk

__author__ = "Jason Bryant"
__date__ = "2026/12/08"

"""level constant dictionaries that the factory uses to make levels"""

LEVEL_1 = {
    "blocks": [
        # Stone column (x = 500, 4 crates)
        {"x": 500, "y": 690, "material": "stone", "shape": "crate"},
        {"x": 500, "y": 630, "material": "stone", "shape": "crate"},
        {"x": 500, "y": 570, "material": "stone", "shape": "crate"},
        {"x": 500, "y": 510, "material": "stone", "shape": "crate"},

        # Glass column (x = 600, 5 crates)
        {"x": 600, "y": 690, "material": "glass", "shape": "crate"},
        {"x": 600, "y": 630, "material": "glass", "shape": "crate"},
        {"x": 600, "y": 570, "material": "glass", "shape": "crate"},
        {"x": 600, "y": 510, "material": "glass", "shape": "crate"},
        {"x": 600, "y": 450, "material": "glass", "shape": "crate"},

        # Wood column (x = 700, 8 crates)
        {"x": 700, "y": 690, "material": "wood", "shape": "crate"},
        {"x": 700, "y": 630, "material": "wood", "shape": "crate"},
        {"x": 700, "y": 570, "material": "wood", "shape": "crate"},
        {"x": 700, "y": 510, "material": "wood", "shape": "crate"},
        {"x": 700, "y": 450, "material": "wood", "shape": "crate"},
        {"x": 700, "y": 390, "material": "wood", "shape": "crate"},
        {"x": 700, "y": 330, "material": "wood", "shape": "crate"},
        {"x": 700, "y": 270, "material": "wood", "shape": "crate"},
    ],
    "cats": [
        {"x": 600, "y": 400, "radius": 20, "health": 20, "bounce": 0.1},
    ],
    "birds": [
        "basic",
        "basic",
        "basic"
    ],
}

LEVEL_2 = {
    "blocks": [
        # Left glass pillar (x = 560)
        {"x": 560, "y": 690, "material": "glass", "shape": "crate"},
        {"x": 560, "y": 630, "material": "glass", "shape": "crate"},
        {"x": 560, "y": 570, "material": "glass", "shape": "crate"},

        # Right glass pillar (x = 680)
        {"x": 680, "y": 690, "material": "glass", "shape": "crate"},
        {"x": 680, "y": 630, "material": "glass", "shape": "crate"},
        {"x": 680, "y": 570, "material": "glass", "shape": "crate"},

        # Heavy stone roof + weight on top
        # Heavy stone roof + weight on top
        {"x": 620, "y": 525, "material": "stone", "shape": "horizontal_beam"},
        {"x": 580, "y": 490, "material": "stone", "shape": "box"},
        {"x": 660, "y": 490, "material": "stone", "shape": "box"},
    ],
    "cats": [
        {"x": 620, "y": 700, "radius": 20, "health": 25, "bounce": 0.1},
        {"x": 620, "y": 490, "radius": 20, "health": 25, "bounce": 0.1},
    ],
    "birds": [
        "basic",
        "fast",
        "basic",
    ],
}

LEVEL_3 = {
    "blocks": [
        # Front stone shield wall (x = 500)
        {"x": 500, "y": 690, "material": "stone", "shape": "crate"},
        {"x": 500, "y": 630, "material": "stone", "shape": "crate"},
        {"x": 500, "y": 570, "material": "stone", "shape": "crate"},
        {"x": 500, "y": 510, "material": "stone", "shape": "crate"},

        # Inner wood room (x = 620 and x = 740)
        {"x": 620, "y": 690, "material": "wood", "shape": "crate"},
        {"x": 620, "y": 630, "material": "wood", "shape": "crate"},
        {"x": 740, "y": 690, "material": "wood", "shape": "crate"},
        {"x": 740, "y": 630, "material": "wood", "shape": "crate"},

        # Fragile glass roof
        {"x": 680, "y": 585, "material": "glass", "shape": "horizontal_beam"},
    ],
    "cats": [
        {"x": 680, "y": 700, "radius": 20, "health": 25, "bounce": 0.1},
        {"x": 820, "y": 700, "radius": 20, "health": 25, "bounce": 0.1},
    ],
    "birds": [
        "basic",
        "basic",
        "fast",
    ],
}

LEVEL_4 = {
    "blocks": [
        # Tower 1 (x = 500, wood)
        {"x": 500, "y": 690, "material": "wood", "shape": "crate"},
        {"x": 500, "y": 630, "material": "wood", "shape": "crate"},
        {"x": 500, "y": 570, "material": "wood", "shape": "crate"},
        {"x": 500, "y": 510, "material": "wood", "shape": "crate"},
        {"x": 500, "y": 450, "material": "wood", "shape": "crate"},

        # Tower 2 (x = 630, glass base + wood)
        {"x": 630, "y": 690, "material": "glass", "shape": "crate"},
        {"x": 630, "y": 630, "material": "wood", "shape": "crate"},
        {"x": 630, "y": 570, "material": "wood", "shape": "crate"},
        {"x": 630, "y": 510, "material": "wood", "shape": "crate"},
        {"x": 630, "y": 450, "material": "wood", "shape": "crate"},
        {"x": 630, "y": 390, "material": "wood", "shape": "crate"},

        # Tower 3 (x = 760, glass base + stone)
        {"x": 760, "y": 690, "material": "glass", "shape": "crate"},
        {"x": 760, "y": 630, "material": "stone", "shape": "crate"},
        {"x": 760, "y": 570, "material": "stone", "shape": "crate"},
        {"x": 760, "y": 510, "material": "stone", "shape": "crate"},
        {"x": 760, "y": 450, "material": "stone", "shape": "crate"},
    ],
    "cats": [
        {"x": 565, "y": 700, "radius": 20, "health": 50, "bounce": 0.1},
        {"x": 695, "y": 700, "radius": 20, "health": 50, "bounce": 0.1},
        {"x": 825, "y": 700, "radius": 20, "health": 50, "bounce": 0.1},
    ],
    "birds": [
        "fast",
        "basic",
        "basic",
    ],
}

LEVEL_5 = {
    "blocks": [
        # Fort A (x = 520 to 640)
        {"x": 520, "y": 690, "material": "stone", "shape": "crate"},
        {"x": 520, "y": 630, "material": "wood", "shape": "crate"},
        {"x": 520, "y": 570, "material": "glass", "shape": "crate"},
        {"x": 640, "y": 690, "material": "stone", "shape": "crate"},
        {"x": 640, "y": 630, "material": "wood", "shape": "crate"},
        {"x": 640, "y": 570, "material": "glass", "shape": "crate"},
        {"x": 580, "y": 525, "material": "wood", "shape": "horizontal_beam"},

        # Fort B (x = 800 to 920)
        {"x": 800, "y": 690, "material": "wood", "shape": "crate"},
        {"x": 800, "y": 630, "material": "wood", "shape": "crate"},
        {"x": 800, "y": 570, "material": "glass", "shape": "crate"},
        {"x": 920, "y": 690, "material": "wood", "shape": "crate"},
        {"x": 920, "y": 630, "material": "wood", "shape": "crate"},
        {"x": 920, "y": 570, "material": "glass", "shape": "crate"},
        {"x": 860, "y": 525, "material": "stone", "shape": "horizontal_beam"},
    ],
    "cats": [
        {"x": 580, "y": 700, "radius": 20, "health": 50, "bounce": 0.1},
        {"x": 860, "y": 700, "radius": 20, "health": 50, "bounce": 0.1},
        {"x": 860, "y": 490, "radius": 20, "health": 50, "bounce": 0.1},
    ],
    "birds": [
        "basic",
        "fast",
        "basic",
        "fast",
    ],
}

LEVEL_6 = {
    "blocks": [
        # Outer stone walls (x = 500 and x = 860)
        {"x": 500, "y": 690, "material": "stone", "shape": "crate"},
        {"x": 500, "y": 630, "material": "stone", "shape": "crate"},
        {"x": 500, "y": 570, "material": "stone", "shape": "crate"},
        {"x": 860, "y": 690, "material": "stone", "shape": "crate"},
        {"x": 860, "y": 630, "material": "stone", "shape": "crate"},
        {"x": 860, "y": 570, "material": "stone", "shape": "crate"},

        # Inner glass pillars (x = 620 and x = 740)
        {"x": 620, "y": 690, "material": "glass", "shape": "crate"},
        {"x": 620, "y": 630, "material": "glass", "shape": "crate"},
        {"x": 620, "y": 570, "material": "glass", "shape": "crate"},
        {"x": 620, "y": 510, "material": "glass", "shape": "crate"},
        {"x": 740, "y": 690, "material": "glass", "shape": "crate"},
        {"x": 740, "y": 630, "material": "glass", "shape": "crate"},
        {"x": 740, "y": 570, "material": "glass", "shape": "crate"},
        {"x": 740, "y": 510, "material": "glass", "shape": "crate"},

        # Center throne + top beam
        {"x": 680, "y": 690, "material": "wood", "shape": "crate"},
        {"x": 680, "y": 465, "material": "wood", "shape": "horizontal_beam"},
    ],
    "cats": [
        {"x": 560, "y": 700, "radius": 20, "health": 25, "bounce": 0.1},
        {"x": 800, "y": 700, "radius": 20, "health": 25, "bounce": 0.1},
        {"x": 680, "y": 640, "radius": 25, "health": 50, "bounce": 0.1},
    ],
    "birds": [
        "fast",
        "basic",
        "fast",
        "basic",
    ],
}
LEVEL_7 = {
    "blocks": [
        # Front gate (centered at x = 545)
        {"x": 500, "y": 660, "material": "stone", "shape": "vertical_beam"},
        {"x": 590, "y": 660, "material": "wood", "shape": "vertical_beam"},
        {"x": 545, "y": 587, "material": "wood", "shape": "horizontal_beam"},
        {"x": 545, "y": 555, "material": "stone", "shape": "box"},

        # Main tower - Floor 1 (centered at x = 720, glass stilts)
        {"x": 675, "y": 660, "material": "glass", "shape": "vertical_beam"},
        {"x": 765, "y": 660, "material": "glass", "shape": "vertical_beam"},
        {"x": 720, "y": 587, "material": "wood", "shape": "horizontal_beam"},

        # Main tower - Floor 2 (centered at x = 720, wood stilts + stone roof)
        {"x": 675, "y": 515, "material": "wood", "shape": "vertical_beam"},
        {"x": 765, "y": 515, "material": "wood", "shape": "vertical_beam"},
        {"x": 720, "y": 442, "material": "stone", "shape": "horizontal_beam"},
    ],
    "cats": [
        {"x": 545, "y": 700, "radius": 20, "health": 50, "bounce": 0.1},
        {"x": 720, "y": 700, "radius": 20, "health": 50, "bounce": 0.1},
        {"x": 720, "y": 555, "radius": 20, "health": 50, "bounce": 0.1},
        {"x": 720, "y": 410, "radius": 20, "health": 50, "bounce": 0.1},
    ],
    "birds": [
        "fast",
        "basic",
        "fast",
        "basic",
    ],
}


class Factory:

    """LEVELS here is a list of all levels that the factory can make"""
    LEVELS: dict[int, dict[str, Any]] = {
        1: LEVEL_1,
        2: LEVEL_2,
        3: LEVEL_3,
        4: LEVEL_4,
        5: LEVEL_5,
        6: LEVEL_6,
        7: LEVEL_7
    }

    @classmethod
    def create_level(self, space: pymunk.Space, number: int) -> Level:
        """takes a number input then steps through
        that dictionary and makes that level then returns it"""

        if number not in self.LEVELS:
            raise ValueError(f"level number {number} does not exist")
        blueprint = self.LEVELS[number]
        level = Level(space, [], 0, [], [])

        for b in blueprint["blocks"]:
            block = Block(space, b["x"], b["y"], 0, 0, b["material"], b["shape"])
            level.add_block(block)
        for c in blueprint["cats"]:
            cat = Cat(
                space, c["x"], c["y"], 0, 0, c["radius"], c["health"], c.get("bounce", 0.1))
            level.add_cat(cat)
        for i, bird_type in enumerate(blueprint["birds"]):
            # Put the first bird at (150, 500) and line up extra birds behind it
            x = 155 - (i * 45)
            y = 700

            bird: Bird
            if bird_type == "basic":
                bird = BasicBird(space, x, y, radius=20, bounce=0.5, mass=10)
            elif bird_type == "fast":
                bird = FastBird(space, x, y, radius=20, bounce=0.5, mass=8)
            else:
                raise ValueError(f"Unknown bird type: {bird_type}")

            level.add_bird(bird)
        level.slingshot = level.create_slingshot()
        return level
