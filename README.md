# Try Not To Die 🎮

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.x](https://img.shields.io/badge/python-3.x-blue.svg)](https://www.python.org/)
[![Pygame 2.x](https://img.shields.io/badge/pygame-2.x-green.svg)](https://www.pygame.org/)
[![Levels](https://img.shields.io/badge/levels-8%20Unique-purple.svg)]()

**Try Not To Die** is a punishing, rage-inducing 2D troll platformer built in Python using Pygame. Inspired by classic trial-and-error games like *I Wanna Be The Guy* and *Cat Mario*, this game challenges your memory, reflexes, and patience with hidden traps, fake platforms, falling hazards, gravity bounce pads, moving elevators, ice sliding, ceiling gravity flips, and deceptive goals.

Can you survive all 8 levels, or will you succumb to the devious level design?

---

## 🚀 Features

*   **🎮 8 Unique Hand-Crafted Levels:**
    *   **Level 1 (Leap of Faith):** Intro to spike traps, fake spikes, drop blocks, and teleporting goals.
    *   **Level 2 (Trust Issues):** Invisible blocks and gap jumps.
    *   **Level 3 (Bullet Hell):** Multi-turret timing puzzles with cover structures.
    *   **Level 4 (Watch Your Step):** Moving elevators, crumbling bridges, and spring bounce pads near hidden ceiling traps.
    *   **Level 5 (The Mimic Trap):** Gauntlet featuring a Mimic Goal and a secret path to the true exit.
    *   **Level 6 (Slippery Slopes):** Ice platform physics with low friction sliding over spike pits.
    *   **Level 7 (Gravity Shift):** Inverted ceiling platforming with purple gravity flip portals.
    *   **Level 8 (The Grand Finale):** The ultimate trial combining ice sliding, upside-down crumbling bridges, turrets, and mimic goal traps.
*   **✨ Dynamic Aesthetics & "Game Juice":**
    *   **Squish & Stretch Physics:** Expressive player deformation during jumps and landings.
    *   **Animated Player Face:** Pupils that look in the direction of movement and blink periodically.
    *   **Animated Goal Portal:** Rotating concentric glowing portal rings with pulsing cores.
    *   **Particle Systems:** Physical death debris shattering, movement trails, and ambient floating background dust.
    *   **Screen Shake & Level Title Cards:** Dynamic translational screen shakes on impacts and slide-in level headers.
*   **🔊 Procedural Retro SFX Synthesis:**
    *   Dynamically synthesizes 8-bit sound effects (Jump, Death, Bounce, Crumble, Click, Victory) using Python's standard `math` and `array` libraries (no external WAV/MP3 files required).
*   **⏱️ Speedrun Timer & Save System:**
    *   Millisecond-accurate stopwatch tracking level times and total run time.
    *   Local data persistence (`save_data.json`) storing best level records, overall best time, and lifetime death counters.
*   **⏸️ Pause Menu & Quick-Restart:**
    *   In-game Pause overlay (`ESC` or `P`) with options to restart, toggle audio, or quit.
    *   Instant retry hotkey (`R`) for seamless speedrunning retries.

---

## 🛠️ Recent Updates (v1.1 Patch)

*   **Physics Overhaul:** Fixed a critical bug with terminal velocity capping that caused the player to instantly lose upward momentum on SpringPads (the "shocker" glitch). Velocity capping now properly preserves upward momentum.
*   **Level 6 Rebalanced:** Adjusted the geometry in Level 6 (Slippery Slopes). The final jump is now physically possible, and the falling drop trap has been raised to prevent unavoidable mid-air snipes.
*   **Level 5 Redesign:** The SpringPad has been safely isolated onto its own middle platform, keeping it far away from the Mimic Goal's trigger radius to prevent accidental unfair deaths.
*   **Level 8 Support:** Added a solid structural support beneath the floating SpringPad in the Grand Finale.

---

## 🎮 Controls

| Action | Primary Key | Secondary Key |
| :--- | :--- | :--- |
| **Move Left** | `A` | `Left Arrow` |
| **Move Right**| `D` | `Right Arrow` |
| **Jump**      | `W` | `Space` / `Up Arrow` |
| **Quick Restart Level** | `R` | — |
| **Pause / Resume** | `ESC` | `P` |
| **Toggle Sound (SFX)** | `M` | — |

---

## 🎮 Quick Play (No Installation Required)

The easiest way to play the game is to download the standalone executable. You do not need Python or any other dependencies installed!

1. Go to the **Releases** page on the right sidebar of this repository.
2. Download the `TryNotToDie.exe` file from the latest release.
3. Double-click the downloaded `.exe` file to play instantly!

---

## 🛠️ Running from Source (For Developers)

If you prefer to run the game from source, ensure you have Python 3.x and Pygame installed.

### 1. Clone the Repository
```bash
git clone https://github.com/your-username/TryNotToDie.git
cd TryNotToDie
```

### 2. Install Dependencies
```bash
pip install pygame
```

---

## 🎮 How to Play

Run the game using Python:

```bash
py TryNotToDie.py
```

1.  **Select Difficulty:** In the main menu, walk your player (the blue square) into the **Easy (5 Lives)** room (green) or **Hard (1 Life)** room (orange).
2.  **Navigate Levels:** Reach the glowing green portal at the end of each level. Watch out for sudden trap triggers!
3.  **Learn and Adapt:** Success requires memorization and quick reflexes!

---

## 📁 Project Structure

*   [TryNotToDie.py](file:///e:/GitHub/TryNotToDie/TryNotToDie.py) - Core game engine containing physics, 8 level layouts, hazard mechanics, SFX synthesis, and render pipeline.
*   [save_data.json](file:///e:/GitHub/TryNotToDie/save_data.json) - Persistent JSON storage for best times and death counts.
*   `README.md` - Documentation overview.

---

## 📜 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
