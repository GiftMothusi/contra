#!/usr/bin/env python3
"""
CONTRA FORCE - A Contra-Style Side-Scrolling Shooter
Built with Pygame - Features hand-crafted pixel art sprites
"""

import pygame
import sys
import math
import random
import os

# ─── CONSTANTS ────────────────────────────────────────────────────────────────
SCREEN_W, SCREEN_H = 800, 600
FPS = 60
TILE = 32
GRAVITY = 0.6
MAX_FALL = 10
PLAYER_SPEED = 3.5
JUMP_FORCE = -11
BULLET_SPEED = 8
ENEMY_BULLET_SPEED = 4
SCROLL_THRESHOLD = 350

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (200, 30, 30)
DARK_RED = (140, 20, 20)
BLUE = (40, 80, 200)
DARK_BLUE = (20, 40, 120)
SKY_TOP = (10, 10, 40)
SKY_BOT = (30, 50, 100)
GREEN = (30, 130, 30)
DARK_GREEN = (15, 80, 15)
BROWN = (100, 60, 30)
DARK_BROWN = (60, 35, 15)
GRAY = (120, 120, 120)
DARK_GRAY = (70, 70, 70)
YELLOW = (240, 220, 50)
ORANGE = (230, 140, 30)
SKIN = (220, 180, 140)
DARK_SKIN = (180, 140, 100)
HAIR = (50, 30, 10)

pygame.init()
SOUND_ENABLED = False
try:
    pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
    SOUND_ENABLED = True
except Exception:
    print("Audio not available - running without sound")

screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
pygame.display.set_caption("CONTRA FORCE")
clock = pygame.time.Clock()


# ─── SOUND GENERATION ─────────────────────────────────────────────────────────
def generate_sound(frequency, duration, volume=0.3, wave_type="square"):
    """Generate retro-style sound effects"""
    if not SOUND_ENABLED:
        return None
    sample_rate = 22050
    n_samples = int(sample_rate * duration)
    buf = bytearray(n_samples * 2)
    max_amp = int(32767 * volume)

    for i in range(n_samples):
        t = i / sample_rate
        if wave_type == "square":
            val = max_amp if math.sin(2 * math.pi * frequency * t) > 0 else -max_amp
        elif wave_type == "noise":
            val = random.randint(-max_amp, max_amp)
            # Decay
            val = int(val * (1 - i / n_samples))
        elif wave_type == "sweep":
            freq = frequency * (1 - 0.5 * i / n_samples)
            val = int(max_amp * math.sin(2 * math.pi * freq * t) * (1 - i / n_samples))
        else:
            val = int(max_amp * math.sin(2 * math.pi * frequency * t))

        val = max(-32767, min(32767, val))
        buf[i * 2] = val & 0xFF
        buf[i * 2 + 1] = (val >> 8) & 0xFF

    sound = pygame.mixer.Sound(buffer=bytes(buf))
    return sound

# Create sounds
snd_shoot = generate_sound(800, 0.08, 0.2, "square")
snd_spread = generate_sound(600, 0.12, 0.2, "sweep")
snd_enemy_die = generate_sound(200, 0.2, 0.25, "sweep")
snd_player_hit = generate_sound(150, 0.3, 0.3, "noise")
snd_jump = generate_sound(400, 0.15, 0.15, "sweep")
snd_powerup = generate_sound(1000, 0.3, 0.2, "sweep")
snd_explosion = generate_sound(80, 0.4, 0.4, "noise")
snd_boss_hit = generate_sound(300, 0.15, 0.3, "square")

def play_sound(snd):
    if snd is not None:
        snd.play()


# ─── PIXEL ART SPRITE FACTORY ────────────────────────────────────────────────
def create_surface(w, h):
    s = pygame.Surface((w, h), pygame.SRCALPHA)
    return s

def draw_pixel(surf, x, y, color, scale=1):
    """Draw a scaled pixel"""
    pygame.draw.rect(surf, color, (x * scale, y * scale, scale, scale))

