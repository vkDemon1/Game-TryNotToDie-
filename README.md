# Try Not To Die 🎮

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.x](https://img.shields.io/badge/python-3.x-blue.svg)](https://www.python.org/)
[![Pygame](https://img.shields.io/badge/pygame-2.x-green.svg)](https://www.pygame.org/)

**Try Not To Die** is a punishing, rage-inducing 2D troll platformer built in Python using Pygame. Inspired by classic trial-and-error games like *I Wanna Be The Guy* and *Cat Mario*, this game challenges your memory, reflexes, and patience with hidden traps, fake platforms, falling hazards, and deceptive goals.

Can you survive all 3 levels, or will you succumb to the devious design?

---

## 🚀 Features

*   **Deceptive Level Design:** Face invisible blocks, fake spikes that are actually safe, and goals that teleport away when you get close.
*   **Dual Difficulty Modes:**
    *   **Easy Mode (5 Lives):** If you are down to your last life, the game shows mercy by revealing the locations of all hidden spikes and invisible blocks.
    *   **Hard Mode (1 Life):** One mistake and it's game over.
*   **Dynamic Hazards:**
    *   *Troll Spikes:* Hidden spike traps that trigger when stepped on.
    *   *Fake-Out Drops:* Falling blocks that shake and drop when you walk under them.
    *   *Invisible Blocks:* Blocks that block your path and only become visible when bumped from below.
    *   *Projectile Spawners:* Turrets that fire projectiles at varying speeds and intervals.
*   **Polished Game Loop:** Includes a fully animated victory screen featuring interactive physics-based particle fireworks and a detailed stats HUD.

---

## 🎮 Controls

The game features simple, responsive keyboard controls:

| Action | Primary Key | Secondary Key |
| :--- | :--- | :--- |
| **Move Left** | `A` | `Left Arrow` |
| **Move Right**| `D` | `Right Arrow` |
| **Jump**      | `W` | `Space` / `Up Arrow` |
| **Select Mode / Restart** | `W` | `Space` / `Up Arrow` |

---

## 🛠️ Requirements & Installation

Before running the game, ensure you have Python 3.x and Pygame installed.

### 1. Clone the Repository
```bash
git clone https://github.com/your-username/TryNotToDie.git
cd TryNotToDie
```

### 2. Install Dependencies
You can install Pygame using `pip`:
```bash
pip install pygame
```

---

## 🎮 How to Play

Run the main game script using Python:

```bash
python TryNotToDie.py
```

1.  **Select Difficulty:** In the main menu, move your player (the blue square) into the **Easy (5 Lives)** room (green) on the left, or the **Hard (1 Life)** room (orange) on the right.
2.  **Navigate Levels:** Get to the green door at the end of each level. Keep an eye out for sudden trap triggers!
3.  **Learn and Adapt:** When you die, take note of where the traps were. Success requires memorization!

---

## 📁 Project Structure

*   [TryNotToDie.py](file:///e:/GitHub/TryNotToDie/TryNotToDie.py) - The core game engine containing the game loop, player physics, dynamic hazard systems, and rendering logic.
*   `README.md` - Documentation and overview of the project.

---

## 📜 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
