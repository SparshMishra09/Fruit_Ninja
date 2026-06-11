import cv2
import mediapipe as mp
import numpy as np
import math
import random
import time
import pygame

# ═══════════════════════════════════════════════════════════════════════════════
# FRUIT NINJA — Hand Tracking Edition
# Single file with pre-computed sprites, game-accurate fruits, improved UI
# ═══════════════════════════════════════════════════════════════════════════════

WIDTH = 1280
HEIGHT = 720
GRAVITY = 0.15
SPAWN_Y = -50
SLASH_MAX_POINTS = 25

# ─── FRUIT DATA (Game-Accurate BGR Colors) ─────────────────────────────────

FRUIT_TYPES = {
    "watermelon":   {"radius": 38, "weight": 8,  "points": 1},
    "strawberry":   {"radius": 22, "weight": 12, "points": 1},
    "orange":       {"radius": 30, "weight": 10, "points": 1},
    "apple":        {"radius": 28, "weight": 10, "points": 1},
    "banana":       {"radius": 26, "weight": 10, "points": 1},
    "coconut":      {"radius": 34, "weight": 6,  "points": 1},
    "pineapple":    {"radius": 36, "weight": 5,  "points": 1},
    "pomegranate":  {"radius": 30, "weight": 4,  "points": 1},
    "dragonfruit":  {"radius": 26, "weight": 3,  "points": 5},
    "green_apple":  {"radius": 28, "weight": 10, "points": 1},
    "mango":        {"radius": 30, "weight": 8,  "points": 1},
    "kiwi":         {"radius": 22, "weight": 8,  "points": 1},
    "lemon":        {"radius": 24, "weight": 8,  "points": 1},
    "lime":         {"radius": 23, "weight": 8,  "points": 1},
    "plum":         {"radius": 26, "weight": 8,  "points": 1},
    "pear":         {"radius": 28, "weight": 8,  "points": 1},
    "passion_fruit":{"radius": 24, "weight": 7,  "points": 1},
    "peach":        {"radius": 28, "weight": 8,  "points": 1},
    "starfruit":    {"radius": 24, "weight": 2,  "points": 10},
}

FRUIT_NAMES = list(FRUIT_TYPES.keys())
FRUIT_WEIGHTS = [FRUIT_TYPES[n]["weight"] for n in FRUIT_NAMES]

# ─── SPRITE CACHE ───────────────────────────────────────────────────────────