def create_player_sprites():
    """Create detailed player character sprites - muscular soldier"""
    sprites = {}
    scale = 2

    # ── STANDING / IDLE (16x24 base) ──
    for facing in ['right', 'left']:
        s = create_surface(32, 48)
        pixels = [
            # Headband (red)
            (6, 0, RED), (7, 0, RED), (8, 0, RED), (9, 0, RED),
            # Hair
            (5, 0, HAIR), (10, 0, HAIR),
            (5, 1, HAIR), (6, 1, HAIR), (7, 1, HAIR), (8, 1, HAIR), (9, 1, HAIR), (10, 1, HAIR),
            # Face
            (6, 2, SKIN), (7, 2, SKIN), (8, 2, SKIN), (9, 2, SKIN),
            (5, 3, SKIN), (6, 3, SKIN), (7, 3, WHITE), (8, 3, DARK_SKIN), (9, 3, SKIN), (10, 3, SKIN),
            (6, 4, SKIN), (7, 4, SKIN), (8, 4, SKIN), (9, 4, SKIN),
            (7, 5, DARK_SKIN), (8, 5, DARK_SKIN),  # mouth
            # Neck
            (7, 6, SKIN), (8, 6, SKIN),
            # Shoulders & torso (blue tank top)
            (4, 7, SKIN), (5, 7, BLUE), (6, 7, BLUE), (7, 7, BLUE), (8, 7, BLUE), (9, 7, BLUE), (10, 7, BLUE), (11, 7, SKIN),
            (4, 8, SKIN), (5, 8, BLUE), (6, 8, BLUE), (7, 8, BLUE), (8, 8, BLUE), (9, 8, BLUE), (10, 8, BLUE), (11, 8, SKIN),
            (5, 9, DARK_BLUE), (6, 9, BLUE), (7, 9, BLUE), (8, 9, BLUE), (9, 9, BLUE), (10, 9, DARK_BLUE),
            (5, 10, DARK_BLUE), (6, 10, BLUE), (7, 10, BLUE), (8, 10, BLUE), (9, 10, BLUE), (10, 10, DARK_BLUE),
            # Belt
            (5, 11, BROWN), (6, 11, BROWN), (7, 11, YELLOW), (8, 11, BROWN), (9, 11, BROWN), (10, 11, BROWN),
            # Arms (holding gun forward)
            (3, 8, SKIN), (2, 8, SKIN), (12, 8, SKIN), (13, 8, SKIN),
            (3, 9, SKIN), (12, 9, SKIN),
            # Gun
            (13, 9, GRAY), (14, 9, GRAY), (15, 9, DARK_GRAY),
            # Pants (green camo)
            (5, 12, GREEN), (6, 12, GREEN), (7, 12, DARK_GREEN), (8, 12, GREEN), (9, 12, GREEN), (10, 12, GREEN),
            (5, 13, GREEN), (6, 13, DARK_GREEN), (7, 13, GREEN), (8, 13, GREEN), (9, 13, DARK_GREEN), (10, 13, GREEN),
            (5, 14, GREEN), (6, 14, GREEN), (7, 14, GREEN), (8, 14, GREEN), (9, 14, GREEN), (10, 14, GREEN),
            (5, 15, GREEN), (6, 15, GREEN), (7, 15, DARK_GREEN), (8, 15, DARK_GREEN), (9, 15, GREEN), (10, 15, GREEN),
            # Legs separated
            (5, 16, GREEN), (6, 16, GREEN), (9, 16, GREEN), (10, 16, GREEN),
            (5, 17, GREEN), (6, 17, GREEN), (9, 17, GREEN), (10, 17, GREEN),
            (5, 18, DARK_GREEN), (6, 18, DARK_GREEN), (9, 18, DARK_GREEN), (10, 18, DARK_GREEN),
            # Boots
            (4, 19, DARK_BROWN), (5, 19, BROWN), (6, 19, BROWN), (9, 19, BROWN), (10, 19, BROWN), (11, 19, DARK_BROWN),
            (4, 20, DARK_BROWN), (5, 20, BROWN), (6, 20, BROWN), (9, 20, BROWN), (10, 20, BROWN), (11, 20, DARK_BROWN),
            (3, 21, DARK_BROWN), (4, 21, BROWN), (5, 21, BROWN), (6, 21, BROWN), (9, 21, BROWN), (10, 21, BROWN), (11, 21, BROWN), (12, 21, DARK_BROWN),
        ]
        for px, py, col in pixels:
            draw_pixel(s, px, py, col, scale)
        if facing == 'left':
            s = pygame.transform.flip(s, True, False)
        sprites[f'idle_{facing}'] = s

    # ── RUNNING FRAMES ──
    for frame in range(4):
        for facing in ['right', 'left']:
            s = create_surface(32, 48)
            # Copy upper body from idle
            base_pixels = [
                (6, 0, RED), (7, 0, RED), (8, 0, RED), (9, 0, RED),
                (5, 0, HAIR), (10, 0, HAIR),
                (5, 1, HAIR), (6, 1, HAIR), (7, 1, HAIR), (8, 1, HAIR), (9, 1, HAIR), (10, 1, HAIR),
                (6, 2, SKIN), (7, 2, SKIN), (8, 2, SKIN), (9, 2, SKIN),
                (5, 3, SKIN), (6, 3, SKIN), (7, 3, WHITE), (8, 3, DARK_SKIN), (9, 3, SKIN), (10, 3, SKIN),
                (6, 4, SKIN), (7, 4, SKIN), (8, 4, SKIN), (9, 4, SKIN),
                (7, 5, DARK_SKIN), (8, 5, DARK_SKIN),
                (7, 6, SKIN), (8, 6, SKIN),
                (4, 7, SKIN), (5, 7, BLUE), (6, 7, BLUE), (7, 7, BLUE), (8, 7, BLUE), (9, 7, BLUE), (10, 7, BLUE), (11, 7, SKIN),
                (4, 8, SKIN), (5, 8, BLUE), (6, 8, BLUE), (7, 8, BLUE), (8, 8, BLUE), (9, 8, BLUE), (10, 8, BLUE), (11, 8, SKIN),
                (5, 9, DARK_BLUE), (6, 9, BLUE), (7, 9, BLUE), (8, 9, BLUE), (9, 9, BLUE), (10, 9, DARK_BLUE),
                (5, 10, DARK_BLUE), (6, 10, BLUE), (7, 10, BLUE), (8, 10, BLUE), (9, 10, BLUE), (10, 10, DARK_BLUE),
                (5, 11, BROWN), (6, 11, BROWN), (7, 11, YELLOW), (8, 11, BROWN), (9, 11, BROWN), (10, 11, BROWN),
                (3, 8, SKIN), (2, 8, SKIN), (12, 8, SKIN), (13, 8, SKIN),
                (3, 9, SKIN), (12, 9, SKIN),
                (13, 9, GRAY), (14, 9, GRAY), (15, 9, DARK_GRAY),
            ]
            for px, py, col in base_pixels:
                draw_pixel(s, px, py, col, scale)

            # Animated legs
            leg_frames = [
                # Frame 0: stride right
                [(5, 12, GREEN), (6, 12, GREEN), (8, 12, GREEN), (9, 12, GREEN),
                 (4, 13, GREEN), (5, 13, GREEN), (9, 13, GREEN), (10, 13, GREEN),
                 (3, 14, GREEN), (4, 14, GREEN), (10, 14, GREEN), (11, 14, GREEN),
                 (3, 15, GREEN), (4, 15, GREEN), (10, 15, GREEN), (11, 15, GREEN),
                 (3, 16, DARK_GREEN), (4, 16, DARK_GREEN), (10, 16, DARK_GREEN), (11, 16, DARK_GREEN),
                 (2, 17, BROWN), (3, 17, BROWN), (4, 17, BROWN), (10, 17, BROWN), (11, 17, BROWN), (12, 17, BROWN),
                 (2, 18, DARK_BROWN), (3, 18, BROWN), (10, 18, BROWN), (12, 18, DARK_BROWN)],
                # Frame 1: together
                [(6, 12, GREEN), (7, 12, GREEN), (8, 12, GREEN), (9, 12, GREEN),
                 (6, 13, GREEN), (7, 13, GREEN), (8, 13, GREEN), (9, 13, GREEN),
                 (6, 14, GREEN), (7, 14, GREEN), (8, 14, GREEN), (9, 14, GREEN),
                 (6, 15, GREEN), (7, 15, GREEN), (8, 15, GREEN), (9, 15, GREEN),
                 (6, 16, DARK_GREEN), (7, 16, DARK_GREEN), (8, 16, DARK_GREEN), (9, 16, DARK_GREEN),
                 (5, 17, BROWN), (6, 17, BROWN), (7, 17, BROWN), (8, 17, BROWN), (9, 17, BROWN), (10, 17, BROWN),
                 (5, 18, DARK_BROWN), (6, 18, BROWN), (9, 18, BROWN), (10, 18, DARK_BROWN)],
                # Frame 2: stride left
                [(6, 12, GREEN), (7, 12, GREEN), (9, 12, GREEN), (10, 12, GREEN),
                 (7, 13, GREEN), (8, 13, GREEN), (10, 13, GREEN), (11, 13, GREEN),
                 (8, 14, GREEN), (9, 14, GREEN), (11, 14, GREEN), (12, 14, GREEN),
                 (8, 15, GREEN), (9, 15, GREEN), (11, 15, GREEN), (12, 15, GREEN),
                 (8, 16, DARK_GREEN), (9, 16, DARK_GREEN), (11, 16, DARK_GREEN), (12, 16, DARK_GREEN),
                 (7, 17, BROWN), (8, 17, BROWN), (9, 17, BROWN), (11, 17, BROWN), (12, 17, BROWN), (13, 17, BROWN),
                 (7, 18, DARK_BROWN), (8, 18, BROWN), (12, 18, BROWN), (13, 18, DARK_BROWN)],
                # Frame 3: together (slightly different)
                [(6, 12, GREEN), (7, 12, DARK_GREEN), (8, 12, GREEN), (9, 12, GREEN),
                 (6, 13, GREEN), (7, 13, GREEN), (8, 13, DARK_GREEN), (9, 13, GREEN),
                 (6, 14, GREEN), (7, 14, GREEN), (8, 14, GREEN), (9, 14, GREEN),
                 (6, 15, DARK_GREEN), (7, 15, GREEN), (8, 15, GREEN), (9, 15, DARK_GREEN),
                 (6, 16, DARK_GREEN), (7, 16, GREEN), (8, 16, GREEN), (9, 16, DARK_GREEN),
                 (5, 17, BROWN), (6, 17, BROWN), (7, 17, BROWN), (8, 17, BROWN), (9, 17, BROWN), (10, 17, BROWN),
                 (5, 18, DARK_BROWN), (6, 18, BROWN), (9, 18, BROWN), (10, 18, DARK_BROWN)],
            ]
            for px, py, col in leg_frames[frame]:
                draw_pixel(s, px, py, col, scale)

            if facing == 'left':
                s = pygame.transform.flip(s, True, False)
            sprites[f'run_{facing}_{frame}'] = s

    # ── JUMP sprite ──
    for facing in ['right', 'left']:
        s = create_surface(32, 44)
        jump_pixels = [
            # Tucked body
            (6, 0, RED), (7, 0, RED), (8, 0, RED), (9, 0, RED),
            (5, 0, HAIR), (10, 0, HAIR),
            (5, 1, HAIR), (6, 1, HAIR), (7, 1, HAIR), (8, 1, HAIR), (9, 1, HAIR), (10, 1, HAIR),
            (6, 2, SKIN), (7, 2, SKIN), (8, 2, SKIN), (9, 2, SKIN),
            (5, 3, SKIN), (6, 3, SKIN), (7, 3, WHITE), (8, 3, DARK_SKIN), (9, 3, SKIN), (10, 3, SKIN),
            (6, 4, SKIN), (7, 4, SKIN), (8, 4, SKIN), (9, 4, SKIN),
            (7, 5, DARK_SKIN), (8, 5, DARK_SKIN),
            (7, 6, SKIN), (8, 6, SKIN),
            (4, 7, SKIN), (5, 7, BLUE), (6, 7, BLUE), (7, 7, BLUE), (8, 7, BLUE), (9, 7, BLUE), (10, 7, BLUE), (11, 7, SKIN),
            (4, 8, SKIN), (5, 8, BLUE), (6, 8, BLUE), (7, 8, BLUE), (8, 8, BLUE), (9, 8, BLUE), (10, 8, BLUE), (11, 8, SKIN),
            (5, 9, DARK_BLUE), (6, 9, BLUE), (7, 9, BLUE), (8, 9, BLUE), (9, 9, BLUE), (10, 9, DARK_BLUE),
            (5, 10, DARK_BLUE), (6, 10, BLUE), (7, 10, BLUE), (8, 10, BLUE), (9, 10, BLUE), (10, 10, DARK_BLUE),
            (5, 11, BROWN), (6, 11, BROWN), (7, 11, YELLOW), (8, 11, BROWN), (9, 11, BROWN), (10, 11, BROWN),
            (3, 8, SKIN), (2, 8, SKIN), (12, 8, SKIN), (13, 8, SKIN),
            (13, 9, GRAY), (14, 9, GRAY), (15, 9, DARK_GRAY),
            # Tucked legs
            (5, 12, GREEN), (6, 12, GREEN), (7, 12, GREEN), (8, 12, GREEN), (9, 12, GREEN), (10, 12, GREEN),
            (4, 13, GREEN), (5, 13, GREEN), (10, 13, GREEN), (11, 13, GREEN),
            (3, 14, GREEN), (4, 14, DARK_GREEN), (11, 14, DARK_GREEN), (12, 14, GREEN),
            (3, 15, BROWN), (4, 15, BROWN), (11, 15, BROWN), (12, 15, BROWN),
            (4, 16, DARK_BROWN), (5, 16, BROWN), (10, 16, BROWN), (11, 16, DARK_BROWN),
        ]
        for px, py, col in jump_pixels:
            draw_pixel(s, px, py, col, scale)
        if facing == 'left':
            s = pygame.transform.flip(s, True, False)
        sprites[f'jump_{facing}'] = s

    # ── PRONE sprite ──
    for facing in ['right', 'left']:
        s = create_surface(48, 24)
        prone_pixels = [
            # Lying down body
            (2, 2, HAIR), (3, 2, HAIR), (4, 2, SKIN), (5, 2, SKIN),
            (1, 3, HAIR), (2, 3, SKIN), (3, 3, SKIN), (4, 3, WHITE), (5, 3, SKIN),
            (2, 4, SKIN), (3, 4, SKIN), (4, 4, SKIN), (5, 4, RED),
            (6, 2, SKIN), (6, 3, BLUE), (7, 3, BLUE), (8, 3, BLUE), (9, 3, BLUE), (10, 3, BLUE),
            (6, 4, BLUE), (7, 4, BLUE), (8, 4, BLUE), (9, 4, BLUE), (10, 4, BLUE),
            (11, 3, BLUE), (12, 3, BLUE), (13, 3, GREEN), (14, 3, GREEN), (15, 3, GREEN),
            (11, 4, BROWN), (12, 4, GREEN), (13, 4, GREEN), (14, 4, GREEN), (15, 4, GREEN),
            (16, 3, GREEN), (17, 3, GREEN), (18, 3, DARK_GREEN), (19, 3, BROWN), (20, 3, BROWN),
            (16, 4, DARK_GREEN), (17, 4, GREEN), (18, 4, GREEN), (19, 4, BROWN), (20, 4, DARK_BROWN),
            # Gun
            (0, 3, GRAY), (-1, 3, GRAY), (-2, 3, DARK_GRAY),
        ]
        for px, py, col in prone_pixels:
            if px >= 0:
                draw_pixel(s, px, py, col, scale)
        if facing == 'left':
            s = pygame.transform.flip(s, True, False)
        sprites[f'prone_{facing}'] = s

    return sprites


