<div align="center">
  <img src="1.gif" alt="Fruit Ninja Demo" width="640">
  <h1>🍉 Fruit Ninja — Hand Tracking Edition</h1>
  <p><strong>Slice fruit with your finger using just a laptop camera and computer vision</strong></p>
  <p>
    <img src="https://img.shields.io/badge/python-3.8+-blue.svg" alt="Python 3.8+">
    <img src="https://img.shields.io/badge/opencv-4.8+-green.svg" alt="OpenCV 4.8+">
    <img src="https://img.shields.io/badge/mediapipe-0.10+-orange.svg" alt="MediaPipe 0.10+">
    <img src="https://img.shields.io/badge/license-MIT-yellow.svg" alt="MIT License">
  </p>
</div>

---

## 🎮 Overview

A fully-featured **Fruit Ninja** clone built entirely in Python using **OpenCV** for rendering and **MediaPipe Hands** for real-time hand tracking. No game engines — every fruit sprite, particle effect, UI element, and sound is hand-coded from scratch.

> **Skip the touchscreen. Use your actual finger.**

Your laptop camera captures your hand movements — extend your index finger and swipe through fruits as they fly across the screen. The game tracks finger position in real-time, renders colorful particle bursts on each slice, and escalates difficulty as you rack up combos.

---

## ✨ Features

| Feature | Details |
|---|---|
| **Hand Tracking** | Real-time index finger tracking via MediaPipe Hands (0.7 detection confidence) |
| **19 Unique Fruits** | Watermelon, strawberry, orange, apple, banana, coconut, pineapple, pomegranate, dragonfruit, green apple, mango, kiwi, lemon, lime, plum, pear, passion fruit, peach, starfruit — each with hand-drawn, game-accurate sprites |
| **Bombs** | Black bombs with glowing fuse — hit one and it's instant game over |
| **Slash Trail** | 3-layer glow trail (outer → mid → core) with width and opacity fade |
| **Combo System** | Stacking combo multiplier with timer — chain slices for bonus points |
| **Particles** | Juice-colored particle bursts on every slice, physics-simulated gravity and fade |
| **Score Popups** | Animated floating score text with combo indicators |
| **Level Progression** | Every 500 points = +1 level; faster spawns, higher bomb chance |
| **Extra Lives** | Every 100 points = +1 life (up to 5) |
| **HUD** | Shadow-styled score, heart-based lives, level badge, combo indicator |
| **Procedural Audio** | All sounds generated at runtime via numpy — no audio files needed |
| **Wooden Menu** | Themed menu screen with animated fruit row and instructions |
| **Game Over Screen** | Red-tinted overlay with glow effects and final score panel |
| **Dark Overlay** | 60% dark overlay on webcam feed for better fruit visibility |
| **Vignette** | Screen-edge darkening for cinematic feel |
| **No External Assets** | Zero sprite sheets, audio files, or fonts — everything is code-generated |

---

## 🎯 How It Works

1. **Camera Feed**: OpenCV captures your webcam at 1280×720 resolution.
2. **Hand Detection**: MediaPipe Hands processes each frame, locating 21 hand landmarks.
3. **Finger Cursor**: Landmark #8 (index finger tip) becomes your cursor, smoothed via exponential moving average (alpha=0.5).
4. **Fruit Physics**: Each fruit spawns from the top with random horizontal velocity and constant gravity. Trajectories are parabolic.
5. **Collision**: Simple Euclidean distance check — if your finger is within `fruit_radius + 25px`, it's a slice.
6. **Scoring**: Base points per fruit (1–10) × combo multiplier. Dragonfruit = 5 pts, starfruit = 10 pts.
7. **Difficulty**: Every 500 points = +1 level = faster spawns, more bombs, tighter intervals.

---

## 🖼️ Sprite Gallery

Every fruit is drawn at startup using OpenCV primitives — no image files required:

| Fruit | Technique |
|---|---|
| **Watermelon** | Green outer rind, white layer, red interior, seed ellipses, radial stripes |
| **Strawberry** | Red ellipse body, green crown leaves, stem, seeded dots |
| **Orange** | Radial gradient (dark→light), juice sac dots, navel dimple, stem |
| **Apple** | Deep red gradient, brown stem, small green leaf |
| **Banana** | Crescent polygon fill, curved highlight, dark tips |
| **Coconut** | Brown gradient shell, 3 dark eye spots, subtle highlight |
| **Pineapple** | Golden ellipse with crosshatch grid, spiky green crown |
| **Pomegranate** | Dark red gradient, seed cluster, crown calyx |
| **Dragonfruit** | Magenta skin, green scale-like overlapping ellipses, white inner, black seeds |
| **+ 10 more** | Each with unique drawing logic matching real appearance |

---

## 🎵 Procedural Audio

All sound effects are generated at runtime using numpy arrays and played via `pygame.mixer` — zero audio files:

| Sound | Technique |
|---|---|
| **Slice** | Rising sine chirp (800→1600 Hz), 120ms |
| **Combo** | Sweeping sine (1000→2000 Hz), 150ms |
| **Bomb** | Low rumble (60+40 Hz mix + noise), 500ms |
| **Game Over** | Descending tone (500→100 Hz), 800ms |
| **Select** | Short 600 Hz blip, 80ms |
| **Miss** | Low 200 Hz tone, 200ms |

---

## 🔧 Installation

### Prerequisites

- Python **3.8+**
- A **webcam** (built-in or external)
- Windows / macOS / Linux