class SpriteCache:
    """Pre-computes all fruit sprites at startup for fast rendering."""

    def __init__(self):
        self.fruits = {}
        self.bomb = None
        self.wood_bg = None
        self._generate_all()

    def _generate_all(self):
        print("[INFO] Pre-computing sprites...")
        self.wood_bg = self._make_wooden_background()

        makers = {
            "watermelon":   self._make_watermelon,
            "strawberry":   self._make_strawberry,
            "orange":       self._make_orange,
            "apple":        self._make_apple,
            "banana":       self._make_banana,
            "coconut":      self._make_coconut,
            "pineapple":    self._make_pineapple,
            "pomegranate":  self._make_pomegranate,
            "dragonfruit":  self._make_dragonfruit,
            "green_apple":  self._make_green_apple,
            "mango":        self._make_mango,
            "kiwi":         self._make_kiwi,
            "lemon":        self._make_lemon,
            "lime":         self._make_lime,
            "plum":         self._make_plum,
            "pear":         self._make_pear,
            "passion_fruit":self._make_passion_fruit,
            "peach":        self._make_peach,
            "starfruit":    self._make_starfruit,
        }
        for name, func in makers.items():
            r = FRUIT_TYPES[name]["radius"]
            self.fruits[name] = func(r)

        self.bomb = self._make_bomb(28)
        print("[INFO] Sprites ready!")

    def _grad_circle(self, img, cx, cy, r, outer, inner):
        for i in range(r, 0, -1):
            t = i / r
            c = tuple(int(outer[j] * t + inner[j] * (1 - t)) for j in range(3))
            cv2.circle(img, (cx, cy), i, c, -1, cv2.LINE_AA)

    def _highlight(self, img, cx, cy, r):
        hx, hy = cx - r // 3, cy - r // 3
        cv2.circle(img, (hx, hy), max(2, r // 5), (255, 255, 255), -1, cv2.LINE_AA)

    def _make_sprite(self, r, func):
        size = r * 2 + 8
        sprite = np.zeros((size, size, 3), dtype=np.uint8)
        func(sprite, size // 2, size // 2, r)
        return sprite

    # ── WATERMELON ──────────────────────────────────────────────
    def _make_watermelon(self, r):
        def draw(s, cx, cy, r):
            cv2.circle(s, (cx, cy), r, (34, 111, 52), -1, cv2.LINE_AA)
            for a in range(0, 360, 60):
                rad = math.radians(a)
                x1 = cx + int(r * 0.3 * math.cos(rad))
                y1 = cy + int(r * 0.3 * math.sin(rad))
                x2 = cx + int(r * 0.9 * math.cos(rad))
                y2 = cy + int(r * 0.9 * math.sin(rad))
                cv2.line(s, (x1, y1), (x2, y2), (25, 85, 38), 3, cv2.LINE_AA)
            cv2.circle(s, (cx, cy), r - 4, (200, 220, 200), -1, cv2.LINE_AA)
            cv2.circle(s, (cx, cy), r - 8, (53, 80, 220), -1, cv2.LINE_AA)
            for i in range(8):
                a = i * math.pi * 2 / 8
                sx = cx + int((r - 14) * 0.5 * math.cos(a))
                sy = cy + int((r - 14) * 0.5 * math.sin(a))
                cv2.ellipse(s, (sx, sy), (3, 2), int(math.degrees(a)), 0, 360, (20, 20, 30), -1, cv2.LINE_AA)
            self._highlight(s, cx, cy, r)
        return self._make_sprite(r, draw)

    # ── STRAWBERRY ──────────────────────────────────────────────
    def _make_strawberry(self, r):
        def draw(s, cx, cy, r):
            cv2.ellipse(s, (cx, cy), (r - 2, r + 4), 0, 0, 360, (60, 50, 200), -1, cv2.LINE_AA)
            cv2.ellipse(s, (cx, cy + r // 3), (r - 4, r // 2), 0, 0, 360, (40, 30, 160), -1, cv2.LINE_AA)
            random.seed(42)
            for _ in range(6):
                sx = cx + random.randint(-r // 2, r // 2)
                sy = cy + random.randint(-r // 2, r // 2)
                cv2.circle(s, (sx, sy), 2, (80, 200, 240), -1, cv2.LINE_AA)
            for a in [-30, 0, 30]:
                rad = math.radians(a - 90)
                lx = cx + int(8 * math.cos(rad))
                ly = cy - r + int(8 * math.sin(rad))
                cv2.ellipse(s, (lx, ly), (4, 8), a, 0, 360, (70, 170, 50), -1, cv2.LINE_AA)
            cv2.line(s, (cx, cy - r - 2), (cx, cy - r - 10), (50, 120, 40), 2, cv2.LINE_AA)
            self._highlight(s, cx, cy, r)
        return self._make_sprite(r, draw)

    # ── ORANGE ──────────────────────────────────────────────────
    def _make_orange(self, r):
        def draw(s, cx, cy, r):
            self._grad_circle(s, cx, cy, r, (0, 140, 240), (20, 180, 255))
            random.seed(77)
            for _ in range(12):
                a = random.uniform(0, 2 * math.pi)
                d = random.uniform(0.2, 0.8) * r
                dx, dy = cx + int(d * math.cos(a)), cy + int(d * math.sin(a))
                cv2.circle(s, (dx, dy), 1, (0, 120, 210), -1)
            cv2.circle(s, (cx, cy + r - 5), 3, (0, 130, 220), -1, cv2.LINE_AA)
            cv2.line(s, (cx, cy - r), (cx, cy - r - 8), (40, 100, 60), 2, cv2.LINE_AA)
            self._highlight(s, cx, cy, r)
        return self._make_sprite(r, draw)

    # ── APPLE ───────────────────────────────────────────────────
    def _make_apple(self, r):
        def draw(s, cx, cy, r):
            self._grad_circle(s, cx, cy, r, (50, 40, 190), (80, 80, 230))
            cv2.line(s, (cx, cy - r), (cx + 2, cy - r - 10), (40, 80, 100), 2, cv2.LINE_AA)
            cv2.ellipse(s, (cx + 4, cy - r - 5), (6, 4), 30, 0, 360, (70, 180, 60), -1, cv2.LINE_AA)
            self._highlight(s, cx, cy, r)
        return self._make_sprite(r, draw)

    # ── BANANA ──────────────────────────────────────────────────
    def _make_banana(self, r):
        def draw(s, cx, cy, r):
            pts = []
            for t in np.linspace(-0.8, 0.8, 20):
                bx = cx + int(r * 1.5 * t)
                by = cy - int(r * 0.5 * math.sin(t * math.pi * 0.8))
                pts.append([bx, by])
            pts = np.array(pts, np.int32).reshape((-1, 1, 2))
            cv2.fillPoly(s, [pts], (30, 200, 230), cv2.LINE_AA)
            cv2.polylines(s, [pts], False, (100, 240, 255), 2, cv2.LINE_AA)
            cv2.circle(s, tuple(pts[0][0]), 4, (40, 130, 160), -1)
            cv2.circle(s, tuple(pts[-1][0]), 4, (40, 130, 160), -1)
        return self._make_sprite(r, draw)

    # ── COCONUT ─────────────────────────────────────────────────
    def _make_coconut(self, r):
        def draw(s, cx, cy, r):
            self._grad_circle(s, cx, cy, r, (80, 120, 160), (190, 210, 235))
            for a in [-30, 30, 90]:
                rad = math.radians(a - 90)
                ex = cx + int(r * 0.4 * math.cos(rad))
                ey = cy + int(r * 0.4 * math.sin(rad))
                cv2.circle(s, (ex, ey), 4, (50, 70, 100), -1, cv2.LINE_AA)
            self._highlight(s, cx, cy, r)
        return self._make_sprite(r, draw)

    # ── PINEAPPLE ───────────────────────────────────────────────
    def _make_pineapple(self, r):
        def draw(s, cx, cy, r):
            cv2.ellipse(s, (cx, cy), (r, r + 4), 0, 0, 360, (20, 150, 230), -1, cv2.LINE_AA)
            for i in range(-r + 6, r - 6, 8):
                cv2.line(s, (cx + i, cy - r + 6), (cx + i + 8, cy + r - 6), (15, 120, 200), 1, cv2.LINE_AA)
                cv2.line(s, (cx + i, cy + r - 6), (cx + i + 8, cy - r + 6), (15, 120, 200), 1, cv2.LINE_AA)
            for a in range(-60, 61, 20):
                rad = math.radians(a - 90)
                lx = cx + int(12 * math.cos(rad))
                ly = cy - r + int(12 * math.sin(rad))
                cv2.ellipse(s, (lx, ly - 8), (3, 12), a, 0, 360, (60, 160, 40), -1, cv2.LINE_AA)
            self._highlight(s, cx, cy, r)
        return self._make_sprite(r, draw)

    # ── POMEGRANATE ─────────────────────────────────────────────
    def _make_pomegranate(self, r):
        def draw(s, cx, cy, r):
            self._grad_circle(s, cx, cy, r, (55, 45, 170), (70, 70, 220))
            random.seed(33)
            for _ in range(10):
                a = random.uniform(0, math.pi * 2)
                d = random.uniform(0.2, 0.6) * r
                sx, sy = cx + int(d * math.cos(a)), cy + int(d * math.sin(a))
                cv2.circle(s, (sx, sy), 3, (30, 30, 200), -1, cv2.LINE_AA)
            for a in range(5):
                rad = math.radians(a * 72 - 90)
                px = cx + int(6 * math.cos(rad))
                py = cy - r + int(6 * math.sin(rad))
                cv2.ellipse(s, (px, py), (3, 8), a * 72 - 90, 0, 360, (40, 30, 20), -1, cv2.LINE_AA)
            self._highlight(s, cx, cy, r)
        return self._make_sprite(r, draw)

    # ── DRAGONFRUIT ─────────────────────────────────────────────
    def _make_dragonfruit(self, r):
        def draw(s, cx, cy, r):
            cv2.circle(s, (cx, cy), r, (140, 100, 220), -1, cv2.LINE_AA)
            for i in range(8):
                a = i * math.pi * 2 / 8
                for j in range(3):
                    sr = r - 3 - j * 3
                    sx = cx + int(sr * math.cos(a))
                    sy = cy + int(sr * math.sin(a))
                    cv2.ellipse(s, (sx, sy), (4, 3), int(math.degrees(a)), 0, 360, (80 + j * 15, 60, 150 - j * 20), -1, cv2.LINE_AA)
            cv2.circle(s, (cx, cy), r - 6, (200, 190, 230), -1, cv2.LINE_AA)
            random.seed(88)
            for _ in range(10):
                a = random.uniform(0, math.pi * 2)
                d = random.uniform(0.2, 0.7) * r
                sx, sy = cx + int(d * math.cos(a)), cy + int(d * math.sin(a))
                cv2.circle(s, (sx, sy), 2, (30, 30, 30), -1)
            self._highlight(s, cx, cy, r)
        return self._make_sprite(r, draw)

    # ── GREEN APPLE ─────────────────────────────────────────────
    def _make_green_apple(self, r):
        def draw(s, cx, cy, r):
            self._grad_circle(s, cx, cy, r, (60, 170, 80), (100, 220, 120))
            cv2.circle(s, (cx + r // 4, cy - r // 4), r // 4, (50, 50, 180), -1, cv2.LINE_AA)
            cv2.line(s, (cx, cy - r), (cx + 2, cy - r - 10), (40, 80, 60), 2, cv2.LINE_AA)
            cv2.ellipse(s, (cx + 4, cy - r - 5), (6, 4), 30, 0, 360, (70, 180, 60), -1, cv2.LINE_AA)
            self._highlight(s, cx, cy, r)
        return self._make_sprite(r, draw)

    # ── MANGO ───────────────────────────────────────────────────
    def _make_mango(self, r):
        def draw(s, cx, cy, r):
            self._grad_circle(s, cx, cy, r, (20, 160, 235), (60, 210, 255))
            cv2.ellipse(s, (cx + r // 4, cy - r // 4), (r // 2, r // 3), 30, 0, 360, (30, 80, 220), -1, cv2.LINE_AA)
            self._highlight(s, cx, cy, r)
        return self._make_sprite(r, draw)

    # ── KIWI ────────────────────────────────────────────────────
    def _make_kiwi(self, r):
        def draw(s, cx, cy, r):
            cv2.circle(s, (cx, cy), r, (50, 100, 120), -1, cv2.LINE_AA)
            random.seed(66)
            for _ in range(20):
                a = random.uniform(0, math.pi * 2)
                d = random.uniform(0.5, 0.95) * r
                tx, ty = cx + int(d * math.cos(a)), cy + int(d * math.sin(a))
                cv2.circle(s, (tx, ty), 1, (40, 80, 100), -1)
            cv2.circle(s, (cx, cy), r - 4, (80, 200, 80), -1, cv2.LINE_AA)
            cv2.circle(s, (cx, cy), max(2, r // 4), (200, 220, 200), -1, cv2.LINE_AA)
            for i in range(8):
                a = i * math.pi * 2 / 8
                sx = cx + int(r * 0.45 * math.cos(a))
                sy = cy + int(r * 0.45 * math.sin(a))
                cv2.circle(s, (sx, sy), 2, (30, 30, 30), -1)
            self._highlight(s, cx, cy, r)
        return self._make_sprite(r, draw)

    # ── LEMON ───────────────────────────────────────────────────
    def _make_lemon(self, r):
        def draw(s, cx, cy, r):
            cv2.ellipse(s, (cx, cy), (r + 2, r - 2), 0, 0, 360, (30, 210, 245), -1, cv2.LINE_AA)
            cv2.ellipse(s, (cx, cy), (r - 3, r - 5), 0, 0, 360, (60, 230, 255), -1, cv2.LINE_AA)
            cv2.circle(s, (cx - r - 1, cy), 3, (20, 180, 220), -1, cv2.LINE_AA)
            cv2.circle(s, (cx + r + 1, cy), 3, (20, 180, 220), -1, cv2.LINE_AA)
            self._highlight(s, cx, cy, r)
        return self._make_sprite(r, draw)

    # ── LIME ────────────────────────────────────────────────────
    def _make_lime(self, r):
        def draw(s, cx, cy, r):
            self._grad_circle(s, cx, cy, r, (50, 170, 80), (80, 220, 120))
            self._highlight(s, cx, cy, r)
        return self._make_sprite(r, draw)

    # ── PLUM ────────────────────────────────────────────────────
    def _make_plum(self, r):
        def draw(s, cx, cy, r):
            self._grad_circle(s, cx, cy, r, (100, 30, 130), (150, 60, 170))
            cv2.ellipse(s, (cx - r // 4, cy - r // 4), (r // 3, r // 4), -30, 0, 360, (160, 100, 180), -1, cv2.LINE_AA)
            cv2.line(s, (cx, cy - r), (cx, cy - r - 8), (40, 80, 60), 2, cv2.LINE_AA)
            self._highlight(s, cx, cy, r)
        return self._make_sprite(r, draw)

    # ── PEAR ────────────────────────────────────────────────────
    def _make_pear(self, r):
        def draw(s, cx, cy, r):
            cv2.circle(s, (cx, cy + r // 4), r, (60, 190, 170), -1, cv2.LINE_AA)
            cv2.ellipse(s, (cx, cy - r // 3), (r * 2 // 3, r * 2 // 3), 0, 0, 360, (70, 200, 180), -1, cv2.LINE_AA)
            cv2.line(s, (cx, cy - r - r // 3), (cx, cy - r), (40, 80, 70), 3, cv2.LINE_AA)
            self._highlight(s, cx, cy, r)
        return self._make_sprite(r, draw)

    # ── PASSION FRUIT ───────────────────────────────────────────
    def _make_passion_fruit(self, r):
        def draw(s, cx, cy, r):
            self._grad_circle(s, cx, cy, r, (80, 50, 140), (120, 80, 180))
            cv2.circle(s, (cx, cy), r - 5, (50, 180, 230), -1, cv2.LINE_AA)
            random.seed(55)
            for _ in range(8):
                a = random.uniform(0, math.pi * 2)
                d = random.uniform(0.2, 0.6) * r
                sx, sy = cx + int(d * math.cos(a)), cy + int(d * math.sin(a))
                cv2.circle(s, (sx, sy), 2, (40, 40, 40), -1)
            self._highlight(s, cx, cy, r)
        return self._make_sprite(r, draw)

    # ── PEACH ───────────────────────────────────────────────────
    def _make_peach(self, r):
        def draw(s, cx, cy, r):
            self._grad_circle(s, cx, cy, r, (130, 170, 240), (170, 210, 255))
            cv2.ellipse(s, (cx + r // 4, cy - r // 4), (r // 3, r // 2), 20, 0, 360, (100, 130, 220), -1, cv2.LINE_AA)
            cv2.line(s, (cx, cy - r), (cx, cy - r - 8), (50, 90, 70), 2, cv2.LINE_AA)
            cv2.ellipse(s, (cx + 3, cy - r - 4), (5, 3), 30, 0, 360, (70, 170, 60), -1, cv2.LINE_AA)
            self._highlight(s, cx, cy, r)
        return self._make_sprite(r, draw)

    # ── STARFRUIT ───────────────────────────────────────────────
    def _make_starfruit(self, r):
        def draw(s, cx, cy, r):
            pts = []
            for i in range(10):
                a = math.radians(i * 36 - 90)
                if i % 2 == 0:
                    px = cx + int(r * math.cos(a))
                    py = cy + int(r * math.sin(a))
                else:
                    px = cx + int(r * 0.4 * math.cos(a))
                    py = cy + int(r * 0.4 * math.sin(a))
                pts.append([px, py])
            pts = np.array(pts, np.int32).reshape((-1, 1, 2))
            cv2.fillPoly(s, [pts], (50, 210, 220), cv2.LINE_AA)
            cv2.polylines(s, [pts], True, (40, 180, 190), 2, cv2.LINE_AA)
            self._highlight(s, cx, cy, r)
        return self._make_sprite(r, draw)

    # ── BOMB ────────────────────────────────────────────────────
    def _make_bomb(self, r):
        def draw(s, cx, cy, r):
            for i in range(r, 0, -1):
                t = i / r
                c = int(40 + 30 * (1 - t))
                cv2.circle(s, (cx, cy), i, (c, c, c + 5), -1, cv2.LINE_AA)
            cv2.ellipse(s, (cx, cy), (r - 2, r - 6), 0, 30, 150, (30, 30, 180), 3, cv2.LINE_AA)
            cv2.circle(s, (cx - r // 3, cy - r // 3), r // 5, (90, 90, 100), -1, cv2.LINE_AA)
            fuse_s = (cx + r // 4, cy - r)
            fuse_e = (cx + r // 4 + 8, cy - r - 18)
            cv2.line(s, fuse_s, fuse_e, (80, 60, 30), 3, cv2.LINE_AA)
            for t in np.linspace(0, 1, 5):
                fx = int(fuse_s[0] + t * (fuse_e[0] - fuse_s[0]))
                fy = int(fuse_s[1] + t * (fuse_e[1] - fuse_s[1]))
                cv2.circle(s, (fx, fy), 2, (60, 45, 20), -1)
            cv2.circle(s, fuse_e, 10, (30, 150, 255), -1, cv2.LINE_AA)
            cv2.circle(s, fuse_e, 5, (60, 200, 255), -1, cv2.LINE_AA)
            cv2.circle(s, fuse_e, 2, (255, 255, 255), -1, cv2.LINE_AA)
        return self._make_sprite(r, draw)

    # ── WOODEN BACKGROUND ───────────────────────────────────────
    def _make_wooden_background(self):
        img = np.zeros((HEIGHT, WIDTH, 3), dtype=np.uint8)
        img[:] = (30, 25, 18)
        random.seed(12345)
        for y in range(0, HEIGHT, 3):
            brightness = random.randint(0, 12)
            cv2.line(img, (0, y), (WIDTH, y), (30 + brightness, 25 + brightness, 18 + brightness), 1)
        for _ in range(5):
            kx = random.randint(0, WIDTH)
            ky = random.randint(0, HEIGHT)
            kr = random.randint(15, 40)
            cv2.circle(img, (kx, ky), kr, (20, 16, 12), -1, cv2.LINE_AA)
            cv2.circle(img, (kx, ky), kr, (25, 20, 15), 2, cv2.LINE_AA)
        cv2.rectangle(img, (10, 10), (WIDTH - 10, HEIGHT - 10), (45, 38, 28), 3, cv2.LINE_AA)
        noise = np.random.randint(0, 8, img.shape, dtype=np.uint8)
        cv2.add(img, noise, img)
        return img


# ─── BLIT SPRITE ────────────────────────────────────────────────────────────


def blit_sprite(img, sprite, cx, cy):
    """Draw a pre-computed sprite onto img at position (cx, cy)."""
    h, w = sprite.shape[:2]
    x1, y1 = cx - w // 2, cy - h // 2
    x2, y2 = x1 + w, y1 + h
    if x1 < 0 or y1 < 0 or x2 > img.shape[1] or y2 > img.shape[0]:
        return
    mask = np.zeros((h, w), dtype=np.uint8)
    cv2.circle(mask, (w // 2, h // 2), min(w, h) // 2, 255, -1)
    roi = img[y1:y2, x1:x2]
    masked_sprite = cv2.bitwise_and(sprite, sprite, mask=mask)
    masked_roi = cv2.bitwise_and(roi, roi, mask=cv2.bitwise_not(mask))
    img[y1:y2, x1:x2] = cv2.add(masked_roi, masked_sprite)


# ─── VIGNETTE ───────────────────────────────────────────────────────────────


def apply_vignette(img, strength=0.6):
    rows, cols = img.shape[:2]
    X = cv2.getGaussianKernel(cols, cols * 0.5)
    Y = cv2.getGaussianKernel(rows, rows * 0.5)
    mask = Y * X.T
    mask = mask / mask.max()
    mask = np.clip(mask ** strength, 0, 1).astype(np.float32)
    for c in range(3):
        img[:, :, c] = (img[:, :, c] * mask).astype(np.uint8)


# ─── SOUND SYSTEM ───────────────────────────────────────────────────────────


class SoundManager:
    def __init__(self):
        self.enabled = False
        self.sounds = {}
        try:
            pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
            self.enabled = True
            self._gen()
        except Exception:
            pass

    def _mk(self, wave):
        if wave.ndim == 1:
            wave = np.column_stack((wave, wave))
        return pygame.sndarray.make_sound(wave.astype(np.int16))

    def _gen(self):
        sr = 22050
        n = int(sr * 0.12); f = np.linspace(800, 1600, n); w = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.linspace(1, 0, n) * 0.25 * 32767; self.sounds["slice"] = self._mk(w)
        n = int(sr * 0.15); f = np.linspace(1000, 2000, n); w = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.linspace(1, 0, n) * 0.3 * 32767; self.sounds["combo"] = self._mk(w)
        n = int(sr * 0.5); t = np.linspace(0, 0.5, n, endpoint=False); w = (np.sin(2 * np.pi * 60 * t) * 0.5 + np.sin(2 * np.pi * 40 * t) * 0.3 + np.random.uniform(-0.3, 0.3, n)) * np.linspace(1, 0, n) ** 0.5 * 0.4 * 32767; self.sounds["bomb"] = self._mk(w)
        n = int(sr * 0.8); f = np.linspace(500, 100, n); w = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.linspace(1, 0, n) * 0.3 * 32767; self.sounds["gameover"] = self._mk(w)
        n = int(sr * 0.08); w = np.sin(2 * np.pi * 600 * np.linspace(0, 0.08, n, endpoint=False)) * np.linspace(1, 0, n) * 0.15 * 32767; self.sounds["select"] = self._mk(w)
        n = int(sr * 0.2); w = np.sin(2 * np.pi * 200 * np.linspace(0, 0.2, n, endpoint=False)) * np.linspace(1, 0, n) * 0.2 * 32767; self.sounds["miss"] = self._mk(w)

    def play(self, name):
        if self.enabled and name in self.sounds:
            try: self.sounds[name].play()
            except: pass


# ─── SMOOTHER ───────────────────────────────────────────────────────────────


class Smoother:
    def __init__(self, alpha=0.5):
        self.alpha = alpha
        self.x = self.y = None

    def update(self, x, y):
        if self.x is None:
            self.x, self.y = x, y
            return x, y
        self.x = self.alpha * x + (1 - self.alpha) * self.x
        self.y = self.alpha * y + (1 - self.alpha) * self.y
        return self.x, self.y

    def reset(self):
        self.x = self.y = None


# ─── FRUIT CLASS ────────────────────────────────────────────────────────────


class Fruit:
    def __init__(self, x, y, vx, vy, fruit_type, is_bomb=False):
        self.x, self.y = x, y
        self.vx, self.vy = vx, vy
        self.fruit_type = fruit_type
        self.is_bomb = is_bomb
        self.alive = True
        self.sliced = False
        if is_bomb:
            self.radius = 28
            self.points = 0
        else:
            self.radius = FRUIT_TYPES[fruit_type]["radius"]
            self.points = FRUIT_TYPES[fruit_type]["points"]

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += GRAVITY

    def is_off_screen(self):
        return self.y > HEIGHT + 100


# ─── SLASH TRAIL ────────────────────────────────────────────────────────────


class SlashTrail:
    def __init__(self):
        self.points = []
        self.color = (0, 255, 255)

    def add(self, x, y):
        self.points.append((int(x), int(y)))
        if len(self.points) > SLASH_MAX_POINTS:
            self.points.pop(0)

    def clear(self):
        self.points.clear()

    def draw(self, img):
        n = len(self.points)
        if n < 2:
            return
        for i in range(1, n):
            t = i / n
            p1, p2 = self.points[i - 1], self.points[i]
            c1 = tuple(int(c * t * 0.3) for c in self.color)
            c2 = tuple(int(c * t * 0.6) for c in self.color)
            c3 = tuple(min(255, int(c * t)) for c in (200, 255, 255))
            cv2.line(img, p1, p2, c1, max(1, int(18 * t)), cv2.LINE_AA)
            cv2.line(img, p1, p2, c2, max(1, int(10 * t)), cv2.LINE_AA)
            cv2.line(img, p1, p2, c3, max(1, int(4 * t)), cv2.LINE_AA)


# ─── PARTICLES ──────────────────────────────────────────────────────────────


class Particle:
    def __init__(self, x, y, color):
        self.x, self.y = x, y
        self.vx = random.uniform(-8, 8)
        self.vy = random.uniform(-10, 3)
        self.color = color
        self.size = random.uniform(2, 6)
        self.life = 1.0
        self.decay = random.uniform(0.015, 0.03)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.25
        self.life -= self.decay
        self.vx *= 0.99

    def draw(self, img):
        if self.life <= 0:
            return
        c = tuple(int(v * self.life) for v in self.color)
        sz = max(1, int(self.size * self.life))
        cv2.circle(img, (int(self.x), int(self.y)), sz, c, -1, cv2.LINE_AA)


class ScorePopup:
    def __init__(self, x, y, text, color=(255, 255, 100)):
        self.x, self.y, self.text, self.color = x, y, text, color
        self.life = 1.0

    def update(self):
        self.y -= 2
        self.life -= 0.02

    def draw(self, img):
        if self.life <= 0:
            return
        c = tuple(min(255, int(v * self.life)) for v in self.color)
        cv2.putText(img, self.text, (int(self.x), int(self.y)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, c, 2, cv2.LINE_AA)


# ─── HEART DRAWING ──────────────────────────────────────────────────────────


def draw_heart(img, cx, cy, size, color):
    s = size
    cv2.circle(img, (cx - s // 4, cy - s // 6), s // 2, color, -1, cv2.LINE_AA)
    cv2.circle(img, (cx + s // 4, cy - s // 6), s // 2, color, -1, cv2.LINE_AA)
    pts = np.array([[cx - s // 2, cy], [cx + s // 2, cy], [cx, cy + s // 2]], np.int32).reshape((-1, 1, 2))
    cv2.fillPoly(img, [pts], color, cv2.LINE_AA)
    hl = tuple(min(255, c + 80) for c in color)
    cv2.circle(img, (cx - s // 4, cy - s // 4), max(2, s // 6), hl, -1, cv2.LINE_AA)


# ─── MAIN GAME ──────────────────────────────────────────────────────────────


class FruitNinjaGame:
    def __init__(self):
        self.mp_hands = mp.solutions.hands
        self.mp_draw = mp.solutions.drawing_utils
        self.mp_styles = mp.solutions.drawing_styles
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.5
        )
        self.smoother = Smoother(0.5)
        self.sound = SoundManager()
        self.sprites = SpriteCache()
        self.reset()

    def reset(self):
        self.score = 0
        self.lives = 3
        self.level = 1
        self.fruits = []
        self.particles = []
        self.popups = []
        self.slash = SlashTrail()
        self.game_over = False
        self.last_spawn = 0
        self.last_type = None
        self.combo = 0
        self.combo_timer = 0
        self.next_life = 100
        self.finger = None
        self.hand_found = False

    def spawn_interval(self):
        return random.uniform(max(0.25, 0.5 - self.level * 0.03), max(0.5, 1.0 - self.level * 0.05))

    def spawn(self):
        bc = min(0.2, 0.05 + self.level * 0.01)
        is_bomb = random.random() < bc
        if is_bomb:
            ft = "bomb"
        else:
            avail = [t for t in FRUIT_NAMES if t != self.last_type]
            w = [FRUIT_TYPES[t]["weight"] for t in avail]
            ft = random.choices(avail, weights=w, k=1)[0]
            self.last_type = ft
        x = random.randint(int(WIDTH * 0.1), int(WIDTH * 0.9))
        vx = random.uniform(-2.0, 2.0)
        vy = random.uniform(5.0, 8.0)
        self.fruits.append(Fruit(x, SPAWN_Y, vx, vy, ft, is_bomb))

    def collide(self, f):
        if self.finger is None:
            return False
        dx = self.finger[0] - f.x
        dy = self.finger[1] - f.y
        return math.sqrt(dx * dx + dy * dy) < f.radius + 25

    def cut(self, f):
        f.alive = False
        f.sliced = True
        if f.is_bomb:
            self.game_over = True
            for _ in range(50):
                self.particles.append(Particle(f.x, f.y, (50, 100, 255)))
            self.sound.play("bomb")
            return
        self.combo += 1
        self.combo_timer = 0.5
        pts = f.points + max(0, self.combo - 1)
        self.score += pts
        color = self._fruit_color(f.fruit_type)
        for _ in range(20):
            self.particles.append(Particle(f.x, f.y, color))
        if self.combo > 1:
            self.popups.append(ScorePopup(f.x, f.y - 30, f"+{pts} COMBO x{self.combo}", (0, 255, 255)))
            self.sound.play("combo")
        else:
            self.popups.append(ScorePopup(f.x, f.y - 30, f"+{pts}"))
            self.sound.play("slice")
        self.slash.color = color
        if self.score >= self.next_life:
            self.lives = min(5, self.lives + 1)
            self.next_life += 100

    def _fruit_color(self, name):
        colors = {
            "watermelon": (34, 111, 52), "strawberry": (60, 50, 200), "orange": (0, 140, 240),
            "apple": (50, 40, 190), "banana": (30, 200, 230), "coconut": (80, 120, 160),
            "pineapple": (20, 150, 230), "pomegranate": (55, 45, 170), "dragonfruit": (140, 100, 220),
            "green_apple": (60, 170, 80), "mango": (20, 160, 235), "kiwi": (50, 100, 120),
            "lemon": (30, 210, 245), "lime": (50, 170, 80), "plum": (100, 30, 130),
            "pear": (60, 190, 170), "passion_fruit": (80, 50, 140), "peach": (130, 170, 240),
            "starfruit": (50, 210, 220),
        }
        return colors.get(name, (255, 255, 255))

    def draw_hud(self, img):
        st = str(self.score)
        cv2.putText(img, st, (WIDTH // 2 + 2, 52), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 0, 0), 4, cv2.LINE_AA)
        cv2.putText(img, st, (WIDTH // 2, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (255, 255, 255), 3, cv2.LINE_AA)
        for i in range(5):
            hx = 25 + i * 35
            c = (0, 0, 255) if i < self.lives else (60, 60, 60)
            draw_heart(img, hx, 35, 14, c)
        bx = WIDTH - 130
        cv2.rectangle(img, (bx, 15), (bx + 110, 50), (40, 40, 60), -1)
        cv2.rectangle(img, (bx, 15), (bx + 110, 50), (200, 180, 50), 2)
        cv2.putText(img, f"Level {self.level}", (bx + 10, 42), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 200, 50), 2, cv2.LINE_AA)
        if self.combo > 1:
            cv2.putText(img, f"COMBO x{self.combo}", (WIDTH // 2 - 60, 85), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2, cv2.LINE_AA)

    def draw_cursor(self, img):
        if self.finger is None:
            return
        x, y = int(self.finger[0]), int(self.finger[1])
        cv2.circle(img, (x, y), 20, (0, 180, 180), 2, cv2.LINE_AA)
        cv2.circle(img, (x, y), 12, (0, 220, 220), -1, cv2.LINE_AA)
        cv2.circle(img, (x, y), 6, (200, 255, 255), -1, cv2.LINE_AA)

    def draw_menu(self, img, t):
        img[:] = self.sprites.wood_bg
        apply_vignette(img, 0.6)
        title = "FRUIT NINJA"
        tx, ty = WIDTH // 2 - 220, HEIGHT // 2 - 100
        glow = np.zeros_like(img)
        cv2.putText(glow, title, (tx, ty), cv2.FONT_HERSHEY_SIMPLEX, 2.2, (100, 200, 255), 8, cv2.LINE_AA)
        glow = cv2.GaussianBlur(glow, (31, 31), 10)
        cv2.add(img, glow, img)
        cv2.putText(img, title, (tx + 3, ty + 3), cv2.FONT_HERSHEY_SIMPLEX, 2.2, (0, 0, 0), 5, cv2.LINE_AA)
        cv2.putText(img, title, (tx, ty), cv2.FONT_HERSHEY_SIMPLEX, 2.2, (255, 255, 255), 4, cv2.LINE_AA)
        cv2.putText(img, "Hand Tracking Edition", (WIDTH // 2 - 160, HEIGHT // 2 - 40), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (200, 200, 200), 2, cv2.LINE_AA)
        for i, name in enumerate(["watermelon", "strawberry", "orange", "banana", "dragonfruit"]):
            fx = int(WIDTH * 0.2 + i * WIDTH * 0.15)
            fy = int(HEIGHT * 0.25 + 15 * math.sin(t * 2 + i))
            blit_sprite(img, self.sprites.fruits[name], fx, fy)
        by = HEIGHT // 2 + 10
        cv2.rectangle(img, (WIDTH // 2 - 250, by - 10), (WIDTH // 2 + 250, by + 100), (35, 30, 25), -1)
        cv2.rectangle(img, (WIDTH // 2 - 250, by - 10), (WIDTH // 2 + 250, by + 100), (80, 70, 50), 2)
        lines = ["Show your hand to the camera", "Slice fruits with your finger!", "Avoid bombs!", "", "Press ENTER to start"]
        for i, line in enumerate(lines):
            c = (0, 255, 0) if "ENTER" in line else (180, 175, 165)
            cv2.putText(img, line, (WIDTH // 2 - 200, by + 15 + i * 20), cv2.FONT_HERSHEY_SIMPLEX, 0.55, c, 1, cv2.LINE_AA)

    def draw_game_over(self, img):
        ov = img.copy()
        ov[:] = (20, 10, 15)
        cv2.addWeighted(img, 0.2, ov, 0.8, 0, img)
        apply_vignette(img, 0.4)
        t = "GAME OVER"
        tx, ty = WIDTH // 2 - 200, HEIGHT // 2 - 60
        glow = np.zeros_like(img)
        cv2.putText(glow, t, (tx, ty), cv2.FONT_HERSHEY_SIMPLEX, 2.2, (0, 0, 200), 8, cv2.LINE_AA)
        glow = cv2.GaussianBlur(glow, (41, 41), 15)
        cv2.add(img, glow, img)
        cv2.putText(img, t, (tx, ty), cv2.FONT_HERSHEY_SIMPLEX, 2.2, (0, 0, 255), 4, cv2.LINE_AA)
        px, py = WIDTH // 2 - 150, HEIGHT // 2 + 20
        cv2.rectangle(img, (px, py), (px + 300, py + 80), (30, 25, 20), -1)
        cv2.rectangle(img, (px, py), (px + 300, py + 80), (100, 80, 60), 2)
        cv2.putText(img, f"Score: {self.score}", (px + 20, py + 50), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 2, cv2.LINE_AA)
        cv2.putText(img, "Press R to restart or Q to quit", (WIDTH // 2 - 180, HEIGHT // 2 + 140), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2, cv2.LINE_AA)

    def run(self):
        cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, WIDTH)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, HEIGHT)
        scene = "menu"
        cd_start = 0
        print("[INFO] Fruit Ninja — Hand Tracking Edition")
        print("[INFO] Press ENTER to start, R to restart, Q/ESC to quit")

        while True:
            ret, img = cap.read()
            if not ret:
                continue
            img = cv2.flip(img, 1)
            h, w = img.shape[:2]

            # Hand detection
            rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            rgb.flags.writeable = False
            results = self.hands.process(rgb)
            self.hand_found = False
            if results.multi_hand_landmarks:
                hl = results.multi_hand_landmarks[0]
                self.hand_found = True
                self.mp_draw.draw_landmarks(img, hl, self.mp_hands.HAND_CONNECTIONS,
                                            self.mp_styles.get_default_hand_landmarks_style(),
                                            self.mp_styles.get_default_hand_connections_style())
                lm = hl.landmark[8]
                sx, sy = self.smoother.update(int(lm.x * w), int(lm.y * h))
                self.finger = (int(sx), int(sy))
            else:
                self.smoother.reset()
                self.finger = None

            now = time.time()

            if scene == "menu":
                self.draw_menu(img, now)

            elif scene == "countdown":
                val = 3 - int(now - cd_start)
                if val <= 0:
                    scene = "game"
                    self.reset()
                else:
                    cv2.putText(img, str(val), (WIDTH // 2 - 30, HEIGHT // 2 + 30),
                                cv2.FONT_HERSHEY_SIMPLEX, 3, (255, 255, 255), 5, cv2.LINE_AA)

            elif scene == "game":
                if now - self.last_spawn > self.spawn_interval():
                    self.spawn()
                    self.last_spawn = now
                if self.combo_timer > 0:
                    self.combo_timer -= 1 / 60
                    if self.combo_timer <= 0:
                        self.combo = 0
                for f in self.fruits:
                    f.update()
                    if self.hand_found and self.collide(f):
                        self.cut(f)
                    if f.is_off_screen() and f.alive:
                        f.alive = False
                        if not f.is_bomb:
                            self.lives -= 1
                            self.sound.play("miss")
                            if self.lives <= 0:
                                self.game_over = True
                self.fruits = [f for f in self.fruits if f.alive]
                self.level = 1 + self.score // 500
                for p in self.particles:
                    p.update()
                self.particles = [p for p in self.particles if p.life > 0]
                for p in self.popups:
                    p.update()
                self.popups = [p for p in self.popups if p.life > 0]
                if self.hand_found and self.finger:
                    self.slash.add(self.finger[0], self.finger[1])

                # Draw
                ov = np.full_like(img, (20, 20, 30), dtype=np.uint8)
                cv2.addWeighted(img, 0.4, ov, 0.6, 0, img)
                apply_vignette(img, 0.7)

                for f in self.fruits:
                    if f.is_bomb:
                        blit_sprite(img, self.sprites.bomb, int(f.x), int(f.y))
                    else:
                        blit_sprite(img, self.sprites.fruits[f.fruit_type], int(f.x), int(f.y))
                for p in self.particles:
                    p.draw(img)
                self.slash.draw(img)
                for p in self.popups:
                    p.draw(img)
                self.draw_cursor(img)
                self.draw_hud(img)

                if self.game_over:
                    scene = "gameover"
                    self.sound.play("gameover")

            elif scene == "gameover":
                self.draw_game_over(img)

            cv2.imshow("Fruit Ninja", img)
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q') or key == 27:
                break
            elif key == 13:
                if scene == "menu":
                    scene = "countdown"
                    cd_start = now
                    self.sound.play("select")
                elif scene == "gameover":
                    scene = "countdown"
                    cd_start = now
                    self.reset()
                    self.sound.play("select")
            elif key == ord('r') and scene == "gameover":
                scene = "countdown"
                cd_start = now
                self.reset()
                self.sound.play("select")

        cap.release()
        cv2.destroyAllWindows()
        self.hands.close()


if __name__ == "__main__":
    FruitNinjaGame().run()
