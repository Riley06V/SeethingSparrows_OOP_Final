# Seething Sparrows

## Abstract

Seething Sparrows is a homebrew version of the classic mobile game Angry Birds, developed in Python using Pygame-CE and Pymunk. The player launches birds from a slingshot to damage structures and defeat enemies (cats). Once all the cats are destroyed in a level, the level is completed and your score is displayed. The game features seven levels, each with its own arrangement of blocks, enemies, and birds. Players progress by clearing levels and can earn up to three stars based on how many birds they have remaining.

The project emphasizes object-oriented design taught throughout the semester. Inheritance and polymorphism organize shared behavior among game entities, while design patterns help manage gameplay and user interface components. These include the Singleton, Factory, Observer, State, Template Method, and Decorator patterns. Pymunk provides the physics simulation and collision handling, while Pygame-CE manages the game window, input, and rendering.

## Team Information

**Team Members**
- Riley Valdez
- Jason Bryant
- Mikel Kratzer

## How to Run

### Requirements

- Python 3
- Packages listed in `requirements.txt`

The game uses Pygame-CE for graphics and input, and Pymunk for physics simulation.

### Installation
There are two ways to run Seething Sparrows: using the provided Docker environment or installing the dependencies locally.

### Option 1: Run with Docker (Recommended)