### Setup

```bash
# 1. Clone the repository
git clone https://github.com/SparshMishra09/Fruit_Ninja.git
cd Fruit_Ninja

# 2. Create a virtual environment (recommended)
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt
```

> **⚠️ Protobuf Compatibility**: If you encounter protobuf errors, downgrade:
> ```bash
> pip install protobuf==4.25.3
> ```

### Requirements

```
opencv-python>=4.8.0
mediapipe>=0.10.0
numpy>=1.24.0
pygame>=2.6.0
```

---

## 🚀 Usage

```bash
python main.py
```

### Controls

| Key | Action |
|---|---|
| `Enter` | Start game / Restart from game over |
| `R` | Restart (game over screen) |
| `Q` or `Esc` | Quit |

### Game Flow

1. **Menu screen** appears — wooden board with animated fruits and instructions.
2. Press **Enter** → 3-second countdown.
3. **Game starts** — fruits fly from the top. Move your index finger to slice.
4. **Avoid bombs** — black bombs with orange fuse = instant game over.
5. **Missing fruits** costs a life (max 5 hearts).
6. **Game over** — see your score, press R to restart or Q to quit.

---

## ⚙️ Configuration

Key parameters you can tweak at the top of `main.py`:

```python
WIDTH = 1280          # Resolution width
HEIGHT = 720          # Resolution height
GRAVITY = 0.15        # Fruit fall speed
SLASH_MAX_POINTS = 25 # Trail length
LIFE_INTERVAL = 100   # Points per extra life
LEVEL_INTERVAL = 500  # Points per level up
```

Fruit spawn rates and bomb chances auto-scale with level.

---

## 🏗️ Architecture

The entire game lives in a single file (`main.py`, ~900 lines) with the following modular components:

```
main.py
├── SpriteCache          # Pre-computes all 19 fruit sprites + bomb + wooden bg
│   ├── _make_watermelon, _make_strawberry, ...  # Per-fruit drawing functions
│   ├── _make_bomb                               # Bomb sprite
│   └── _make_wooden_background                  # Menu background texture
├── blit_sprite()        # Alpha-blits circular sprites onto frame
├── apply_vignette()     # Screen-edge darkening
├── SoundManager         # Procedural sound generation via numpy + pygame.mixer
├── Smoother             # Exponential moving average for cursor smoothing
├── Fruit                # Physics body with position, velocity, collision
├── SlashTrail           # 3-layer glow trail rendering
├── Particle             # Juice burst particles with gravity and fade
├── ScorePopup           # Floating score text with fade-out
├── draw_heart()         # Procedural heart shape (2 circles + triangle)
└── FruitNinjaGame       # Main game loop — menu, countdown, gameplay, game over
    ├── draw_menu()      # Wooden menu with title glow + animated fruits
    ├── draw_game_over() # Red-tinted overlay with score panel
    └── run()            # Primary game loop (OpenCV capture + MediaPipe + rendering)
```

### Rendering Pipeline

```
Camera frame → cv2.flip (mirror) → MediaPipe Hands → dark overlay (60%) 
→ vignette → fruit sprites → particles → slash trail → popups 
→ cursor → HUD → cv2.imshow
```

---

## 🧪 Technical Notes

- **Selfie Mirror**: Frames are flipped horizontally (`cv2.flip(frame, 1)`) before processing so your hand moves intuitively.
- **Sprite Blitting**: Fruits use masked alpha-blitting to render clean circles without square backgrounds.
- **Collision Radius**: Enlarged to `fruit_radius + 25px` for generous, satisfying slices.
- **Smoothing**: Exponential moving average (alpha=0.5) provides responsive yet jitter-free tracking.
- **No Two Same Fruits**: Consecutive duplicate fruit types are prevented by tracking `last_type`.
- **Top-Only Spawn**: All fruits enter from y=-50 at random x positions with varied velocities.
- **60fps Target**: Pre-computed sprites and efficient OpenCV operations aim for smooth 60fps playback.

---

## 📸 Screenshots

| Menu | Gameplay | Game Over |
|---|---|---|
| *(wooden board with animated fruit row)* | *(webcam background + fruits + slash trail)* | *(red tint + score panel)* |

*(Screenshots are generated live — run the game to see them!)*

---

## 🔮 Future Ideas

- [ ] **Zen Mode** — no bombs, endless play
- [ ] **Arcade Mode** — timed rounds with increasing speed
- [ ] **High Score Persistence** — save best scores to file
- [ ] **Dual Hand Support** — slice with both hands
- [ ] **Fruit Juice Splatter** — screen splashes on slice
- [ ] **Blade Trail Customization** — color picker for slash effect
- [ ] **Sound Toggle** — mute button in-game

---

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

---

## 🙏 Acknowledgments

- **[MediaPipe](https://mediapipe.dev)** — Google's cross-platform ML framework for hand tracking
- **[OpenCV](https://opencv.org)** — Computer vision library for rendering and capture
- **[Halfbrick Studios](https://halfbrick.com)** — The original Fruit Ninja game that inspired this project
- **[Pygame](https://pygame.org)** — Audio mixing backend

---

<div align="center">
  <p>Made with ❤️, Python, and a whole lot of numpy</p>
  <p>
    <a href="https://github.com/SparshMishra09/Fruit_Ninja/issues">Report Bug</a> ·
    <a href="https://github.com/SparshMishra09/Fruit_Ninja/issues">Request Feature</a>
  </p>
</div>