def create_enemy_soldier_sprites():
    """Create enemy soldier sprites"""
    sprites = {}
    scale = 2
    for facing in ['right', 'left']:
        s = create_surface(28, 44)
        pixels = [
            # Helmet
            (5, 0, DARK_GRAY), (6, 0, GRAY), (7, 0, GRAY), (8, 0, DARK_GRAY),
            (4, 1, DARK_GRAY), (5, 1, GRAY), (6, 1, GRAY), (7, 1, GRAY), (8, 1, GRAY), (9, 1, DARK_GRAY),
            # Face
            (5, 2, SKIN), (6, 2, SKIN), (7, 2, SKIN), (8, 2, SKIN),
            (5, 3, SKIN), (6, 3, (30,30,30)), (7, 3, SKIN), (8, 3, SKIN),
            (6, 4, DARK_SKIN), (7, 4, DARK_SKIN),
            # Neck
            (6, 5, SKIN), (7, 5, SKIN),
            # Body (red uniform)
            (4, 6, DARK_RED), (5, 6, RED), (6, 6, RED), (7, 6, RED), (8, 6, RED), (9, 6, DARK_RED),
            (3, 7, SKIN), (4, 7, RED), (5, 7, RED), (6, 7, RED), (7, 7, RED), (8, 7, RED), (9, 7, RED), (10, 7, SKIN),
            (4, 8, DARK_RED), (5, 8, RED), (6, 8, RED), (7, 8, RED), (8, 8, RED), (9, 8, DARK_RED),
            (4, 9, DARK_RED), (5, 9, RED), (6, 9, RED), (7, 9, RED), (8, 9, RED), (9, 9, DARK_RED),
            # Belt
            (4, 10, BROWN), (5, 10, BROWN), (6, 10, YELLOW), (7, 10, BROWN), (8, 10, BROWN), (9, 10, BROWN),
            # Pants
            (4, 11, DARK_GRAY), (5, 11, GRAY), (6, 11, GRAY), (7, 11, GRAY), (8, 11, GRAY), (9, 11, DARK_GRAY),
            (4, 12, DARK_GRAY), (5, 12, GRAY), (6, 12, GRAY), (7, 12, GRAY), (8, 12, GRAY), (9, 12, DARK_GRAY),
            (4, 13, GRAY), (5, 13, GRAY), (8, 13, GRAY), (9, 13, GRAY),
            (4, 14, GRAY), (5, 14, GRAY), (8, 14, GRAY), (9, 14, GRAY),
            (4, 15, DARK_GRAY), (5, 15, DARK_GRAY), (8, 15, DARK_GRAY), (9, 15, DARK_GRAY),
            # Boots
            (3, 16, (30,20,10)), (4, 16, DARK_BROWN), (5, 16, DARK_BROWN), (8, 16, DARK_BROWN), (9, 16, DARK_BROWN), (10, 16, (30,20,10)),
            # Arms + gun
            (2, 7, SKIN), (1, 7, GRAY), (0, 7, GRAY), (10, 7, SKIN), (11, 7, SKIN),
            (11, 8, GRAY), (12, 8, GRAY), (13, 8, DARK_GRAY),
        ]
        for px, py, col in pixels:
            draw_pixel(s, px, py, col, scale)
        if facing == 'left':
            s = pygame.transform.flip(s, True, False)
        sprites[f'soldier_{facing}'] = s
    return sprites


def create_turret_sprite():
    """Create a turret/gun emplacement"""
    s = create_surface(40, 36)
    scale = 2
    pixels = [
        # Base
        (5, 14, DARK_GRAY), (6, 14, GRAY), (7, 14, GRAY), (8, 14, GRAY), (9, 14, GRAY),
        (10, 14, GRAY), (11, 14, GRAY), (12, 14, GRAY), (13, 14, GRAY), (14, 14, DARK_GRAY),
        (4, 15, DARK_GRAY), (5, 15, GRAY), (6, 15, GRAY), (7, 15, GRAY), (8, 15, GRAY),
        (9, 15, GRAY), (10, 15, GRAY), (11, 15, GRAY), (12, 15, GRAY), (13, 15, GRAY), (14, 15, GRAY), (15, 15, DARK_GRAY),
        (4, 16, (40,40,40)), (5, 16, DARK_GRAY), (6, 16, DARK_GRAY), (7, 16, DARK_GRAY), (8, 16, DARK_GRAY),
        (9, 16, DARK_GRAY), (10, 16, DARK_GRAY), (11, 16, DARK_GRAY), (12, 16, DARK_GRAY), (13, 16, DARK_GRAY), (14, 16, DARK_GRAY), (15, 16, (40,40,40)),
        # Dome
        (7, 10, DARK_GRAY), (8, 10, GRAY), (9, 10, GRAY), (10, 10, GRAY), (11, 10, GRAY), (12, 10, DARK_GRAY),
        (6, 11, DARK_GRAY), (7, 11, GRAY), (8, 11, (150,150,150)), (9, 11, GRAY), (10, 11, GRAY), (11, 11, GRAY), (12, 11, GRAY), (13, 11, DARK_GRAY),
        (6, 12, DARK_GRAY), (7, 12, GRAY), (8, 12, GRAY), (9, 12, GRAY), (10, 12, GRAY), (11, 12, GRAY), (12, 12, GRAY), (13, 12, DARK_GRAY),
        (6, 13, DARK_GRAY), (7, 13, GRAY), (8, 13, GRAY), (9, 13, RED), (10, 13, RED), (11, 13, GRAY), (12, 13, GRAY), (13, 13, DARK_GRAY),
        # Barrel
        (14, 12, GRAY), (15, 12, GRAY), (16, 12, GRAY), (17, 12, DARK_GRAY), (18, 12, DARK_GRAY), (19, 12, DARK_GRAY),
    ]
    for px, py, col in pixels:
        draw_pixel(s, px, py, col, scale)
    return s


def create_flying_enemy_sprite():
    """Create flying drone enemy"""
    s = create_surface(32, 24)
    scale = 2
    pixels = [
        # Body
        (6, 3, DARK_GRAY), (7, 3, GRAY), (8, 3, GRAY), (9, 3, DARK_GRAY),
        (5, 4, DARK_GRAY), (6, 4, GRAY), (7, 4, (150,150,150)), (8, 4, GRAY), (9, 4, GRAY), (10, 4, DARK_GRAY),
        (5, 5, DARK_GRAY), (6, 5, GRAY), (7, 5, RED), (8, 5, RED), (9, 5, GRAY), (10, 5, DARK_GRAY),
        (6, 6, DARK_GRAY), (7, 6, GRAY), (8, 6, GRAY), (9, 6, DARK_GRAY),
        # Wings
        (2, 3, GRAY), (3, 3, GRAY), (4, 3, GRAY),
        (11, 3, GRAY), (12, 3, GRAY), (13, 3, GRAY),
        (1, 4, DARK_GRAY), (2, 4, GRAY), (3, 4, GRAY),
        (12, 4, GRAY), (13, 4, GRAY), (14, 4, DARK_GRAY),
        # Gun underneath
        (7, 7, DARK_GRAY), (8, 7, DARK_GRAY),
        (7, 8, GRAY), (8, 8, GRAY),
    ]
    for px, py, col in pixels:
        draw_pixel(s, px, py, col, scale)
    return s