This project uses the course Docker environment. Refer to the [CMU Course Container Setup Guide](https://github.com/rambasnet/course-container) for instructions on installing and configuring Docker.

Once Docker is installed and configured:

1. Clone the project repository:

   ```bash
   git clone https://github.com/Riley06V/SeethingSparrows_OOP_Final.git
   cd SeethingSparrows_OOP_Final
   ```

2. Build and start the container:

   ```bash
   docker-compose up -d --build
   ```

3. Open a terminal inside the container:

   ```bash
   docker exec -it seething-sparrows zsh
   ```

4. From inside the container, launch the game:

   ```bash
   python FinalProject/src/main.py
   ```

5. When finished, exit and stop the container from your host terminal:

   ```bash
   docker compose down
   ```

**Note:** The game requires a graphical display. Make sure your host display server is configured to allow graphical applications running inside Docker to open windows. Else, we recommend the second method.

### Option 2: Run Without Docker

You can install the required Python packages directly on your machine.

1. Install Python 3.12 or a compatible version.

2. Clone the project repository:

   ```bash
   git clone https://github.com/Riley06V/SeethingSparrows_OOP_Final.git
   cd SeethingSparrows_OOP_Final
   ```

3. Install the project dependencies either directly on your machine or in a virtual environment:

   ```bash
   python -m pip install -r requirements.txt
   ```

4. Launch the game:

   ```bash
   python FinalProject/src/main.py
   ```

The game opens to the main menu. Select **Play** to begin the first level or **Level Select** to choose from the seven available levels.

### Controls

- **Aim and launch:** Click and drag the bird backward in the slingshot, then release to launch.
- **Bird ability:** After launching a bird, click the left mouse button to activate its ability, if it has one. Currently only the green birds (fast birds) have an ability, which increases their velocity mid-launch.
- **Pause:** Press `Esc` or use the pause button in the HUD.
- **Reset:** Press `R` or use the reset button in the HUD
- **Level selection:** Click a level button to start that level. Use the Back button or `Esc` to return to the main menu.

Clear all cats to complete a level. Completing a level awards one star, with additional stars awarded for each unused bird, up to a maximum of three. If all birds are used while cats remain, the level is failed.

### Screenshots and Gameplay

Screenshots are saved in `FinalProject/screenshots/` and show manual testing, testing results, and various game states.

![Main Menu](FinalProject/screenshots/gameplay_screenshots/Main%20Menu.png)

![Level Selection](FinalProject/screenshots/ui_screenshots/Level%20Select.png)

![Gameplay](FinalProject/screenshots/gameplay_screenshots/Gameplay.png)`

![Level Cleared](FinalProject/screenshots/ui_screenshots/Level%20Cleared.png)

## How to Test

The project uses `pytest` and `pytest-cov` to run automated tests and report code coverage. The tests folder contains 14 test modules covering the game manager, levels, level factory, game objects, slingshot, user interface components, etc. The hypothesis library, patching, and mocking are all included.

### Run All Tests

From the repository root, run:

```bash
make test
```

This command runs the automated tests in `FinalProject/tests` and generates a code coverage report. The project aims for 100% test coverage. In addition, the `make all` command runs style checking, type checking, security checking, testing, and cleanup. The security check uses Bandit. Note these tests can be run inside Docker.

## Object-Oriented Design

The project uses several object-oriented principles and design patterns:

| Design | Implementation |
|---|---|
| Singleton | `Game` maintains a single application instance and manages the window and screen stack |
| Factory | `Factory.create_level()` constructs levels and their game entities from level blueprints |
| Observer | `Level` notifies listeners when a bird is retired |
| State | Different screen classes represent the active states of the game interface |
| Template Method | `Screen.frame()` defines the common input, update, and draw sequence |
| Decorator | Button decorators add behavior to existing buttons |
| Inheritance and Polymorphism | Shared object classes support game entities (birds, blocks, cats) and behavior |
| Mixin | `Damageable` provides shared damage functionality to blocks and cats |


## Individual Contributions

### Riley Valdez
- Created Repository
- Found and shared resources across different websites to inspire/use
- Developed the UML files for the Physical and Process views
- Created almost all assets used using Piskel (piskelapp.com)
- Implemented python files that exist in the UI folder
- Worked on Observer pattern, and game.py singleton
- Created test functions for my own function

### Jason Bryant
- Helped shape the idea of the game and named it
- Assisted in implementing the docker container and worked through issues with pygame rendering between WSL and Mac users
- Worked in early block prototyping in pymunk
- Implemented game logic and factory pattern in level.py and level_factory.py
- Developed the logic view uml diagram and plantuml
- Maintained communication between my other group members and started the Discord group chat that was used for the project
- Tested Mikel's files object.py and slingshot.py

### Mikel Kratzer
- Created the objects.py and slingshot.py scripts
- Tested Jason's level.py and level_factory.py scripts using mocking and patching
- Developed the Scenario view and Development view UML diagrams
- Added `background.png` and slingshot assets
- Designed README.md and kept track of test coverage

## Self-Assessment

**Team Self-Grade:** 92/100 (+5 bonus)

**Justification:** Use of design patterns, fundamental OOD concepts, and modularity were the focus of the project. All individual contributions were meaningful, and all requirements have been met. Discord was effectively used to track communication, and GitHub was used to create and assign issues. However:
- We deduct 5 points for a lack of preparation during the presentation, as our team did not prepare slides beforehand.
- We deduct 1 point for communication issues and a lack of timeliness with regards to the core functionality of the project.
- We deduct 2 points for not updating the UML diagrams from our original plan, for although 4+1 Views was utilized, they were difficult to explain.
The rubric is a PDF file inside of `FinalProject\grades`. 

## Sources

### Documentation and References

**Documentation**
- [Pymunk Tutorial](https://pymunk-tutorial.readthedocs.io/en/latest/intro/intro.html)
- [Pygame-ce Documentation](https://pyga.me/docs/)
- [functools documentation](https://docs.python.org/3/library/functools.html#functools.lru_cache)
- [Docker Container with Git Best Practices](https://github.com/rambasnet/course-container)
- [Source of Background and Slingshot Assets](https://pymunk-tutorial.readthedocs.io/en/latest/bird/bird.html#first-program)

**YouTube Tutorials**
- [Angry Bird Game in Python by Easy Learning](https://www.youtube.com/playlist?list=PL78sHffDjI764lEGH0-9amWMChw6e8aFi)
- [Angry Birds Coding Tutorial by FreeCodeCamp.org](https://www.youtube.com/watch?v=9iYjOkRDzBs)
- [Adding Buttons to your Game by Programming with Nick](https://www.youtube.com/watch?v=q_2xwkjefNo)
- [Ultimate Introduction to Pygame by Clear Code](https://www.youtube.com/watch?v=AY9MnQ4x3zk)
- [Creating Particle Effects in Pygame by Clear Code](https://www.youtube.com/watch?v=yfcsB3SGsKY)

**Articles**
- [Game Programming Patterns: State](https://gameprogrammingpatterns.com/state.html)
- [Designing a Button UI Module for Pygame](https://inventwithpython.com/blog/creating-a-button-ui-module-for-pygame.html)
- [Pygame Buttons Tutorial](https://github.com/educ8s/Pygame-buttons-tutorial)
- [Angry Bird Game Using Pygame by Geeks for Geeks](https://www.geeksforgeeks.org/python/angry-bird-game-using-pygame/)
- [Catalog of Design Patterns by Refactoring Guru](https://refactoring.guru/design-patterns/catalog)

### Fonts and Assets

- **Archivo Black:** The font is included at `FinalProject/assets/fonts/ArchivoBlack-Regular.ttf`. Its license and copyright information are included in `FinalProject/assets/fonts/OFL.txt`. The font is distributed under the SIL Open Font License 1.1 and is credited there to the Archivo Black Project Authors.
- **Game assets:** The repository includes image assets and editable `.piskel` source files under `FinalProject/assets/` and `FinalProject/assets/source/` created by Riley. All except `background.png`, `SlingshotBack.png`, and `SlingshotFront.png` were individually created; these three files were provided by [Pymunk Tutorial](https://pymunk-tutorial.readthedocs.io/en/latest/bird/bird.html#first-program).


## AI Disclaimer

### Riley Valdez
**Tool used:** Claude (Anthropic)
- Testing: Used AI to help with the creation of test cases to ensure 100% coverage
- UML: Used for fixing the PlantUML code for the Physical and Process views
- UI design: Picking color combinations that work well together for UI elements
- Design patterns: Integrating the Observer pattern (`DamageWatcher` -> `ParticleSystem`, and `Level.on_bird_retired` -> feather poof)
- Git Commands: Help with git commands and code review in order to avoid as many conflicts as possible

All Sprites and art assets were made by hand in Piskel without AI

### Jason Bryant
**Tool used:** Google Gemini (neon and hydrogen models)
- Testing: Used AI to help with the creation of test cases to ensure 100% coverage
- UML: Used for writing and fixing the logical view plantuml code
- Design Patterns: Prompted some for better understanding of the factory pattern and had some assistance in implementing it
- Level 1 I made then using it as a template had Gemini generate the next levels to save on time and reduce tedious work
- Used AI for help with git commands I was unfamiliar with during merge conflicts and similar issues, as well as general purpose debugging when I needed

Level.py and all of its funcitons were written by me and anything I pulled from online or AI elsewhere was verified and checked to ensure I understood all of it and could trust the code that was pushed and made it to final release.

### Mikel Kratzer
**Tool used:** ChatGPT
- Testing: Used AI to complete test cases for `test_level.py` and `test_level_factory.py` to ensure 100% coverage
- UML: Used to explore Development and Scenario views, and explain all interactions so I could abridge them and make the UML diagrams
- Troubleshooting: Used to provide guidance on difficult debugging and merge conflicts
- All other contributions were done myself and through my own learning of object-oriented design and the new libraries pymunk and pygame
