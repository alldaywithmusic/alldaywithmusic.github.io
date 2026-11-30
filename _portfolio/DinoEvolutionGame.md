
---
title: "Dino Evolution Game"
excerpt: >
  <strong>Python Dino Evolution Game</strong><br/>
  <em>Using Python and Pygame to create a 2D dinosaur survival game featuring six evolution stages, four unique biomes, AI-controlled dinosaurs, and interactive gameplay.</em><br/>
  <img src='/images/rawrr.png'>
collection: portfolio
---

**Python Dino Evolution Game**

*Using Python and Pygame to develop a 2D dinosaur survival game with evolution mechanics, AI-controlled dinosaurs, different environments, and interactive gameplay.*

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

# Four different biomes
BIOME_INFO = {
    "grassland": "Grassland",
    "rainforest": "Rainforest",
    "desert": "Desert",
    "volcano_swamp": "Volcano & Swamp"
}

# Start the game
if __name__ == "__main__":
    game = Game()
    game.run()
```
