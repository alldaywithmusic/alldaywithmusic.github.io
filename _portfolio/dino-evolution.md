---
title: "Dino Evolution Game"
layout: single
collection: portfolio
excerpt: >
  <strong>Python Dino Evolution Game</strong><br/>
  <em>A 2D dinosaur survival and evolution game developed using Python and Pygame.</em><br/>
  <img src='/images/rawrr.png'>
---

## Dino Evolution Game

*An interactive 2D dinosaur survival and evolution game developed using Python and Pygame.*

![Dino Evolution Gameplay](/images/rawrr.png)

### Project Overview

Dino Evolution is a 2D survival game developed using Python and the Pygame library. Players control a dinosaur, explore different environments, collect food, and hunt other dinosaurs to gain experience points (EXP).

As players progress, their dinosaurs evolve into stronger species with improved speed, health, and attack abilities.

### Key Features

- **Six Evolution Stages:** Evolve from Compsognathus to Spinosaurus.
- **Four Unique Biomes:** Explore Grassland, Rainforest, Desert, and Volcano & Swamp.
- **AI-Controlled Dinosaurs:** Dinosaurs can wander, chase, or flee based on their levels.
- **Evolution System:** Collect EXP to unlock new dinosaur species.
- **Combat System:** Hunt weaker dinosaurs while avoiding stronger predators.
- **Health and EXP System:** Monitor health, experience points, and progression.
- **Interactive Minimap:** Track the player's location and nearby dinosaurs.

### Dinosaur Evolution Stages

1. Compsognathus
2. Triceratops
3. Velociraptor
4. Allosaurus
5. Tyrannosaurus Rex
6. Spinosaurus

### Technologies Used

- **Programming Language:** Python
- **Game Development Library:** Pygame
- **Game Type:** 2D Survival and Evolution

### Python Code

The following code demonstrates the dinosaur evolution system used in the game.

```python
import math
import random
import sys
import pygame

# Game settings
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60

MAP_WIDTH = 4000
MAP_HEIGHT = 4000

# Dinosaur evolution stages
SPECIES_DATA = {
    1: {"name": "Compsognathus", "diet": "herbivore"},
    2: {"name": "Triceratops", "diet": "herbivore"},
    3: {"name": "Velociraptor", "diet": "carnivore"},
    4: {"name": "Allosaurus", "diet": "carnivore"},
    5: {"name": "Tyrannosaurus Rex", "diet": "carnivore"},
    6: {"name": "Spinosaurus", "diet": "apex"}
}

# Main game execution
if __name__ == "__main__":
    game = Game()
    game.run()
```

*Note: This is a simplified code excerpt. The complete game includes AI behavior, player movement, combat mechanics, evolution systems, and environment rendering.*

### Full Source Code

[View Python Source Code on GitHub](https://github.com/alldaywithmusic/alldaywithmusic.github.io/blob/master/_portfolio/rawrrr.py)

### Game Controls

- **W / Up Arrow:** Move up
- **S / Down Arrow:** Move down
- **A / Left Arrow:** Move left
- **D / Right Arrow:** Move right
- **R:** Restart after Game Over


