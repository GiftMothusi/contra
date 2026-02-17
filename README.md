# Contra Force - Classic Side-Scrolling Shooter

![Contra Force Gameplay](contra.png)

A faithful recreation of the classic **Contra** arcade game, rebuilt from scratch using Pygame. This is a tribute to one of the most iconic run-and-gun action games of the 80s, bringing the intense side-scrolling shooter experience to modern systems.

![Python](https://img.shields.io/badge/Python-3.x-blue.svg)
![Pygame](https://img.shields.io/badge/Pygame-2.6.1-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## 🎮 About Contra

**Contra** is a legendary arcade game released by Konami in 1987, famous for its:

- **Intense run-and-gun gameplay** - Non-stop action with waves of enemies
- **Cooperative multiplayer** - Originally designed for two players (single-player in this version)
- **Iconic spread gun** - The most memorable weapon upgrade in gaming history
- **Challenging difficulty** - "Konami code" became famous because of this game
- **Memorable boss battles** - Epic encounters with massive enemy fortresses

This version captures the essence of what made Contra a classic: fast-paced action, responsive controls, and that addictive "one more try" gameplay loop.

## 🚀 Game Features

### Authentic Contra Experience
- **Classic side-scrolling action** with smooth 60 FPS gameplay
- **Multiple weapon types** including the iconic spread gun
- **Enemy variety** from foot soldiers to flying drones and massive bosses
- **Platform-based level design** with jump-through mechanics
- **Power-up system** for weapon upgrades and extra lives

### Modern Enhancements
- **Hand-crafted pixel art sprites** at 32x scale for crisp visuals
- **Parallax scrolling backgrounds** for depth and atmosphere
- **Particle effects and explosions** for satisfying combat feedback
- **Screen shake effects** for impactful moments
- **Retro synthesized sound effects** (gracefully handles no audio systems)

## 🎯 Gameplay

### Mission
You are an elite soldier fighting through enemy territory to destroy their base. Battle through waves of enemy forces, collect powerful weapon upgrades, and face off against a massive mechanical walker boss at the end.

### Controls
| Action | Keys |
|--------|------|
| Move Left/Right | ← → or A D |
| Jump | SPACE / ↑ / W |
| Aim Up | ↑ or W |
| Aim Diagonal | ↑ + ← → or W + A D |
| Aim Down | ↓ or S |
| Prone (still) | ↓ or S |
| Drop Through Platform | ↓ + Move |
| Shoot | Z / J / CTRL |
| Quit | ESC |

### Weapons
- **Normal Machine Gun**: Standard single-shot weapon
- **Spread Gun (Red S)**: Fires 5 bullets in a spread pattern - THE classic Contra weapon
- **Rapid Fire (Blue R)**: Fast-firing enhanced bullets
- **Extra Life (Heart)**: Adds one life (max 9)

### Enemies
- **Enemy Soldiers**: Ground troops that patrol and shoot
- **Gun Turrets**: Stationary defensive emplacements  
- **Flying Drones**: Airborne enemies with homing attacks
- **Mechanical Walker Boss**: Massive boss with multiple attack patterns

## 📦 Installation

### Quick Install (Ubuntu/Debian)
```bash
sudo apt install python3-pygame
python3 contra_game.py
```

### Other Systems
```bash
# Install pygame
pip install pygame

# Run the game
python3 contra_game.py
```

## 🎮 Classic Contra Elements Recreated

### ✅ What's Included
- **Run-and-gun core mechanics** - The fundamental Contra gameplay
- **Spread gun power-up** - The most iconic weapon from the original
- **Platform jumping** - Precise jumping mechanics
- **Enemy waves** - Classic enemy soldier patterns
- **Boss battle** - Epic final confrontation
- **Retro aesthetics** - Pixel art and classic arcade feel
- **Power-up system** - Weapon upgrades and extra lives

### 🎯 Game Flow
1. **Start** - Begin your mission at the edge of enemy territory
2. **Advance** - Fight through enemy forces using your machine gun
3. **Upgrade** - Collect power-ups to enhance your firepower
4. **Survive** - Navigate platforms and avoid enemy fire
5. **Conquer** - Face the massive mechanical walker boss
6. **Victory** - Complete your mission and save the day!

## 🛠️ Technical Details

- **Language**: Python 3.x with Pygame 2.6.1
- **Architecture**: Single-file game engine
- **Graphics**: Hand-drawn pixel art sprites (32x scale)
- **Performance**: 60 FPS with optimized rendering
- **Audio**: Retro synthesized sound effects
- **Input**: Keyboard controls with multiple key bindings

## 🏆 Scoring System

- **Enemy Soldier**: 100 points
- **Turret Destroyed**: 300 points  
- **Flying Drone**: 200 points
- **Power-up Collected**: 500 points
- **Boss Defeated**: 5000 points

## 🎮 Tips for Success

1. **Get the Spread Gun** - It's the most powerful weapon in the game
2. **Use Prone Position** - Makes you a smaller target while shooting
3. **Master Jumping** - Essential for avoiding enemy fire and reaching platforms
4. **Save Your Lives** - The boss battle is challenging - come prepared
5. **Learn Enemy Patterns** - Each enemy type has predictable behavior

## 📄 License

MIT License - Feel free to modify and distribute

## 🙏 Tribute

This game is a tribute to Konami's classic Contra series and the golden age of arcade gaming. The original Contra defined the run-and-gun genre and remains one of the most influential games ever made.

**"Konami Code"**: ↑↑↓↓←→←→BA (Not implemented, but remembered fondly!)

---

**Ready to relive the classic Contra experience? Run `python3 contra_game.py` and let the retro action begin!** 🎮
