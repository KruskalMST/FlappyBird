# Flappy Bird (Pygame MVC)

A Python implementation of the classic Flappy Bird game built with Pygame-ce, structured around the Model-View-Controller (MVC) architectural pattern.

## Project Architecture

This project strictly separates game logic, rendering, and input handling:

* **`flappy_model.py`**: Contains core game state, bird movement physics, collision boundaries, and animation frame index tracking.
* **`flappy_view.py`**: Handles Pygame window initialization, asset rendering, audio playback, and the main display loop (`FlappyGame`).

## Getting Started

### Prerequisites

* Python 3.10+
* `pygame-ce`

### Installation & Execution

1. Clone the repository:
   ```bash
   git clone [https://github.com/YOUR_USERNAME/FlappyBird.git](https://github.com/YOUR_USERNAME/FlappyBird.git)
   cd FlappyBird

2. Install dependencies:

Bash
pip install pygame-ce
Run the game:

Bash
python3 flappy_view.py
Controls
Spacebar / Up Arrow: Flap wings / Jump

3. Close Window: Exit game

Credits & Acknowledgements
Architecture & Design Pattern: Model-View-Controller (MVC) design approach inspired by Alex Thornton's ICS 32A / H32A curriculum at the University of California, Irvine.

Assets & Audio: Sprites, background images, and sound effects sourced from itspyguru's Python-Games repository.

Game Concept: Inspired by both itspyguru's Pygame implementation and UCI ICS 32A event-driven game architecture principles.