def create_boss_sprite():
    """Create a large boss - Mechanical Walker"""
    s = create_surface(96, 96)
    scale = 2
    # Main body - large armored mech
    for y in range(10, 25):
        for x in range(10, 38):
            shade = 100 + random.randint(-15, 15)
            if x == 10 or x == 37 or y == 10 or y == 24:
                draw_pixel(s, x, y, (shade-40, shade-40, shade-40), scale)
            else:
                draw_pixel(s, x, y, (shade, shade, shade), scale)

    # Red eye/core
    for y in range(14, 18):
        for x in range(20, 28):
            if (x - 24) ** 2 + (y - 16) ** 2 < 12:
                draw_pixel(s, x, y, (200 + random.randint(0, 55), 20, 20), scale)

    # Cannons
    for y in range(16, 19):
        for x in range(38, 47):
            draw_pixel(s, x, y, (DARK_GRAY[0] + random.randint(-10, 10),) * 3, scale)

    # Legs
    for leg_x in [14, 30]:
        for y in range(25, 40):
            for x in range(leg_x, leg_x + 5):
                shade = 80 + random.randint(-10, 10)
                draw_pixel(s, x, y, (shade, shade, shade), scale)
        # Feet
        for x in range(leg_x - 2, leg_x + 7):
            draw_pixel(s, x, 40, DARK_GRAY, scale)
            draw_pixel(s, x, 41, (40, 40, 40), scale)

    # Armor plating details
    for x in range(12, 36, 4):
        draw_pixel(s, x, 12, YELLOW, scale)
    for y in range(12, 23, 3):
        draw_pixel(s, 12, y, (60, 60, 60), scale)
        draw_pixel(s, 35, y, (60, 60, 60), scale)

    return s


def create_powerup_sprites():
    """Create weapon powerup sprites"""
    sprites = {}
    scale = 2

    # Spread (S)
    s = create_surface(20, 20)
    for y in range(0, 10):
        for x in range(0, 10):
            if x == 0 or x == 9 or y == 0 or y == 9:
                draw_pixel(s, x, y, RED, scale)
            else:
                draw_pixel(s, x, y, (180, 30, 30), scale)
    # Letter S
    for px, py in [(3,2),(4,2),(5,2),(6,2), (3,3),(3,4), (4,4),(5,4),(6,4), (6,5),(6,6), (3,7),(4,7),(5,7),(6,7)]:
        draw_pixel(s, px, py, WHITE, scale)
    sprites['spread'] = s

    # Rapid (R)
    s = create_surface(20, 20)
    for y in range(0, 10):
        for x in range(0, 10):
            if x == 0 or x == 9 or y == 0 or y == 9:
                draw_pixel(s, x, y, BLUE, scale)
            else:
                draw_pixel(s, x, y, (30, 60, 180), scale)
    # Letter R
    for px, py in [(3,2),(4,2),(5,2),(6,2), (3,3),(6,3), (3,4),(4,4),(5,4),(6,4), (3,5),(5,5), (3,6),(6,6), (3,7),(6,7)]:
        draw_pixel(s, px, py, WHITE, scale)
    sprites['rapid'] = s

    # Extra life (heart)
    s = create_surface(20, 20)
    for y in range(0, 10):
        for x in range(0, 10):
            if x == 0 or x == 9 or y == 0 or y == 9:
                draw_pixel(s, x, y, (200, 50, 50), scale)
            else:
                draw_pixel(s, x, y, (150, 30, 30), scale)
    # Heart shape
    for px, py in [(3,3),(4,2),(5,3),(6,2),(7,3), (3,4),(4,4),(5,4),(6,4),(7,4), (4,5),(5,5),(6,5), (5,6)]:
        draw_pixel(s, px, py, (255, 100, 100), scale)
    sprites['life'] = s

    return sprites


def create_bullet_sprite():
    s = create_surface(8, 4)
    pygame.draw.rect(s, YELLOW, (0, 0, 6, 4))
    pygame.draw.rect(s, WHITE, (0, 1, 4, 2))
    return s

def create_enemy_bullet_sprite():
    s = create_surface(6, 6)
    pygame.draw.circle(s, (255, 80, 80), (3, 3), 3)
    pygame.draw.circle(s, (255, 200, 200), (3, 3), 1)
    return s

def create_explosion_frames():
    frames = []
    for i in range(6):
        size = 16 + i * 10
        s = create_surface(size, size)
        center = size // 2
        # Outer
        r = center - 2
        colors = [(255, 200, 50), (255, 150, 30), (255, 100, 20), (200, 60, 10), (150, 40, 10), (80, 20, 5)]
        pygame.draw.circle(s, colors[i], (center, center), r)
        if i < 4:
            pygame.draw.circle(s, (255, 255, 200), (center, center), r // 2)
        # Sparks
        for _ in range(5):
            angle = random.random() * math.pi * 2
            dist = random.randint(r // 2, r)
            sx = int(center + math.cos(angle) * dist)
            sy = int(center + math.sin(angle) * dist)
            if 0 <= sx < size and 0 <= sy < size:
                pygame.draw.circle(s, YELLOW, (sx, sy), max(1, 3 - i // 2))
        frames.append(s)
    return frames


# ─── BACKGROUND RENDERING ────────────────────────────────────────────────────
def create_parallax_bg():
    """Create layered parallax background"""
    layers = []

    # Sky gradient
    sky = pygame.Surface((SCREEN_W, SCREEN_H))
    for y in range(SCREEN_H):
        t = y / SCREEN_H
        r = int(SKY_TOP[0] * (1 - t) + SKY_BOT[0] * t)
        g = int(SKY_TOP[1] * (1 - t) + SKY_BOT[1] * t)
        b = int(SKY_TOP[2] * (1 - t) + SKY_BOT[2] * t)
        pygame.draw.line(sky, (r, g, b), (0, y), (SCREEN_W, y))

    # Stars
    for _ in range(80):
        x, y = random.randint(0, SCREEN_W - 1), random.randint(0, SCREEN_H // 2)
        brightness = random.randint(150, 255)
        size = random.choice([1, 1, 1, 2])
        pygame.draw.circle(sky, (brightness, brightness, brightness), (x, y), size)

    # Moon
    pygame.draw.circle(sky, (220, 220, 200), (650, 80), 30)
    pygame.draw.circle(sky, (200, 200, 180), (645, 75), 28)
    layers.append(('sky', sky, 0))

    # Distant mountains
    mountains = pygame.Surface((SCREEN_W * 2, SCREEN_H), pygame.SRCALPHA)
    points = [(0, SCREEN_H)]
    x = 0
    while x < SCREEN_W * 2:
        peak_h = random.randint(200, 350)
        points.append((x, SCREEN_H - peak_h))
        x += random.randint(80, 200)
    points.append((SCREEN_W * 2, SCREEN_H))
    pygame.draw.polygon(mountains, (20, 30, 50), points)
    # Snow caps
    for i in range(1, len(points) - 1):
        px, py = points[i]
        pygame.draw.polygon(mountains, (180, 180, 200),
                            [(px - 15, py + 20), (px, py), (px + 15, py + 20)])
    layers.append(('mountains', mountains, 0.1))

    # Mid-ground trees
    trees = pygame.Surface((SCREEN_W * 3, SCREEN_H), pygame.SRCALPHA)
    for i in range(60):
        tx = random.randint(0, SCREEN_W * 3)
        th = random.randint(60, 150)
        ty = SCREEN_H - 160 - random.randint(0, 40)
        trunk_w = th // 10
        # Trunk
        pygame.draw.rect(trees, DARK_BROWN, (tx - trunk_w // 2, ty, trunk_w, th))
        # Foliage layers
        for j in range(3):
            fw = th // 2 - j * 10
            fh = th // 4
            fy = ty - fh * j + j * 10
            color = (10 + random.randint(0, 20), 50 + random.randint(0, 30), 10 + random.randint(0, 15))
            pygame.draw.polygon(trees, color, [(tx - fw, fy + fh), (tx, fy), (tx + fw, fy + fh)])
    layers.append(('trees', trees, 0.3))

    return layers


# ─── LEVEL DATA ───────────────────────────────────────────────────────────────
def create_level():
    """Create level layout with platforms and enemy placements"""
    level_width = 200  # in tiles
    solid_platforms = []    # Ground - solid from all sides
    oneway_platforms = []   # Elevated - can jump through from below
    enemies = []
    powerups = []

    # Ground (solid)
    for x in range(0, level_width * TILE, TILE):
        # Gaps in ground
        tile_x = x // TILE
        if tile_x in range(25, 28) or tile_x in range(55, 58) or tile_x in range(95, 98) or tile_x in range(140, 143):
            continue
        solid_platforms.append(pygame.Rect(x, SCREEN_H - TILE, TILE, TILE))
        # Sub-ground
        solid_platforms.append(pygame.Rect(x, SCREEN_H, TILE, TILE))

    # Elevated platforms (one-way - jump through from below, land on top)
    plat_configs = [
        (8, 14, 5), (16, 12, 4), (22, 10, 3), (30, 13, 6),
        (40, 11, 4), (45, 9, 3), (50, 13, 5), (58, 11, 6),
        (65, 9, 3), (70, 14, 4), (75, 12, 5), (80, 10, 3),
        (88, 13, 6), (95, 11, 4), (100, 9, 3), (105, 14, 5),
        (112, 12, 4), (118, 10, 6), (125, 13, 3), (130, 11, 5),
        (138, 14, 4), (145, 12, 6), (152, 10, 3), (158, 13, 5),
        (165, 11, 4), (172, 9, 3), (178, 14, 6),
    ]
    for tx, ty_tile, width in plat_configs:
        for i in range(width):
            oneway_platforms.append(pygame.Rect((tx + i) * TILE, ty_tile * TILE, TILE, TILE))

    # Enemies
    enemy_configs = [
        ('soldier', 12 * TILE, SCREEN_H - TILE * 2),
        ('soldier', 20 * TILE, 12 * TILE - 44),
        ('soldier', 35 * TILE, SCREEN_H - TILE * 2),
        ('turret', 32 * TILE, 13 * TILE - 36),
        ('flying', 38 * TILE, 8 * TILE),
        ('soldier', 48 * TILE, SCREEN_H - TILE * 2),
        ('soldier', 52 * TILE, 13 * TILE - 44),
        ('turret', 60 * TILE, 11 * TILE - 36),
        ('flying', 62 * TILE, 7 * TILE),
        ('soldier', 68 * TILE, SCREEN_H - TILE * 2),
        ('soldier', 73 * TILE, 12 * TILE - 44),
        ('turret', 78 * TILE, 10 * TILE - 36),
        ('flying', 82 * TILE, 6 * TILE),
        ('soldier', 85 * TILE, SCREEN_H - TILE * 2),
        ('soldier', 90 * TILE, SCREEN_H - TILE * 2),
        ('turret', 92 * TILE, 13 * TILE - 36),
        ('flying', 100 * TILE, 7 * TILE),
        ('soldier', 103 * TILE, SCREEN_H - TILE * 2),
        ('soldier', 108 * TILE, 14 * TILE - 44),
        ('turret', 115 * TILE, 10 * TILE - 36),
        ('flying', 120 * TILE, 6 * TILE),
        ('soldier', 128 * TILE, SCREEN_H - TILE * 2),
        ('soldier', 133 * TILE, 11 * TILE - 44),
        ('turret', 138 * TILE, 14 * TILE - 36),
        ('flying', 142 * TILE, 8 * TILE),
        ('soldier', 148 * TILE, SCREEN_H - TILE * 2),
        ('soldier', 155 * TILE, 13 * TILE - 44),
        ('turret', 160 * TILE, 10 * TILE - 36),
        ('soldier', 168 * TILE, SCREEN_H - TILE * 2),
        ('soldier', 175 * TILE, SCREEN_H - TILE * 2),
        ('flying', 170 * TILE, 7 * TILE),
    ]
    for etype, ex, ey in enemy_configs:
        enemies.append({'type': etype, 'x': ex, 'y': ey, 'hp': 1 if etype == 'soldier' else (3 if etype == 'turret' else 2),
                        'alive': True, 'dir': -1, 'shoot_timer': random.randint(30, 90),
                        'patrol_start': ex - 60, 'patrol_end': ex + 60, 'bob_offset': random.random() * math.pi * 2})

    # Powerups
    powerup_configs = [
        ('spread', 18 * TILE, 10 * TILE),
        ('rapid', 47 * TILE, 8 * TILE),
        ('life', 67 * TILE, 8 * TILE),
        ('spread', 105 * TILE, 8 * TILE),
        ('rapid', 135 * TILE, 10 * TILE),
        ('life', 160 * TILE, 8 * TILE),
    ]
    for ptype, px, py in powerup_configs:
        powerups.append({'type': ptype, 'x': px, 'y': py, 'collected': False, 'bob': random.random() * math.pi * 2})

    # Boss at end
    boss = {'x': 185 * TILE, 'y': SCREEN_H - TILE - 192, 'hp': 50, 'max_hp': 50,
            'alive': True, 'phase': 0, 'timer': 0, 'flash': 0}

    return solid_platforms, oneway_platforms, enemies, powerups, boss, level_width * TILE


def draw_tile(surface, rect, scroll_x, is_oneway=False):
    """Draw ground/platform tiles with detail"""
    rx = rect.x - scroll_x
    ry = rect.y
    if rx < -TILE or rx > SCREEN_W:
        return

    if rect.y >= SCREEN_H:
        # Underground tile
        pygame.draw.rect(surface, DARK_BROWN, (rx, ry, TILE, TILE))
        pygame.draw.rect(surface, (80, 50, 25), (rx + 2, ry + 2, TILE - 4, TILE - 4))
    elif rect.y == SCREEN_H - TILE:
        # Ground surface
        pygame.draw.rect(surface, DARK_GREEN, (rx, ry, TILE, TILE))
        pygame.draw.rect(surface, GREEN, (rx, ry, TILE, 6))
        # Grass blades
        for gx in range(0, TILE, 4):
            h = random.randint(2, 5)
            pygame.draw.line(surface, (50, 160, 50), (rx + gx, ry), (rx + gx + 1, ry - h), 1)
    elif is_oneway:
        # One-way platform - wooden planks with visible gaps (looks jump-through-able)
        pygame.draw.rect(surface, (100, 75, 45), (rx, ry, TILE, TILE))
        # Top edge highlight (the landing surface)
        pygame.draw.rect(surface, (140, 110, 70), (rx, ry, TILE, 5))
        pygame.draw.line(surface, (170, 140, 90), (rx, ry), (rx + TILE, ry), 1)
        # Wood grain
        pygame.draw.line(surface, (75, 55, 30), (rx + 4, ry + 8), (rx + TILE - 4, ry + 8), 1)
        pygame.draw.line(surface, (75, 55, 30), (rx + 2, ry + 18), (rx + TILE - 2, ry + 18), 1)
        pygame.draw.line(surface, (75, 55, 30), (rx + 6, ry + 26), (rx + TILE - 6, ry + 26), 1)
        # Bottom edge - slight gap to show it's pass-through
        pygame.draw.rect(surface, (60, 40, 20), (rx, ry + TILE - 3, TILE, 3))
    else:
        # Solid platform tile (stone/brick)
        pygame.draw.rect(surface, (90, 90, 100), (rx, ry, TILE, TILE))
        pygame.draw.rect(surface, (110, 110, 120), (rx + 1, ry + 1, TILE - 2, 4))
        pygame.draw.rect(surface, (60, 60, 70), (rx + 1, ry + TILE - 3, TILE - 2, 2))
        # Brick pattern
        if (rect.x // TILE) % 2 == 0:
            pygame.draw.line(surface, (50, 50, 60), (rx + TILE // 2, ry + 6), (rx + TILE // 2, ry + TILE), 1)
        else:
            pygame.draw.line(surface, (50, 50, 60), (rx, ry + TILE // 2), (rx + TILE, ry + TILE // 2), 1)


# ─── GAME CLASSES ─────────────────────────────────────────────────────────────
class Particle:
    def __init__(self, x, y, dx, dy, color, life):
        self.x, self.y = x, y
        self.dx, self.dy = dx, dy
        self.color = color
        self.life = life
        self.max_life = life

    def update(self):
        self.x += self.dx
        self.y += self.dy
        self.dy += 0.15
        self.life -= 1
        return self.life > 0

    def draw(self, surface, scroll_x):
        alpha = self.life / self.max_life
        size = max(1, int(3 * alpha))
        sx = int(self.x - scroll_x)
        sy = int(self.y)
        if 0 <= sx < SCREEN_W and 0 <= sy < SCREEN_H:
            pygame.draw.circle(surface, self.color, (sx, sy), size)


class Explosion:
    def __init__(self, x, y, frames):
        self.x, self.y = x, y
        self.frames = frames
        self.frame = 0
        self.timer = 0

    def update(self):
        self.timer += 1
        if self.timer % 4 == 0:
            self.frame += 1
        return self.frame < len(self.frames)

    def draw(self, surface, scroll_x):
        if self.frame < len(self.frames):
            f = self.frames[self.frame]
            sx = int(self.x - scroll_x - f.get_width() // 2)
            sy = int(self.y - f.get_height() // 2)
            surface.blit(f, (sx, sy))


# ─── MAIN GAME ────────────────────────────────────────────────────────────────
def main():
    # Load sprites
    player_sprites = create_player_sprites()
    enemy_sprites = create_enemy_soldier_sprites()
    turret_sprite = create_turret_sprite()
    flying_sprite = create_flying_enemy_sprite()
    boss_sprite = create_boss_sprite()
    powerup_sprites = create_powerup_sprites()
    bullet_img = create_bullet_sprite()
    enemy_bullet_img = create_enemy_bullet_sprite()
    explosion_frames = create_explosion_frames()
    bg_layers = create_parallax_bg()

    # HUD font
    font_big = pygame.font.Font(None, 48)
    font_med = pygame.font.Font(None, 36)
    font_small = pygame.font.Font(None, 24)

    # Game state
    game_state = 'title'
    high_score = 0

    def reset_game():
        nonlocal solid_platforms, oneway_platforms, enemies, powerups, boss, level_w
        nonlocal px, py, pvx, pvy, on_ground, facing, prone, p_anim, p_anim_timer
        nonlocal lives, score, weapon, shoot_cooldown, invincible, inv_timer
        nonlocal scroll_x, bullets, enemy_bullets, particles, explosions
        nonlocal boss_active, game_timer, screen_shake, shake_timer, aim_dir, drop_through

        solid_platforms, oneway_platforms, enemies, powerups, boss, level_w = create_level()

        px, py = 100.0, float(SCREEN_H - TILE - 48)
        pvx, pvy = 0.0, 0.0
        on_ground = False
        facing = 'right'
        prone = False
        p_anim = 0
        p_anim_timer = 0
        aim_dir = 'forward'  # forward, up, diag_up, down, diag_down
        drop_through = False

        lives = 3
        score = 0
        weapon = 'normal'  # normal, spread, rapid
        shoot_cooldown = 0
        invincible = False
        inv_timer = 0

        scroll_x = 0.0
        bullets = []
        enemy_bullets = []
        particles = []
        explosions = []
        boss_active = False
        game_timer = 0
        screen_shake = 0
        shake_timer = 0

    # Initialize
    solid_platforms = []
    oneway_platforms = []
    enemies = []
    powerups = []
    boss = {}
    level_w = 0
    px = py = pvx = pvy = 0.0
    on_ground = False
    facing = 'right'
    prone = False
    p_anim = p_anim_timer = 0
    aim_dir = 'forward'
    drop_through = False
    lives = score = 0
    weapon = 'normal'
    shoot_cooldown = inv_timer = 0
    invincible = False
    scroll_x = 0.0
    bullets = []
    enemy_bullets = []
    particles = []
    explosions = []
    boss_active = False
    game_timer = shake_timer = screen_shake = 0

    reset_game()

    running = True
    while running:
        dt = clock.tick(FPS)
        game_timer += 1

        # ── EVENTS ──
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if game_state == 'playing':
                        game_state = 'title'
                    else:
                        running = False
                if game_state == 'title':
                    if event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                        reset_game()
                        game_state = 'playing'
                elif game_state == 'gameover':
                    if event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                        game_state = 'title'
                elif game_state == 'win':
                    if event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                        game_state = 'title'

        keys = pygame.key.get_pressed()

        if game_state == 'playing':
            # ── PLAYER INPUT ──
            pvx = 0
            moving = False
            aim_up = keys[pygame.K_UP] or keys[pygame.K_w]
            aim_down = keys[pygame.K_DOWN] or keys[pygame.K_s]
            aim_left = keys[pygame.K_LEFT] or keys[pygame.K_a]
            aim_right = keys[pygame.K_RIGHT] or keys[pygame.K_d]

            if not prone:
                if aim_left:
                    pvx = -PLAYER_SPEED
                    facing = 'left'
                    moving = True
                if aim_right:
                    pvx = PLAYER_SPEED
                    facing = 'right'
                    moving = True

            # Determine aim direction
            if aim_up and (aim_left or aim_right):
                aim_dir = 'diag_up'
            elif aim_up and not moving:
                aim_dir = 'up'
            elif aim_down and (aim_left or aim_right) and not on_ground:
                aim_dir = 'diag_down'
            elif aim_down and not on_ground and not moving:
                aim_dir = 'down'
            else:
                aim_dir = 'forward'

            # Prone
            if aim_down and on_ground and not aim_left and not aim_right:
                prone = True
            elif aim_down and on_ground:
                # Drop through one-way platforms if pressing down
                drop_through = True
                prone = False
            else:
                prone = False
                drop_through = False

            # Jump - SPACE, UP arrow, or W key
            if (keys[pygame.K_SPACE] or keys[pygame.K_UP] or keys[pygame.K_w]) and on_ground and not prone:
                pvy = JUMP_FORCE
                on_ground = False
                play_sound(snd_jump)

            # Shoot
            if keys[pygame.K_z] or keys[pygame.K_j] or keys[pygame.K_LCTRL]:
                if shoot_cooldown <= 0:
                    # Calculate bullet direction based on aim
                    if aim_dir == 'up':
                        bdx_base, bdy_base = 0, -BULLET_SPEED
                    elif aim_dir == 'diag_up':
                        diag = BULLET_SPEED * 0.707
                        bdx_base = diag if facing == 'right' else -diag
                        bdy_base = -diag
                    elif aim_dir == 'down':
                        bdx_base, bdy_base = 0, BULLET_SPEED
                    elif aim_dir == 'diag_down':
                        diag = BULLET_SPEED * 0.707
                        bdx_base = diag if facing == 'right' else -diag
                        bdy_base = diag
                    else:  # forward
                        bdx_base = BULLET_SPEED if facing == 'right' else -BULLET_SPEED
                        bdy_base = 0

                    # Bullet spawn position
                    if aim_dir == 'up':
                        bx = px + 14
                        by = py - 4
                    elif aim_dir in ('diag_up', 'diag_down'):
                        bx = px + (28 if facing == 'right' else -4)
                        by = py + (4 if 'up' in aim_dir else 32)
                    elif aim_dir == 'down':
                        bx = px + 14
                        by = py + 44
                    else:
                        bx = px + (28 if facing == 'right' else -8)
                        by = py + (8 if prone else 16)

                    if weapon == 'normal':
                        shoot_cooldown = 12
                        bullets.append({'x': bx, 'y': by, 'dx': bdx_base, 'dy': bdy_base, 'damage': 1})
                        play_sound(snd_shoot)
                    elif weapon == 'spread':
                        shoot_cooldown = 18
                        base_angle = math.atan2(bdy_base, bdx_base)
                        for offset in [-0.3, -0.15, 0, 0.15, 0.3]:
                            a = base_angle + offset
                            bullets.append({'x': bx, 'y': by,
                                'dx': BULLET_SPEED * math.cos(a),
                                'dy': BULLET_SPEED * math.sin(a), 'damage': 1})
                        play_sound(snd_spread)
                    elif weapon == 'rapid':
                        shoot_cooldown = 5
                        bullets.append({'x': bx, 'y': by,
                            'dx': bdx_base * 1.3, 'dy': bdy_base * 1.3, 'damage': 1})
                        play_sound(snd_shoot)

            shoot_cooldown = max(0, shoot_cooldown - 1)

            # ── ANIMATION ──
            if moving and on_ground and not prone:
                p_anim_timer += 1
                if p_anim_timer >= 6:
                    p_anim_timer = 0
                    p_anim = (p_anim + 1) % 4
            elif not moving:
                p_anim = 0
                p_anim_timer = 0

            # ── PHYSICS ──
            pvy += GRAVITY
            if pvy > MAX_FALL:
                pvy = MAX_FALL

            prev_bottom = py + (12 if prone else 48)

            # Horizontal movement - only solid platforms block horizontally
            px += pvx
            player_h = 12 if prone else 48
            player_w = 48 if prone else 32
            player_rect = pygame.Rect(px + 4, py + 4, player_w - 8, player_h - 8)

            for plat in solid_platforms:
                if player_rect.colliderect(plat):
                    if pvx > 0:
                        px = plat.left - player_w + 4
                    elif pvx < 0:
                        px = plat.right - 4

            # Vertical movement
            py += pvy
            player_rect = pygame.Rect(px + 4, py + 4, player_w - 8, player_h - 8)
            on_ground = False

            # Solid platforms - full collision
            for plat in solid_platforms:
                if player_rect.colliderect(plat):
                    if pvy > 0:
                        py = plat.top - player_h
                        pvy = 0
                        on_ground = True
                    elif pvy < 0:
                        py = plat.bottom - 4
                        pvy = 0

            # One-way platforms - only land on top when falling down
            if not drop_through:
                for plat in oneway_platforms:
                    player_rect = pygame.Rect(px + 4, py + 4, player_w - 8, player_h - 8)
                    if player_rect.colliderect(plat):
                        # Only collide if: falling down AND feet were above platform top before move
                        if pvy >= 0 and prev_bottom <= plat.top + 4:
                            py = plat.top - player_h
                            pvy = 0
                            on_ground = True

            # Clamp position
            px = max(scroll_x, min(px, level_w - player_w))

            # Fall death
            if py > SCREEN_H + 100:
                lives -= 1
                play_sound(snd_player_hit)
                if lives <= 0:
                    high_score = max(high_score, score)
                    game_state = 'gameover'
                else:
                    px = scroll_x + 100
                    py = SCREEN_H - TILE - 48
                    pvy = 0
                    weapon = 'normal'
                    invincible = True
                    inv_timer = 120

            # ── SCROLLING ──
            target_scroll = px - SCROLL_THRESHOLD
            if target_scroll > scroll_x:
                scroll_x += (target_scroll - scroll_x) * 0.1
            scroll_x = max(0, min(scroll_x, level_w - SCREEN_W))

            # ── BULLETS UPDATE ──
            new_bullets = []
            for b in bullets:
                b['x'] += b['dx']
                b['y'] += b['dy']
                bx_screen = b['x'] - scroll_x
                if -20 < bx_screen < SCREEN_W + 20 and -20 < b['y'] < SCREEN_H + 20:
                    # Check platform collision
                    hit_wall = False
                    for plat in solid_platforms:
                        if plat.collidepoint(b['x'], b['y']):
                            hit_wall = True
                            # Spark particles
                            for _ in range(3):
                                particles.append(Particle(b['x'], b['y'],
                                    random.uniform(-2, 2), random.uniform(-3, 0),
                                    YELLOW, random.randint(5, 10)))
                            break
                    if not hit_wall:
                        new_bullets.append(b)
                # else bullet is off screen, remove it
            bullets = new_bullets

            # ── ENEMY UPDATE ──
            for enemy in enemies:
                if not enemy['alive']:
                    continue
                ex_screen = enemy['x'] - scroll_x

                # Only update enemies near screen
                if ex_screen < -200 or ex_screen > SCREEN_W + 200:
                    continue

                if enemy['type'] == 'soldier':
                    # Patrol
                    enemy['x'] += enemy['dir'] * 1.2
                    if enemy['x'] <= enemy['patrol_start'] or enemy['x'] >= enemy['patrol_end']:
                        enemy['dir'] *= -1

                    # Shoot at player
                    enemy['shoot_timer'] -= 1
                    if enemy['shoot_timer'] <= 0:
                        enemy['shoot_timer'] = random.randint(60, 120)
                        dx = px - enemy['x']
                        dy = py - enemy['y']
                        dist = max(1, math.sqrt(dx * dx + dy * dy))
                        enemy_bullets.append({
                            'x': enemy['x'] + 14, 'y': enemy['y'] + 14,
                            'dx': (dx / dist) * ENEMY_BULLET_SPEED,
                            'dy': (dy / dist) * ENEMY_BULLET_SPEED
                        })

                elif enemy['type'] == 'turret':
                    enemy['shoot_timer'] -= 1
                    if enemy['shoot_timer'] <= 0:
                        enemy['shoot_timer'] = random.randint(40, 80)
                        dx = px - enemy['x']
                        dy = py - enemy['y']
                        dist = max(1, math.sqrt(dx * dx + dy * dy))
                        for spread in [-0.1, 0, 0.1]:
                            angle = math.atan2(dy, dx) + spread
                            enemy_bullets.append({
                                'x': enemy['x'] + 38, 'y': enemy['y'] + 24,
                                'dx': math.cos(angle) * ENEMY_BULLET_SPEED * 1.2,
                                'dy': math.sin(angle) * ENEMY_BULLET_SPEED * 1.2
                            })

                elif enemy['type'] == 'flying':
                    enemy['bob_offset'] += 0.04
                    enemy['y'] += math.sin(enemy['bob_offset']) * 1.5
                    # Move toward player slowly
                    if abs(ex_screen) < SCREEN_W:
                        if enemy['x'] > px + 100:
                            enemy['x'] -= 0.8
                        elif enemy['x'] < px - 100:
                            enemy['x'] += 0.8

                    enemy['shoot_timer'] -= 1
                    if enemy['shoot_timer'] <= 0:
                        enemy['shoot_timer'] = random.randint(50, 100)
                        enemy_bullets.append({
                            'x': enemy['x'] + 16, 'y': enemy['y'] + 20,
                            'dx': 0, 'dy': ENEMY_BULLET_SPEED
                        })

                # Bullet collision with enemy
                for b in bullets[:]:
                    if enemy['type'] == 'soldier':
                        erect = pygame.Rect(enemy['x'], enemy['y'], 28, 44)
                    elif enemy['type'] == 'turret':
                        erect = pygame.Rect(enemy['x'], enemy['y'], 40, 36)
                    else:
                        erect = pygame.Rect(enemy['x'], enemy['y'], 32, 24)

                    if erect.collidepoint(b['x'], b['y']):
                        enemy['hp'] -= b['damage']
                        if b in bullets:
                            bullets.remove(b)
                        # Hit particles
                        for _ in range(5):
                            particles.append(Particle(b['x'], b['y'],
                                random.uniform(-3, 3), random.uniform(-3, 1),
                                (255, random.randint(100, 200), 50), random.randint(8, 15)))
                        if enemy['hp'] <= 0:
                            enemy['alive'] = False
                            score += {'soldier': 100, 'turret': 200, 'flying': 150}[enemy['type']]
                            explosions.append(Explosion(enemy['x'] + 16, enemy['y'] + 16, explosion_frames))
                            play_sound(snd_enemy_die)
                            # Death particles
                            for _ in range(12):
                                particles.append(Particle(enemy['x'] + 16, enemy['y'] + 16,
                                    random.uniform(-4, 4), random.uniform(-5, 1),
                                    random.choice([RED, ORANGE, YELLOW]),
                                    random.randint(15, 30)))
                        break

            # ── ENEMY BULLETS UPDATE ──
            new_ebullets = []
            for eb in enemy_bullets:
                eb['x'] += eb['dx']
                eb['y'] += eb['dy']
                ebx_screen = eb['x'] - scroll_x
                if -10 < ebx_screen < SCREEN_W + 10 and -10 < eb['y'] < SCREEN_H + 10:
                    # Player collision
                    if not invincible:
                        prect = pygame.Rect(px + 6, py + 6, (36 if prone else 20), (6 if prone else 36))
                        if prect.collidepoint(eb['x'], eb['y']):
                            lives -= 1
                            play_sound(snd_player_hit)
                            screen_shake = 8
                            shake_timer = 15
                            invincible = True
                            inv_timer = 90
                            weapon = 'normal'
                            if lives <= 0:
                                high_score = max(high_score, score)
                                explosions.append(Explosion(px + 16, py + 24, explosion_frames))
                                game_state = 'gameover'
                            continue
                    new_ebullets.append(eb)
            enemy_bullets = new_ebullets

            # ── PLAYER vs ENEMY collision ──
            if not invincible:
                prect = pygame.Rect(px + 6, py + 6, (36 if prone else 20), (6 if prone else 36))
                for enemy in enemies:
                    if not enemy['alive']:
                        continue
                    if enemy['type'] == 'soldier':
                        erect = pygame.Rect(enemy['x'], enemy['y'], 28, 44)
                    elif enemy['type'] == 'turret':
                        erect = pygame.Rect(enemy['x'], enemy['y'], 40, 36)
                    else:
                        erect = pygame.Rect(enemy['x'], enemy['y'], 32, 24)
                    if prect.colliderect(erect):
                        lives -= 1
                        play_sound(snd_player_hit)
                        screen_shake = 8
                        shake_timer = 15
                        invincible = True
                        inv_timer = 90
                        weapon = 'normal'
                        if lives <= 0:
                            high_score = max(high_score, score)
                            game_state = 'gameover'
                        break

            # ── POWERUPS ──
            prect = pygame.Rect(px, py, 32, 48)
            for pu in powerups:
                if pu['collected']:
                    continue
                pu['bob'] += 0.05
                purect = pygame.Rect(pu['x'], pu['y'] + math.sin(pu['bob']) * 4, 20, 20)
                if prect.colliderect(purect):
                    pu['collected'] = True
                    play_sound(snd_powerup)
                    if pu['type'] == 'spread':
                        weapon = 'spread'
                    elif pu['type'] == 'rapid':
                        weapon = 'rapid'
                    elif pu['type'] == 'life':
                        lives = min(lives + 1, 9)
                    score += 500
                    # Collect particles
                    for _ in range(10):
                        particles.append(Particle(pu['x'] + 10, pu['y'] + 10,
                            random.uniform(-3, 3), random.uniform(-4, 0),
                            random.choice([WHITE, YELLOW, (100, 200, 255)]),
                            random.randint(10, 20)))

            # ── BOSS ──
            if px > 180 * TILE and boss['alive']:
                boss_active = True

            if boss_active and boss['alive']:
                boss['timer'] += 1
                boss['flash'] = max(0, boss['flash'] - 1)

                # Boss attacks
                if boss['timer'] % 60 == 0:
                    # Shoot spread
                    for angle_deg in range(-30, 31, 15):
                        angle = math.radians(180 + angle_deg)
                        enemy_bullets.append({
                            'x': boss['x'], 'y': boss['y'] + 60,
                            'dx': math.cos(angle) * ENEMY_BULLET_SPEED * 1.5,
                            'dy': math.sin(angle) * ENEMY_BULLET_SPEED * 1.5
                        })

                if boss['timer'] % 120 == 60:
                    # Homing shot
                    dx = px - boss['x']
                    dy = py - boss['y']
                    dist = max(1, math.sqrt(dx * dx + dy * dy))
                    enemy_bullets.append({
                        'x': boss['x'], 'y': boss['y'] + 80,
                        'dx': (dx / dist) * ENEMY_BULLET_SPEED * 2,
                        'dy': (dy / dist) * ENEMY_BULLET_SPEED * 2
                    })

                # Boss takes damage
                boss_rect = pygame.Rect(boss['x'], boss['y'], 96, 96)
                for b in bullets[:]:
                    if boss_rect.collidepoint(b['x'], b['y']):
                        boss['hp'] -= b['damage']
                        boss['flash'] = 4
                        if b in bullets:
                            bullets.remove(b)
                        play_sound(snd_boss_hit)
                        for _ in range(3):
                            particles.append(Particle(b['x'], b['y'],
                                random.uniform(-2, 2), random.uniform(-3, 0),
                                random.choice([YELLOW, ORANGE, WHITE]),
                                random.randint(5, 12)))
                        if boss['hp'] <= 0:
                            boss['alive'] = False
                            score += 5000
                            play_sound(snd_explosion)
                            screen_shake = 15
                            shake_timer = 30
                            for _ in range(8):
                                explosions.append(Explosion(
                                    boss['x'] + random.randint(0, 80),
                                    boss['y'] + random.randint(0, 80),
                                    explosion_frames))
                            for _ in range(40):
                                particles.append(Particle(
                                    boss['x'] + 48, boss['y'] + 48,
                                    random.uniform(-6, 6), random.uniform(-8, 2),
                                    random.choice([RED, ORANGE, YELLOW, WHITE]),
                                    random.randint(20, 50)))
                            high_score = max(high_score, score)
                            game_state = 'win'

            # ── INVINCIBILITY ──
            if invincible:
                inv_timer -= 1
                if inv_timer <= 0:
                    invincible = False

            # ── PARTICLES & EXPLOSIONS ──
            particles = [p for p in particles if p.update()]
            explosions = [e for e in explosions if e.update()]

            # Screen shake
            if shake_timer > 0:
                shake_timer -= 1
            else:
                screen_shake = 0

        # ─── RENDERING ────────────────────────────────────────────────────────
        shake_x = random.randint(-screen_shake, screen_shake) if screen_shake else 0
        shake_y = random.randint(-screen_shake, screen_shake) if screen_shake else 0

        # Background layers
        for name, layer, speed in bg_layers:
            if name == 'sky':
                screen.blit(layer, (shake_x, shake_y))
            else:
                screen.blit(layer, (-scroll_x * speed + shake_x, shake_y))

        if game_state == 'title':
            # Title screen
            # Logo
            title_text = font_big.render("CONTRA FORCE", True, RED)
            title_shadow = font_big.render("CONTRA FORCE", True, DARK_RED)
            screen.blit(title_shadow, (SCREEN_W // 2 - title_text.get_width() // 2 + 2, 152))
            screen.blit(title_text, (SCREEN_W // 2 - title_text.get_width() // 2, 150))

            # Subtitle
            sub = font_med.render("SIDE-SCROLLING SHOOTER", True, YELLOW)
            screen.blit(sub, (SCREEN_W // 2 - sub.get_width() // 2, 210))

            # Controls
            controls = [
                "ARROW KEYS / WASD - Move & Aim Direction",
                "SPACE / UP / W - Jump",
                "DOWN (still) - Prone / DOWN (moving) - Drop through",
                "UP / Diagonal - Aim Up / Diagonal",
                "Z / J / CTRL - Shoot",
                "ESC - Quit",
                "",
                "PRESS ENTER TO START"
            ]
            for i, line in enumerate(controls):
                color = WHITE if line else BLACK
                if "PRESS" in line:
                    # Flashing
                    if (game_timer // 30) % 2 == 0:
                        color = YELLOW
                    else:
                        color = WHITE
                t = font_small.render(line, True, color)
                screen.blit(t, (SCREEN_W // 2 - t.get_width() // 2, 300 + i * 30))

            if high_score > 0:
                hs = font_small.render(f"HIGH SCORE: {high_score}", True, YELLOW)
                screen.blit(hs, (SCREEN_W // 2 - hs.get_width() // 2, 520))

        elif game_state in ('playing', 'gameover', 'win'):
            # Draw platforms
            for plat in solid_platforms:
                draw_tile(screen, plat, scroll_x - shake_x, is_oneway=False)
            for plat in oneway_platforms:
                draw_tile(screen, plat, scroll_x - shake_x, is_oneway=True)
                draw_tile(screen, plat, scroll_x - shake_x)

            # Draw powerups
            for pu in powerups:
                if pu['collected']:
                    continue
                pux = pu['x'] - scroll_x + shake_x
                puy = pu['y'] + math.sin(pu['bob']) * 4 + shake_y
                if -20 < pux < SCREEN_W + 20:
                    screen.blit(powerup_sprites[pu['type']], (pux, puy))

            # Draw enemies
            for enemy in enemies:
                if not enemy['alive']:
                    continue
                ex = enemy['x'] - scroll_x + shake_x
                ey = enemy['y'] + shake_y
                if -50 < ex < SCREEN_W + 50:
                    if enemy['type'] == 'soldier':
                        f = 'left' if enemy['dir'] < 0 else 'right'
                        screen.blit(enemy_sprites[f'soldier_{f}'], (ex, ey))
                    elif enemy['type'] == 'turret':
                        screen.blit(turret_sprite, (ex, ey))
                    elif enemy['type'] == 'flying':
                        screen.blit(flying_sprite, (ex, ey))

            # Draw boss
            if boss_active and boss['alive']:
                bx = boss['x'] - scroll_x + shake_x
                by = boss['y'] + shake_y
                if boss['flash'] > 0 and boss['flash'] % 2 == 0:
                    flash_surf = boss_sprite.copy()
                    flash_surf.fill((255, 255, 255, 128), special_flags=pygame.BLEND_RGBA_ADD)
                    screen.blit(flash_surf, (bx, by))
                else:
                    screen.blit(boss_sprite, (bx, by))
                # Boss HP bar
                bar_w = 200
                bar_h = 12
                bar_x = SCREEN_W // 2 - bar_w // 2
                bar_y = 50
                pygame.draw.rect(screen, DARK_GRAY, (bar_x - 2, bar_y - 2, bar_w + 4, bar_h + 4))
                pygame.draw.rect(screen, DARK_RED, (bar_x, bar_y, bar_w, bar_h))
                hp_w = int(bar_w * boss['hp'] / boss['max_hp'])
                pygame.draw.rect(screen, RED, (bar_x, bar_y, hp_w, bar_h))
                boss_label = font_small.render("BOSS", True, WHITE)
                screen.blit(boss_label, (bar_x + bar_w // 2 - boss_label.get_width() // 2, bar_y - 18))

            # Draw player
            if game_state == 'playing':
                if not invincible or (inv_timer // 3) % 2 == 0:
                    sp_x = px - scroll_x + shake_x
                    sp_y = py + shake_y
                    if prone:
                        sprite = player_sprites[f'prone_{facing}']
                    elif not on_ground:
                        sprite = player_sprites[f'jump_{facing}']
                    elif pvx != 0:
                        sprite = player_sprites[f'run_{facing}_{p_anim}']
                    else:
                        sprite = player_sprites[f'idle_{facing}']
                    screen.blit(sprite, (sp_x, sp_y))

            # Draw bullets
            for b in bullets:
                bx = b['x'] - scroll_x + shake_x
                by = b['y'] + shake_y
                if 0 < bx < SCREEN_W:
                    img = bullet_img if b['dx'] >= 0 else pygame.transform.flip(bullet_img, True, False)
                    screen.blit(img, (bx, by))

            for eb in enemy_bullets:
                ebx = eb['x'] - scroll_x + shake_x
                eby = eb['y'] + shake_y
                if 0 < ebx < SCREEN_W and 0 < eby < SCREEN_H:
                    screen.blit(enemy_bullet_img, (ebx, eby))

            # Draw particles & explosions
            for p in particles:
                p.draw(screen, scroll_x - shake_x)
            for e in explosions:
                e.draw(screen, scroll_x - shake_x)

            # ── HUD ──
            # Score
            score_text = font_small.render(f"SCORE: {score}", True, WHITE)
            screen.blit(score_text, (10, 10))

            # Lives
            lives_text = font_small.render(f"LIVES: {lives}", True, WHITE)
            screen.blit(lives_text, (10, 32))

            # Weapon
            weapon_colors = {'normal': WHITE, 'spread': RED, 'rapid': (100, 150, 255)}
            weapon_text = font_small.render(f"WEAPON: {weapon.upper()}", True, weapon_colors[weapon])
            screen.blit(weapon_text, (SCREEN_W - weapon_text.get_width() - 10, 10))

            # Aim direction indicator
            aim_labels = {'forward': '→' if facing == 'right' else '←',
                          'up': '↑', 'diag_up': '↗' if facing == 'right' else '↖',
                          'down': '↓', 'diag_down': '↘' if facing == 'right' else '↙'}
            aim_text = font_small.render(f"AIM: {aim_labels.get(aim_dir, '→')}", True, YELLOW)
            screen.blit(aim_text, (SCREEN_W - aim_text.get_width() - 10, 32))

            # Game over overlay
            if game_state == 'gameover':
                overlay = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
                overlay.fill((0, 0, 0, 150))
                screen.blit(overlay, (0, 0))
                go_text = font_big.render("GAME OVER", True, RED)
                screen.blit(go_text, (SCREEN_W // 2 - go_text.get_width() // 2, SCREEN_H // 2 - 40))
                fs = font_med.render(f"Final Score: {score}", True, WHITE)
                screen.blit(fs, (SCREEN_W // 2 - fs.get_width() // 2, SCREEN_H // 2 + 20))
                cont = font_small.render("Press ENTER to continue", True, YELLOW if (game_timer // 30) % 2 == 0 else WHITE)
                screen.blit(cont, (SCREEN_W // 2 - cont.get_width() // 2, SCREEN_H // 2 + 70))

            # Win overlay
            if game_state == 'win':
                overlay = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
                overlay.fill((0, 0, 0, 150))
                screen.blit(overlay, (0, 0))
                win_text = font_big.render("MISSION COMPLETE!", True, YELLOW)
                screen.blit(win_text, (SCREEN_W // 2 - win_text.get_width() // 2, SCREEN_H // 2 - 40))
                fs = font_med.render(f"Final Score: {score}", True, WHITE)
                screen.blit(fs, (SCREEN_W // 2 - fs.get_width() // 2, SCREEN_H // 2 + 20))
                cont = font_small.render("Press ENTER to continue", True, YELLOW if (game_timer // 30) % 2 == 0 else WHITE)
                screen.blit(cont, (SCREEN_W // 2 - cont.get_width() // 2, SCREEN_H // 2 + 70))

        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == '__main__':
    main()
