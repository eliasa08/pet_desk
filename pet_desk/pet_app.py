"""Pet Desk - a cute desktop pet companion that lives on your screen.

Runs with Python 3 (tkinter only, no external dependencies).
"""

from __future__ import annotations

import math
import random
import sys
import time
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import tkinter as tk
from tkinter import messagebox, simpledialog


TRANSPARENT = "#FF00FE"  # Windows color-key for transparent areas


@dataclass(frozen=True)
class Skill:
    name: str
    label: str
    emoji: str
    description: str


@dataclass
class Pet:
    species: str
    display_name: str
    palette: dict[str, str]
    skills: list[Skill]
    personality: str


@dataclass
class Reminder:
    text: str
    due_at: float
    done: bool = False


def resource_path(name: str) -> Path:
    """Resolve a bundled resource (works for source and PyInstaller onefile)."""
    base = getattr(sys, "_MEIPASS", None)
    if base:
        return Path(base) / name
    return Path(__file__).resolve().parent / name


def _skills(species: str) -> list[Skill]:
    common = [
        Skill("sit", "Sit", "🪑", "Sit politely and look adorable."),
        Skill("high_five", "High Five", "🖐️", "Give a friendly high five."),
        Skill("nap", "Nap", "😴", "Curl up for a cozy nap."),
        Skill("stretch", "Stretch", "🙆", "Do a big stretch."),
        Skill("dance", "Dance", "🎵", "Show off a cute dance."),
        Skill("spin", "Spin", "🌀", "Do a happy spin."),
    ]
    extra: dict[str, list[Skill]] = {
        "cat": [
            Skill("pounce", "Pounce", "🐾", "Pounce playfully across the desk."),
            Skill("meow", "Meow", "💬", "Say hello with a sweet meow."),
            Skill("groom", "Groom", "✨", "Do a cute little groom."),
        ],
        "dog": [
            Skill("fetch", "Fetch", "🎾", "Chase a ball and bring it back."),
            Skill("bark", "Bark", "💬", "Give a cheerful bark."),
            Skill("roll_over", "Roll Over", "🔄", "Roll over for belly rubs."),
        ],
        "bunny": [
            Skill("hop", "Hop", "🐇", "Hop around with excitement."),
            Skill("wiggle_ears", "Wiggle Ears", "👂", "Wiggle those long ears."),
            Skill("snuggle", "Snuggle", "🤍", "Snuggle up close."),
        ],
        "panda": [
            Skill("wave", "Wave", "👋", "Wave a fluffy paw."),
            Skill("eat_bamboo", "Eat Bamboo", "🎋", "Munch on tasty bamboo."),
            Skill("roll", "Roll", "🔄", "Do a roly-poly tumble."),
        ],
        "fox": [
            Skill("pounce", "Pounce", "🐾", "Pounce with sly energy."),
            Skill("howl", "Howl", "🌙", "Let out a tiny howl."),
            Skill("sneak", "Sneak", "🦊", "Sneak around playfully."),
        ],
        "bear": [
            Skill("wave", "Wave", "👋", "Wave a cuddly paw."),
            Skill("yawn", "Yawn", "🥱", "A big sleepy yawn."),
            Skill("cuddle", "Cuddle", "🧸", "Give a warm cuddle."),
        ],
    }
    picked = [common[0], common[1], common[2], common[3], common[4]] + extra.get(species, [])[:4]
    seen: set[str] = set()
    result: list[Skill] = []
    for skill in picked + common + extra.get(species, []):
        if skill.name not in seen:
            result.append(skill)
            seen.add(skill.name)
        if len(result) >= 8:
            break
    return result


def build_pets() -> list[Pet]:
    return [
        Pet("cat", "Mochi", {
            "body": "#F7DCC8", "body2": "#FFF3EA", "accent": "#E8A87C",
            "ear_inner": "#F5BFC0", "nose": "#F09AA2", "eye": "#3B2F2F",
            "cheek": "#F4B3AE", "outline": "#9A7664", "accessory": "#FFB7C5",
        }, _skills("cat"), "curious and cozy"),
        Pet("dog", "Biscuit", {
            "body": "#EBCB9F", "body2": "#FBF0D8", "accent": "#D3A56A",
            "ear_inner": "#D9AE82", "nose": "#4A372D", "eye": "#2F2A28",
            "cheek": "#F0B7A8", "outline": "#8A6645", "accessory": "#7EC8E3",
        }, _skills("dog"), "loyal and cheerful"),
        Pet("bunny", "Pip", {
            "body": "#F5F1F7", "body2": "#FFFFFF", "accent": "#E2D9EA",
            "ear_inner": "#F5C8D8", "nose": "#F0AFC4", "eye": "#3A3340",
            "cheek": "#F6C2D0", "outline": "#9A90A3", "accessory": "#C9B7F0",
        }, _skills("bunny"), "gentle and bouncy"),
        Pet("panda", "Bao", {
            "body": "#F7F6F3", "body2": "#FFFFFF", "accent": "#3E3A39",
            "ear_inner": "#5A5554", "nose": "#2F2D2C", "eye": "#1F1E1D",
            "cheek": "#F3BFC0", "outline": "#4A4746", "accessory": "#9DD9A8",
        }, _skills("panda"), "calm and cuddly"),
        Pet("fox", "Maple", {
            "body": "#F2A45F", "body2": "#FCE9D3", "accent": "#DB7A3D",
            "ear_inner": "#F7CBAA", "nose": "#3E2F2A", "eye": "#2E2623",
            "cheek": "#F2B09A", "outline": "#8F4F2E", "accessory": "#FFD37A",
        }, _skills("fox"), "playful and bright"),
        Pet("bear", "Cocoa", {
            "body": "#C79A74", "body2": "#EEDBC8", "accent": "#A87452",
            "ear_inner": "#E7C7A8", "nose": "#4A342A", "eye": "#2E2420",
            "cheek": "#F0B8A8", "outline": "#7A543A", "accessory": "#F2A7B5",
        }, _skills("bear"), "soft and sweet"),
    ]

# ---------------------------------------------------------------------------
# Pet drawing (vector, drawn on a Tk canvas)
# ---------------------------------------------------------------------------


class PetArtist:
    """Draws a cute pet on a canvas using simple vector shapes."""

    def __init__(self, canvas: tk.Canvas, pet: Pet) -> None:
        self.c = canvas
        self.pet = pet
        self.parts: list[int] = []
        self.extra_parts: list[int] = []
        self.bob = 0.0
        self.blink = False
        self.action: str = "idle"
        self.action_until: float = 0.0

    @property
    def p(self) -> dict[str, str]:
        return self.pet.palette

    def clear(self) -> None:
        for item in self.parts + self.extra_parts:
            self.c.delete(item)
        self.parts.clear()
        self.extra_parts.clear()

    def draw(self) -> None:
        self.clear()
        w = max(120, int(self.c["width"]))
        h = max(120, int(self.c["height"]))
        cx = w // 2
        bob = int(self.bob)
        cy = int(h * 0.60) + bob
        action = self.action if time.time() < self.action_until else "idle"
        self.action = action
        s = min(w, h) / 340.0

        # soft shadow
        sw, sh = 96 * s, 16 * s
        sy = cy + 98 * s
        self.parts.append(self.c.create_oval(cx - sw, sy - sh, cx + sw, sy + sh, fill="#E9DCD2", outline=""))

        if action == "sleep":
            self._draw_sleeping(cx, cy, s)
        elif action == "dance":
            self._draw_body(cx + int(8 * s), cy, s, tilt=8)
            self._draw_bubble(cx, cy, s, "♪ ♫")
        elif action == "spin":
            self._draw_body(cx, cy, s, tilt=-6)
            self._draw_spin_lines(cx, cy, s)
        elif action in ("pounce", "hop"):
            self._draw_body(cx, cy - int(20 * s), s, tilt=-8, legs_up=True)
        elif action == "roll_over":
            self._draw_rollover(cx, cy + int(8 * s), s)
        elif action == "sneak":
            self._draw_body(cx, cy + int(12 * s), s, tilt=2, crouch=True)
            self._draw_bubble(cx, cy, s, "...")
        else:
            tilt = 5 if action == "high_five" else 0
            self._draw_body(cx, cy, s, tilt=tilt)
            if action == "high_five":
                self._draw_high_five_paw(cx, cy, s)
            elif action == "sit":
                self._draw_bubble(cx, cy, s, "sitting pretty")
            elif action == "stretch":
                self._draw_bubble(cx, cy, s, "big stretch~")
            elif action == "fetch":
                self._draw_ball(cx, cy, s)
            elif action in ("meow", "bark", "howl"):
                txt = {"meow": "meow~", "bark": "woof!", "howl": "awooo~"}[action]
                self._draw_bubble(cx, cy, s, txt)
            elif action == "eat_bamboo":
                self._draw_bamboo(cx, cy, s)
            elif action == "wave":
                self._draw_wave(cx, cy, s)
            elif action in ("snuggle", "cuddle"):
                self._draw_bubble(cx, cy, s, "snuggle ♡")
            elif action == "wiggle_ears":
                self._draw_bubble(cx, cy, s, "*wiggle*")
            elif action == "groom":
                self._draw_bubble(cx, cy, s, "so clean ✨")
            elif action == "yawn":
                self._draw_bubble(cx, cy, s, "yaaawn~")

    def _draw_body(self, cx: int, cy: int, s: float, tilt: int = 0, legs_up: bool = False, crouch: bool = False) -> None:
        p = self.p
        o = p["outline"]
        body_w = 92 * s
        body_h = 76 * s * (0.86 if crouch else 1.0)
        head_r = 62 * s
        head_cy = cy - 58 * s + (10 * s if crouch else 0)

        self._draw_tail(cx, cy, s)
        self._draw_ears(cx, head_cy, s)

        self.parts.append(self.c.create_oval(cx - body_w, cy - body_h * 0.35, cx + body_w, cy + body_h * 0.95,
                                             fill=p["body"], outline=o, width=2))
        self.parts.append(self.c.create_oval(cx - body_w * 0.62, cy - body_h * 0.05, cx + body_w * 0.62, cy + body_h * 0.95,
                                             fill=p["body2"], outline=""))
        self._draw_accessory(cx, cy, s)
        self._draw_paws(cx, cy, s, legs_up=legs_up)

        self.parts.append(self.c.create_oval(cx - head_r, head_cy - head_r * 0.85, cx + head_r, head_cy + head_r * 0.95,
                                             fill=p["body"], outline=o, width=2))
        self._draw_face_details(cx, head_cy, s)
        self._draw_eyes(cx, head_cy, s)
        self._draw_mouth(cx, head_cy, s)
        cheek_y = head_cy + 14 * s
        for dx in (-34 * s, 34 * s):
            self.parts.append(self.c.create_oval(cx + dx - 9 * s, cheek_y - 5 * s, cx + dx + 9 * s, cheek_y + 5 * s,
                                                 fill=p["cheek"], outline=""))
        self._draw_head_marks(cx, head_cy, s)

    def _draw_ears(self, cx: int, head_cy: int, s: float) -> None:
        p, o, sp = self.p, self.p["outline"], self.pet.species
        if sp == "bunny":
            for side in (-1, 1):
                ex = cx + side * 28 * s
                self.parts.append(self.c.create_oval(ex - 16 * s, head_cy - 120 * s, ex + 16 * s, head_cy - 10 * s, fill=p["body"], outline=o, width=2))
                self.parts.append(self.c.create_oval(ex - 9 * s, head_cy - 108 * s, ex + 9 * s, head_cy - 20 * s, fill=p["ear_inner"], outline=""))
        elif sp == "dog":
            for side in (-1, 1):
                ex = cx + side * 58 * s
                self.parts.append(self.c.create_oval(ex - 18 * s, head_cy - 40 * s, ex + 18 * s, head_cy + 30 * s, fill=p["accent"], outline=o, width=2))
        elif sp == "fox":
            for side in (-1, 1):
                ex = cx + side * 36 * s
                pts = [ex - 22 * s, head_cy - 10 * s, ex + 6 * s, head_cy - 10 * s, ex - 8 * side * s, head_cy - 72 * s] if side == -1 else [ex - 6 * s, head_cy - 10 * s, ex + 22 * s, head_cy - 10 * s, ex, head_cy - 72 * s]
                self.parts.append(self.c.create_polygon(pts, fill=p["body"], outline=o, width=2))
                inner = [ex - 14 * s, head_cy - 14 * s, ex + 2 * s, head_cy - 14 * s, ex - 6 * s, head_cy - 52 * s] if side == -1 else [ex - 2 * s, head_cy - 14 * s, ex + 14 * s, head_cy - 14 * s, ex + 6 * s, head_cy - 52 * s]
                self.parts.append(self.c.create_polygon(inner, fill=p["ear_inner"], outline=""))
        elif sp == "bear":
            for side in (-1, 1):
                ex = cx + side * 46 * s
                ey = head_cy - 44 * s
                self.parts.append(self.c.create_oval(ex - 20 * s, ey - 18 * s, ex + 20 * s, ey + 18 * s, fill=p["body"], outline=o, width=2))
                self.parts.append(self.c.create_oval(ex - 11 * s, ey - 10 * s, ex + 11 * s, ey + 10 * s, fill=p["ear_inner"], outline=""))
        else:
            for side in (-1, 1):
                ex = cx + side * 40 * s
                if side == -1:
                    pts = [ex - 20 * s, head_cy - 10 * s, ex + 16 * s, head_cy - 16 * s, ex - 10 * s, head_cy - 62 * s]
                    inner = [ex - 12 * s, head_cy - 14 * s, ex + 8 * s, head_cy - 18 * s, ex - 6 * s, head_cy - 46 * s]
                else:
                    pts = [ex - 16 * s, head_cy - 16 * s, ex + 20 * s, head_cy - 10 * s, ex + 10 * s, head_cy - 62 * s]
                    inner = [ex - 8 * s, head_cy - 18 * s, ex + 12 * s, head_cy - 14 * s, ex + 6 * s, head_cy - 46 * s]
                ear_fill = p["accent"] if self.pet.species == "panda" else p["body"]
                self.parts.append(self.c.create_polygon(pts, fill=ear_fill, outline=o, width=2))
                self.parts.append(self.c.create_polygon(inner, fill=p["ear_inner"], outline=""))

    def _draw_face_details(self, cx: int, head_cy: int, s: float) -> None:
        p, sp = self.p, self.pet.species
        if sp == "panda":
            for side in (-1, 1):
                ex = cx + side * 22 * s
                ey = head_cy - 2 * s
                self.parts.append(self.c.create_oval(ex - 18 * s, ey - 16 * s, ex + 18 * s, ey + 14 * s, fill=p["accent"], outline=""))
        elif sp in ("fox", "dog", "bear"):
            self.parts.append(self.c.create_oval(cx - 36 * s, head_cy + 2 * s, cx + 36 * s, head_cy + 48 * s, fill=p["body2"], outline=""))

    def _draw_eyes(self, cx: int, head_cy: int, s: float) -> None:
        p = self.p
        eye_y = head_cy - 4 * s
        for side in (-1, 1):
            ex = cx + side * 22 * s
            if self.blink and self.action != "sleep":
                self.parts.append(self.c.create_arc(ex - 8 * s, eye_y - 5 * s, ex + 8 * s, eye_y + 7 * s,
                                                    start=0, extent=180, style="arc", outline=p["eye"], width=2))
            else:
                self.parts.append(self.c.create_oval(ex - 7 * s, eye_y - 8 * s, ex + 7 * s, eye_y + 8 * s, fill=p["eye"], outline=""))
                self.parts.append(self.c.create_oval(ex - 4 * s, eye_y - 5 * s, ex - 1 * s, eye_y - 2 * s, fill="white", outline=""))
                self.parts.append(self.c.create_oval(ex + 1 * s, eye_y + 1 * s, ex + 3 * s, eye_y + 3 * s, fill="white", outline=""))

    def _draw_mouth(self, cx: int, head_cy: int, s: float) -> None:
        p = self.p
        nose_y = head_cy + 14 * s
        if self.pet.species in ("cat", "fox", "bunny"):
            pts = [cx - 6 * s, nose_y - 3 * s, cx + 6 * s, nose_y - 3 * s, cx, nose_y + 5 * s]
            self.parts.append(self.c.create_polygon(pts, fill=p["nose"], outline=""))
        else:
            self.parts.append(self.c.create_oval(cx - 7 * s, nose_y - 4 * s, cx + 7 * s, nose_y + 6 * s, fill=p["nose"], outline=""))
        my = nose_y + 6 * s
        self.parts.append(self.c.create_line(cx, nose_y + 4 * s, cx, my + 4 * s, fill=p["outline"], width=2))
        self.parts.append(self.c.create_arc(cx - 10 * s, my - 2 * s, cx, my + 10 * s, start=200, extent=140, style="arc", outline=p["outline"], width=2))
        self.parts.append(self.c.create_arc(cx, my - 2 * s, cx + 10 * s, my + 10 * s, start=200, extent=140, style="arc", outline=p["outline"], width=2))

    def _draw_head_marks(self, cx: int, head_cy: int, s: float) -> None:
        p = self.p
        if self.pet.species == "cat":
            wy = head_cy + 12 * s
            for side in (-1, 1):
                for i, dy in enumerate((-6 * s, 0, 6 * s)):
                    x1 = cx + side * 18 * s
                    x2 = cx + side * 58 * s
                    y2 = wy + dy + (i - 1) * 2 * s
                    self.parts.append(self.c.create_line(x1, wy + dy * 0.3, x2, y2, fill=p["outline"], width=1))

    def _draw_accessory(self, cx: int, cy: int, s: float) -> None:
        p = self.p
        y = cy - 22 * s
        self.parts.append(self.c.create_rectangle(cx - 44 * s, y, cx + 44 * s, y + 10 * s, fill=p["accessory"], outline=""))
        if self.pet.species in ("cat", "bunny", "bear"):
            self.parts.append(self.c.create_polygon(cx - 2 * s, y + 10 * s, cx - 22 * s, y + 2 * s, cx - 22 * s, y + 20 * s, fill=p["accessory"], outline=p["outline"], width=1))
            self.parts.append(self.c.create_polygon(cx + 2 * s, y + 10 * s, cx + 22 * s, y + 2 * s, cx + 22 * s, y + 20 * s, fill=p["accessory"], outline=p["outline"], width=1))
            self.parts.append(self.c.create_oval(cx - 5 * s, y + 6 * s, cx + 5 * s, y + 16 * s, fill="#FFE6A8", outline=p["outline"], width=1))
        else:
            self.parts.append(self.c.create_oval(cx - 6 * s, y + 8 * s, cx + 6 * s, y + 20 * s, fill="#FFE6A8", outline=p["outline"], width=1))

    def _draw_paws(self, cx: int, cy: int, s: float, legs_up: bool = False) -> None:
        p, o = self.p, self.p["outline"]
        paw_y = cy + 62 * s
        lift = -18 * s if legs_up else 0
        for i, dx in enumerate((-52 * s, -18 * s, 18 * s, 52 * s)):
            local_lift = lift if (legs_up and i in (0, 3)) else 0
            py = paw_y + local_lift
            self.parts.append(self.c.create_oval(cx + dx - 16 * s, py - 14 * s, cx + dx + 16 * s, py + 14 * s, fill=p["body2"], outline=o, width=2))

    def _draw_tail(self, cx: int, cy: int, s: float) -> None:
        p, o, sp = self.p, self.p["outline"], self.pet.species
        if sp == "bunny":
            self.parts.append(self.c.create_oval(cx + 78 * s, cy + 10 * s, cx + 112 * s, cy + 44 * s, fill=p["body2"], outline=o, width=2))
        elif sp == "cat":
            self.parts.append(self.c.create_line(cx + 70 * s, cy + 20 * s, cx + 130 * s, cy - 10 * s, cx + 140 * s, cy - 40 * s,
                                                 smooth=True, fill=p["accent"], width=10, capstyle="round"))
        elif sp == "dog":
            self.parts.append(self.c.create_line(cx + 72 * s, cy + 10 * s, cx + 125 * s, cy - 25 * s, cx + 120 * s, cy - 55 * s,
                                                 smooth=True, fill=p["accent"], width=10, capstyle="round"))
        elif sp == "fox":
            pts = [cx + 65 * s, cy + 30 * s, cx + 140 * s, cy + 10 * s, cx + 150 * s, cy - 40 * s, cx + 115 * s, cy - 20 * s, cx + 75 * s, cy - 5 * s]
            self.parts.append(self.c.create_polygon(pts, fill=p["body"], outline=o, width=2, smooth=True))
            self.parts.append(self.c.create_oval(cx + 126 * s, cy - 52 * s, cx + 158 * s, cy - 20 * s, fill=p["body2"], outline=""))
        elif sp == "panda":
            self.parts.append(self.c.create_oval(cx + 72 * s, cy + 8 * s, cx + 102 * s, cy + 38 * s, fill=p["accent"], outline=o, width=2))
        elif sp == "bear":
            self.parts.append(self.c.create_oval(cx + 78 * s, cy + 10 * s, cx + 106 * s, cy + 38 * s, fill=p["accent"], outline=o, width=2))

    def _draw_bubble(self, cx: int, cy: int, s: float, text: str) -> None:
        bx = cx + 78 * s
        by = cy - 150 * s
        tw = max(56 * s, len(text) * 7.2 * s)
        th = 24 * s
        pad_x, pad_y = 14 * s, 10 * s
        self.extra_parts.append(self.c.create_oval(bx - tw / 2 - pad_x, by - th / 2 - pad_y, bx + tw / 2 + pad_x, by + th / 2 + pad_y,
                                                   fill="#FFFFFF", outline="#DCCFC4", width=2))
        self.extra_parts.append(self.c.create_oval(bx - 26 * s, by + 16 * s, bx - 14 * s, by + 28 * s, fill="#FFFFFF", outline="#DCCFC4", width=2))
        self.extra_parts.append(self.c.create_text(bx, by, text=text, fill="#5C4A3A", font=("Segoe UI", max(9, int(11 * s)), "bold")))

    def _draw_sleeping(self, cx: int, cy: int, s: float) -> None:
        p, o = self.p, self.p["outline"]
        body_w, body_h = 108 * s, 54 * s
        by = cy + 30 * s
        self.parts.append(self.c.create_oval(cx - body_w, by - body_h, cx + body_w, by + body_h, fill=p["body"], outline=o, width=2))
        self.parts.append(self.c.create_oval(cx - body_w * 0.6, by - body_h * 0.55, cx + body_w * 0.6, by + body_h * 0.7, fill=p["body2"], outline=""))
        hr = 48 * s
        hx, hy = cx - 55 * s, by - 34 * s
        self._draw_ears(hx, hy, s * 0.9)
        self.parts.append(self.c.create_oval(hx - hr, hy - hr * 0.8, hx + hr, hy + hr * 0.8, fill=p["body"], outline=o, width=2))
        for side in (-1, 1):
            ex = hx + side * 18 * s
            ey = hy - 2 * s
            self.parts.append(self.c.create_line(ex - 7 * s, ey, ex + 7 * s, ey, fill=p["eye"], width=2))
        ny = hy + 10 * s
        self.parts.append(self.c.create_oval(hx - 5 * s, ny - 3 * s, hx + 5 * s, ny + 4 * s, fill=p["nose"], outline=""))
        self.extra_parts.append(self.c.create_text(cx + 72 * s, by - 92 * s, text="Z", fill="#A79AAF", font=("Segoe UI", int(22 * s), "bold")))
        self.extra_parts.append(self.c.create_text(cx + 96 * s, by - 122 * s, text="z", fill="#BEB4C6", font=("Segoe UI", int(16 * s), "bold")))

    def _draw_high_five_paw(self, cx: int, cy: int, s: float) -> None:
        p = self.p
        px, py = cx + 86 * s, cy - 58 * s
        self.extra_parts.append(self.c.create_oval(px - 20 * s, py - 18 * s, px + 20 * s, py + 18 * s, fill=p["body2"], outline=p["outline"], width=2))
        for i in range(3):
            fx = px - 10 * s + i * 10 * s
            self.extra_parts.append(self.c.create_oval(fx - 5 * s, py - 32 * s, fx + 5 * s, py - 10 * s, fill=p["body2"], outline=p["outline"], width=1))
        self._draw_bubble(cx, cy, s, "high five!")

    def _draw_ball(self, cx: int, cy: int, s: float) -> None:
        bx, by, r = cx + 110 * s, cy + 55 * s, 18 * s
        self.extra_parts.append(self.c.create_oval(bx - r, by - r, bx + r, by + r, fill="#8ED36A", outline="#5FA344", width=2))
        self.extra_parts.append(self.c.create_arc(bx - r, by - r, bx + r, by + r, start=30, extent=120, style="arc", outline="#F6F6F0", width=2))

    def _draw_bamboo(self, cx: int, cy: int, s: float) -> None:
        bx, top, bot = cx + 95 * s, cy - 60 * s, cy + 70 * s
        self.extra_parts.append(self.c.create_line(bx, top, bx, bot, fill="#7DBB5A", width=8, capstyle="round"))
        for i in range(4):
            yy = top + i * 32 * s
            self.extra_parts.append(self.c.create_line(bx - 10 * s, yy, bx + 10 * s, yy, fill="#5FA044", width=2))
            ly = yy + 10 * s
            self.extra_parts.append(self.c.create_oval(bx + 2 * s, ly - 5 * s, bx + 34 * s, ly + 7 * s, fill="#8ED36A", outline=""))

    def _draw_wave(self, cx: int, cy: int, s: float) -> None:
        px, py = cx - 95 * s, cy - 52 * s
        self.extra_parts.append(self.c.create_oval(px - 18 * s, py - 16 * s, px + 18 * s, py + 16 * s, fill=self.p["body2"], outline=self.p["outline"], width=2))
        self._draw_bubble(cx, cy, s, "hi there! 👋")

    def _draw_spin_lines(self, cx: int, cy: int, s: float) -> None:
        for i in range(3):
            yy = cy - 40 * s + i * 30 * s
            self.extra_parts.append(self.c.create_arc(cx - 120 * s, yy - 10 * s, cx - 70 * s, yy + 10 * s,
                                                      start=200, extent=140, style="arc", outline="#D8CFC6", width=2))
            self.extra_parts.append(self.c.create_arc(cx + 70 * s, yy - 10 * s, cx + 120 * s, yy + 10 * s,
                                                      start=20, extent=140, style="arc", outline="#D8CFC6", width=2))

    def _draw_rollover(self, cx: int, cy: int, s: float) -> None:
        p, o = self.p, self.p["outline"]
        self.parts.append(self.c.create_oval(cx - 95 * s, cy - 60 * s, cx + 95 * s, cy + 60 * s, fill=p["body"], outline=o, width=2))
        self.parts.append(self.c.create_oval(cx - 60 * s, cy - 40 * s, cx + 60 * s, cy + 45 * s, fill=p["body2"], outline=""))
        for dx in (-55 * s, -20 * s, 20 * s, 55 * s):
            py = cy - 55 * s if abs(dx) > 40 * s else cy - 65 * s
            self.parts.append(self.c.create_oval(cx + dx - 14 * s, py - 12 * s, cx + dx + 14 * s, py + 12 * s, fill=p["body2"], outline=o, width=2))
        hr = 48 * s
        hy = cy + 10 * s
        self.parts.append(self.c.create_oval(cx - hr, hy - hr, cx + hr, hy + hr, fill=p["body"], outline=o, width=2))
        for side in (-1, 1):
            ex = cx + side * 18 * s
            ey = hy - 6 * s
            self.parts.append(self.c.create_arc(ex - 8 * s, ey - 5 * s, ex + 8 * s, ey + 7 * s, start=0, extent=180, style="arc", outline=p["eye"], width=2))
        self.parts.append(self.c.create_oval(cx - 5 * s, hy + 6 * s, cx + 5 * s, hy + 14 * s, fill=p["nose"], outline=""))
        self._draw_bubble(cx, cy - 30 * s, s, "belly rubs?")

# ---------------------------------------------------------------------------
# Main desktop companion app (overlay on desktop + control panel)
# ---------------------------------------------------------------------------


class PetDeskApp:
    TICK_MS = 80

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Pet Desk")
        self.root.geometry("360x360+120+120")
        self.root.resizable(False, False)
        self.root.configure(bg=TRANSPARENT)
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        # Windows color-key transparency (makes bg color fully transparent)
        try:
            self.root.wm_attributes("-transparentcolor", TRANSPARENT)
        except Exception:
            # Fallback: semi-transparent window on platforms without color-key
            try:
                self.root.attributes("-alpha", 0.95)
            except Exception:
                pass

        self.pets = build_pets()
        self.current_pet_index = 0
        self.reminders: list[Reminder] = []
        self.energy = 78
        self.affection = 62
        self.last_interaction = time.time()
        self._blink_state = False
        self._next_blink = time.time() + 2.0
        self._next_unblink = 0.0
        self._tick_count = 0
        self._float_phase = 0.0
        self._drag_dx = 0
        self._drag_dy = 0
        self._mini_mode = False
        self.panel: tk.Toplevel | None = None

        self._apply_icon()
        self._build_overlay()
        self._build_menu()
        self._build_panel()
        self._select_pet(0, announce=False)
        self._position_default()
        self._set_status("Hi! I'm here on your desktop. Right-click me for options.")
        self._tick()

    # ---- setup -----------------------------------------------------------

    @property
    def pet(self) -> Pet:
        return self.pets[self.current_pet_index]

    def _apply_icon(self) -> None:
        icon = resource_path("pet_icon.ico")
        if icon.exists():
            try:
                self.root.iconbitmap(default=str(icon))
            except Exception:
                pass

    def _position_default(self) -> None:
        self.root.update_idletasks()
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        w = 360
        h = 360
        x = max(20, sw - w - 40)
        y = max(20, sh - h - 90)  # sit a bit above taskbar
        self.root.geometry(f"{w}x{h}+{x}+{y}")

    def _build_overlay(self) -> None:
        self.canvas = tk.Canvas(self.root, width=360, height=320, bg=TRANSPARENT, highlightthickness=0, bd=0)
        self.canvas.pack(fill="both", expand=True)
        self.artist = PetArtist(self.canvas, self.pet)

        # Speech bubble label under pet (small, readable)
        self.speech_var = tk.StringVar(value="")
        self.speech_label = tk.Label(
            self.root, textvariable=self.speech_var, font=("Segoe UI", 9, "bold"),
            fg="#5C4A3A", bg="#FFF6EE", padx=10, pady=4, wraplength=280, justify="center"
        )
        # place as a small floating label at bottom; hide when empty
        self.speech_label.place(relx=0.5, rely=0.96, anchor="s")
        self._speech_hide_job: str | None = None

        # Drag bindings
        for widget in (self.canvas, self.speech_label):
            widget.bind("<ButtonPress-1>", self._start_drag)
            widget.bind("<B1-Motion>", self._on_drag)
            widget.bind("<Double-Button-1>", lambda _e: self._toggle_panel())
            widget.bind("<Button-3>", self._show_menu)

    def _build_menu(self) -> None:
        self.menu = tk.Menu(self.root, tearoff=0)
        self.menu.add_command(label="Open panel", command=self._show_panel)
        self.menu.add_command(label="Hide panel", command=self._hide_panel)
        self.menu.add_separator()

        self.pets_menu = tk.Menu(self.menu, tearoff=0)
        for i, p in enumerate(self.pets):
            self.pets_menu.add_command(label=f"{self._species_emoji(p.species)} {p.display_name} ({p.species})",
                                       command=lambda idx=i: self._select_pet(idx))
        self.menu.add_cascade(label="Choose pet", menu=self.pets_menu)

        self.skills_menu = tk.Menu(self.menu, tearoff=0)
        self.menu.add_cascade(label="Skills", menu=self.skills_menu)

        quick = tk.Menu(self.menu, tearoff=0)
        quick.add_command(label="🍪 Feed treat", command=self.feed_treat)
        quick.add_command(label="🫧 Pet", command=self.pet_pet)
        quick.add_command(label="🎲 Surprise", command=self.surprise)
        quick.add_command(label="✏️ Rename pet", command=self.rename_pet)
        quick.add_command(label="⏰ Quick reminder (10 min water)", command=self.quick_water_reminder)
        self.menu.add_cascade(label="Quick actions", menu=quick)

        self.menu.add_separator()
        self.menu.add_command(label="Toggle mini size", command=self.toggle_mini)
        self.menu.add_command(label="Center on screen", command=self._position_default)
        self.menu.add_separator()
        self.menu.add_command(label="Exit", command=self.root.destroy)

    def _rebuild_skills_menu(self) -> None:
        self.skills_menu.delete(0, "end")
        for skill in self.pet.skills:
            self.skills_menu.add_command(label=f"{skill.emoji} {skill.label}", command=lambda s=skill: self.do_skill(s))

    def _show_menu(self, event: tk.Event) -> None:  # type: ignore[type-arg]
        try:
            self.menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.menu.grab_release()

    # ---- panel -----------------------------------------------------------

    def _build_panel(self) -> None:
        if self.panel is not None and self.panel.winfo_exists():
            return
        panel = tk.Toplevel(self.root)
        panel.title("Pet Desk")
        panel.geometry("390x620+160+140")
        panel.configure(bg="#F7F1EA")
        panel.resizable(False, False)
        panel.protocol("WM_DELETE_WINDOW", self._hide_panel)
        icon = resource_path("pet_icon.ico")
        if icon.exists():
            try:
                panel.iconbitmap(str(icon))
            except Exception:
                pass
        self.panel = panel

        header = tk.Frame(panel, bg="#F7F1EA")
        header.pack(fill="x", padx=16, pady=(14, 6))
        tk.Label(header, text="Pet Desk", font=("Georgia", 20, "bold"), fg="#4A372D", bg="#F7F1EA").pack(anchor="w")
        self.panel_sub = tk.Label(header, text="", font=("Segoe UI", 9), fg="#7A6A5E", bg="#F7F1EA")
        self.panel_sub.pack(anchor="w")

        # stats card
        stats = tk.Frame(panel, bg="#FFF9F4", highlightthickness=1, highlightbackground="#E8DDD2")
        stats.pack(fill="x", padx=16, pady=6)
        tk.Label(stats, text="Your pet", font=("Segoe UI", 11, "bold"), fg="#4A372D", bg="#FFF9F4").pack(anchor="w", padx=12, pady=(10, 2))
        self.panel_pet_label = tk.Label(stats, text="", font=("Segoe UI", 10), fg="#5C4A3A", bg="#FFF9F4")
        self.panel_pet_label.pack(anchor="w", padx=12)
        self.mood_label = tk.Label(stats, text="", font=("Segoe UI", 9, "bold"), fg="#5A7A52", bg="#EAF3E6", padx=10, pady=3)
        self.mood_label.pack(anchor="w", padx=12, pady=(6, 8))
        self.energy_row = self._stat_row(stats, "Energy", "#F2C94C")
        self.affection_row = self._stat_row(stats, "Affection", "#F29CAB")
        tk.Frame(stats, height=8, bg="#FFF9F4").pack()

        # skills
        skills_card = tk.Frame(panel, bg="#FFF9F4", highlightthickness=1, highlightbackground="#E8DDD2")
        skills_card.pack(fill="x", padx=16, pady=6)
        tk.Label(skills_card, text="Skills", font=("Segoe UI", 11, "bold"), fg="#4A372D", bg="#FFF9F4").pack(anchor="w", padx=12, pady=(10, 4))
        self.skills_wrap = tk.Frame(skills_card, bg="#FFF9F4")
        self.skills_wrap.pack(fill="x", padx=10, pady=(0, 10))

        # ask
        ask = tk.Frame(panel, bg="#FFF9F4", highlightthickness=1, highlightbackground="#E8DDD2")
        ask.pack(fill="x", padx=16, pady=6)
        tk.Label(ask, text="Need a hand?", font=("Segoe UI", 11, "bold"), fg="#4A372D", bg="#FFF9F4").pack(anchor="w", padx=12, pady=(10, 2))
        tk.Label(ask, text="Ask for a break, water, focus tip, or just say hi.", font=("Segoe UI", 9), fg="#7A6A5E", bg="#FFF9F4").pack(anchor="w", padx=12)
        ask_row = tk.Frame(ask, bg="#FFF9F4")
        ask_row.pack(fill="x", padx=12, pady=(8, 10))
        self.ask_entry = tk.Entry(ask_row, font=("Segoe UI", 10), relief="solid", bd=1)
        self.ask_entry.pack(side="left", fill="x", expand=True, ipady=4)
        self.ask_entry.bind("<Return>", lambda _e: self.ask_pet())
        tk.Button(ask_row, text="Ask", command=self.ask_pet, font=("Segoe UI", 9, "bold"),
                  relief="flat", bg="#EBD9C8", fg="#4A372D", padx=10, pady=4).pack(side="left", padx=(6, 0))

        # reminders
        rem = tk.Frame(panel, bg="#FFF9F4", highlightthickness=1, highlightbackground="#E8DDD2")
        rem.pack(fill="both", expand=True, padx=16, pady=6)
        tk.Label(rem, text="Reminders", font=("Segoe UI", 11, "bold"), fg="#4A372D", bg="#FFF9F4").pack(anchor="w", padx=12, pady=(10, 2))
        rem_row = tk.Frame(rem, bg="#FFF9F4")
        rem_row.pack(fill="x", padx=12, pady=6)
        self.reminder_entry = tk.Entry(rem_row, font=("Segoe UI", 10), relief="solid", bd=1)
        self.reminder_entry.pack(side="left", fill="x", expand=True, ipady=4)
        self.reminder_entry.insert(0, "Drink some water")
        self.minutes_var = tk.StringVar(value="10")
        tk.Label(rem_row, text="min", font=("Segoe UI", 9), fg="#7A6A5E", bg="#FFF9F4").pack(side="left", padx=(6, 2))
        tk.Spinbox(rem_row, from_=1, to=240, width=4, textvariable=self.minutes_var, font=("Segoe UI", 9)).pack(side="left")
        tk.Button(rem, text="+ Add reminder", command=self.add_reminder, font=("Segoe UI", 9),
                  relief="flat", bg="#F2E6DA", fg="#4A372D", padx=10, pady=4).pack(anchor="w", padx=12, pady=(0, 6))
        self.reminders_list = tk.Listbox(rem, height=5, font=("Segoe UI", 9), bd=0, highlightthickness=1,
                                         highlightbackground="#ECDDD0", selectbackground="#F2DCCB", activestyle="none")
        self.reminders_list.pack(fill="both", expand=True, padx=12, pady=(0, 6))
        rem_actions = tk.Frame(rem, bg="#FFF9F4")
        rem_actions.pack(fill="x", padx=12, pady=(0, 10))
        tk.Button(rem_actions, text="Mark done", command=self.mark_reminder_done,
                  font=("Segoe UI", 9), relief="flat", bg="#F0E6DC", fg="#5C4A3A", padx=8, pady=3).pack(side="left")
        tk.Button(rem_actions, text="Clear done", command=self.clear_done_reminders,
                  font=("Segoe UI", 9), relief="flat", bg="#F0E6DC", fg="#5C4A3A", padx=8, pady=3).pack(side="left", padx=6)

        footer = tk.Label(panel, text="Tip: drag the pet around your desktop. Double-click to open/close this panel.",
                          font=("Segoe UI", 8), fg="#8A7A6E", bg="#F7F1EA", wraplength=340, justify="center")
        footer.pack(side="bottom", pady=(0, 10))

        self._refresh_panel()

    def _show_panel(self) -> None:
        if self.panel is None or not self.panel.winfo_exists():
            self._build_panel()
        assert self.panel is not None
        self.panel.deiconify()
        self.panel.lift()
        self._refresh_panel()

    def _hide_panel(self) -> None:
        if self.panel is not None and self.panel.winfo_exists():
            self.panel.withdraw()

    def _toggle_panel(self) -> None:
        if self.panel is None or not self.panel.winfo_exists() or not self.panel.winfo_viewable():
            self._show_panel()
        else:
            self._hide_panel()

    def _stat_row(self, parent: tk.Widget, label: str, color: str) -> tk.Canvas:
        row = tk.Frame(parent, bg="#FFF9F4")
        row.pack(fill="x", padx=12, pady=3)
        tk.Label(row, text=label, font=("Segoe UI", 9), fg="#6A5A50", bg="#FFF9F4", width=10, anchor="w").pack(side="left")
        bar = tk.Canvas(row, width=220, height=10, bg="#EFE6DD", highlightthickness=0)
        bar.pack(side="left", fill="x", expand=True)
        bar._bar_color = color  # type: ignore[attr-defined]
        return bar

    def _set_bar(self, bar: tk.Canvas, value: int) -> None:
        bar.delete("all")
        value = max(0, min(100, int(value)))
        w = int(bar.winfo_width() or bar["width"])
        h = int(bar.winfo_height() or bar["height"])
        bar.create_rectangle(0, 0, w, h, fill="#EFE6DD", outline="")
        fill_w = int(w * (value / 100.0))
        color = getattr(bar, "_bar_color", "#C9A27E")
        if fill_w > 0:
            bar.create_rectangle(0, 0, fill_w, h, fill=color, outline="")

    def _refresh_panel(self) -> None:
        if self.panel is None or not self.panel.winfo_exists():
            return
        p = self.pet
        self.panel_sub.config(text="your cozy desktop companion")
        self.panel_pet_label.config(text=f"{self._species_emoji(p.species)} {p.display_name}  ·  {p.species.title()}  ·  {p.personality}")
        self._refresh_stats()
        self._rebuild_panel_skills()

    def _rebuild_panel_skills(self) -> None:
        if self.panel is None or not self.panel.winfo_exists():
            return
        for w in self.skills_wrap.winfo_children():
            w.destroy()
        for i, skill in enumerate(self.pet.skills):
            b = tk.Button(self.skills_wrap, text=f"{skill.emoji} {skill.label}", font=("Segoe UI", 9),
                          relief="flat", bg="#F7EFE7", fg="#4A372D", activebackground="#ECDDD0",
                          padx=8, pady=4, cursor="hand2", command=lambda s=skill: self.do_skill(s))
            b.grid(row=i // 2, column=i % 2, sticky="ew", padx=4, pady=3)
        self.skills_wrap.grid_columnconfigure(0, weight=1)
        self.skills_wrap.grid_columnconfigure(1, weight=1)

    # ---- helpers / state -------------------------------------------------

    def _species_emoji(self, species: str) -> str:
        return {"cat": "🐱", "dog": "🐶", "bunny": "🐰", "panda": "🐼", "fox": "🦊", "bear": "🐻"}.get(species, "🐾")

    def _set_status(self, text: str) -> None:
        self.speech_var.set(text)
        self.speech_label.place(relx=0.5, rely=0.96, anchor="s")
        if self._speech_hide_job is not None:
            try:
                self.root.after_cancel(self._speech_hide_job)
            except Exception:
                pass
        # hide long messages after a while so the pet stays clean on desktop
        self._speech_hide_job = self.root.after(7000, lambda: self.speech_var.set(""))

    def _refresh_stats(self) -> None:
        hour = datetime.now().hour
        sleepy = hour >= 22 or hour < 7
        if sleepy and self.artist.action != "sleep":
            mood = "Sleepy"
        elif self.energy < 25:
            mood = "Tired"
        elif self.affection > 75:
            mood = "Loved"
        elif self.affection > 50:
            mood = "Happy"
        else:
            mood = "Curious"
        if self.panel is not None and self.panel.winfo_exists():
            self.mood_label.config(text=f"  {mood}  ")
            self.root.after(10, lambda: self._set_bar(self.energy_row, self.energy))
            self.root.after(10, lambda: self._set_bar(self.affection_row, self.affection))

    def _bump(self, energy: int = 0, affection: int = 0) -> None:
        self.energy = max(0, min(100, self.energy + energy))
        self.affection = max(0, min(100, self.affection + affection))
        self.last_interaction = time.time()
        self._refresh_stats()

    def _select_pet(self, index: int, announce: bool = True) -> None:
        self.current_pet_index = index % len(self.pets)
        p = self.pet
        self.artist.pet = p
        self._rebuild_skills_menu()
        self._refresh_panel()
        self.artist.draw()
        if announce:
            self._set_status(f"{self._species_emoji(p.species)} {p.display_name} is here! ({p.personality})")

    # ---- actions ---------------------------------------------------------

    def do_skill(self, skill: Skill) -> None:
        p = self.pet
        duration = 3.0
        name = skill.name
        if name == "nap":
            self.artist.action = "sleep"
            self._bump(energy=+12, affection=+2)
            self._set_status(f"{p.display_name} curls up for a cozy nap. 😴")
        elif name == "sit":
            self.artist.action = "sit"
            self._bump(energy=-1, affection=+3)
            self._set_status(f"{p.display_name} sits politely. So cute!")
        elif name == "high_five":
            self.artist.action = "high_five"
            self._bump(energy=-2, affection=+5)
            self._set_status(f"{p.display_name} gives you a big high five! 🖐️")
        elif name == "stretch":
            self.artist.action = "stretch"
            self._bump(energy=+5, affection=+1)
            self._set_status(f"{p.display_name} does a big stretch.")
        elif name == "spin":
            self.artist.action = "spin"
            self._bump(energy=-4, affection=+4)
            self._set_status(f"{p.display_name} spins around happily!")
        elif name == "dance":
            self.artist.action = "dance"
            self._bump(energy=-5, affection=+5)
            self._set_status(f"{p.display_name} does a cute little dance! 🎵")
        elif name == "pounce":
            self.artist.action = "pounce"
            self._bump(energy=-5, affection=+4)
            self._set_status(f"{p.display_name} pounces playfully!")
        elif name == "hop":
            self.artist.action = "hop"
            self._bump(energy=-4, affection=+4)
            self._set_status(f"{p.display_name} hops around with joy!")
        elif name == "fetch":
            self.artist.action = "fetch"
            self._bump(energy=-6, affection=+6)
            self._set_status(f"{p.display_name} chases the ball and brings it back! 🎾")
        elif name == "meow":
            self.artist.action = "meow"
            self._bump(energy=-1, affection=+3)
            self._set_status(f"{p.display_name} says: meow~")
        elif name == "bark":
            self.artist.action = "bark"
            self._bump(energy=-2, affection=+3)
            self._set_status(f"{p.display_name} says: woof!")
        elif name == "howl":
            self.artist.action = "howl"
            self._bump(energy=-2, affection=+3)
            self._set_status(f"{p.display_name} lets out a tiny howl.")
        elif name == "eat_bamboo":
            self.artist.action = "eat_bamboo"
            self._bump(energy=+8, affection=+2)
            self._set_status(f"{p.display_name} munches on some bamboo. 🎋")
        elif name == "roll_over":
            self.artist.action = "roll_over"
            self._bump(energy=-3, affection=+6)
            self._set_status(f"{p.display_name} rolls over! Belly rub time.")
        elif name in ("snuggle", "cuddle"):
            self.artist.action = "sit"
            self._bump(energy=+2, affection=+7)
            self._set_status(f"{p.display_name} snuggles up close. 🤍")
        elif name == "wave":
            self.artist.action = "wave"
            self._bump(energy=-1, affection=+3)
            self._set_status(f"{p.display_name} waves a fluffy paw at you!")
        elif name == "sneak":
            self.artist.action = "sneak"
            self._bump(energy=-3, affection=+3)
            self._set_status(f"{p.display_name} sneaks around... very stealthy.")
        elif name == "wiggle_ears":
            self.artist.action = "sit"
            self._bump(energy=-1, affection=+4)
            self._set_status(f"{p.display_name} wiggles those adorable ears!")
        elif name == "groom":
            self.artist.action = "groom"
            self._bump(energy=-1, affection=+3)
            self._set_status(f"{p.display_name} does a cute little groom. ✨")
        elif name == "yawn":
            self.artist.action = "yawn"
            self._bump(energy=+4, affection=+1)
            self._set_status(f"{p.display_name} lets out a big sleepy yawn.")
        else:
            self.artist.action = "sit"
            self._bump(affection=+2)
            self._set_status(f"{p.display_name} does {skill.label.lower()}!")
        self.artist.action_until = time.time() + duration
        self.artist.draw()

    def feed_treat(self) -> None:
        self._bump(energy=+10, affection=+5)
        self.artist.action = "sit"
        self.artist.action_until = time.time() + 2.0
        self._set_status(f"You gave {self.pet.display_name} a treat! Yum! 🍪")
        self.artist.draw()

    def pet_pet(self) -> None:
        self._bump(energy=+1, affection=+8)
        self.artist.action = "sit"
        self.artist.action_until = time.time() + 2.0
        self._set_status(f"{self.pet.display_name} loves the pets. ♡")
        self.artist.draw()

    def surprise(self) -> None:
        skill = random.choice(self.pet.skills)
        self._set_status(f"Surprise: {skill.label}!")
        self.root.after(350, lambda s=skill: self.do_skill(s))

    def rename_pet(self) -> None:
        new_name = simpledialog.askstring("Rename pet", f"New name for {self.pet.display_name}:", parent=self.root)
        if not new_name:
            return
        new_name = new_name.strip()[:18]
        if not new_name:
            return
        self.pet.display_name = new_name
        self._refresh_panel()
        self._set_status(f"Your pet is now called {new_name}!")

    def toggle_mini(self) -> None:
        self._mini_mode = not self._mini_mode
        if self._mini_mode:
            self.canvas.config(width=240, height=220)
            self.root.geometry("240x260")
        else:
            self.canvas.config(width=360, height=320)
            self.root.geometry("360x360")
        self.artist.draw()

    # ---- drag ------------------------------------------------------------

    def _start_drag(self, event: tk.Event) -> None:  # type: ignore[type-arg]
        self._drag_dx = event.x_root - self.root.winfo_x()
        self._drag_dy = event.y_root - self.root.winfo_y()

    def _on_drag(self, event: tk.Event) -> None:  # type: ignore[type-arg]
        x = event.x_root - self._drag_dx
        y = event.y_root - self._drag_dy
        self.root.geometry(f"+{x}+{y}")

    # ---- ask / reminders -------------------------------------------------

    def ask_pet(self) -> None:
        if self.panel is None or not self.panel.winfo_exists():
            return
        text = self.ask_entry.get().strip()
        if not text:
            return
        self.ask_entry.delete(0, "end")
        reply = self._local_reply(text)
        self._set_status(reply)
        self.artist.action = "sit"
        self.artist.action_until = time.time() + 2.0
        self._bump(affection=+1)
        self.artist.draw()

    def _local_reply(self, text: str) -> str:
        t = text.lower()
        name = self.pet.display_name
        if any(k in t for k in ["stretch", "διάλειμμα", "break", "ξεκούρα"]):
            return f"{name}: stand up, roll your shoulders, and take 3 slow breaths. 🙆"
        if any(k in t for k in ["water", "νερό", "drink", "πιω"]):
            return f"{name}: a sip of water would be perfect right now. 💧"
        if any(k in t for k in ["focus", "συγκέντρωση", "work", "δουλειά"]):
            return f"{name}: try a 25-minute focus sprint, then a 5-minute break."
        if any(k in t for k in ["tired", "κουρα", "sleep", "ύπνο"]):
            return f"{name}: you look tired. A short rest might help."
        if any(k in t for k in ["hello", "hi", "γεια", "hey"]):
            return f"{name} says hi! Ready for a cozy work session together."
        if "remind" in t or "υπενθύ" in t:
            return f"{name}: use the Reminders box in the panel and I'll nudge you."
        if len(text) > 80:
            text = text[:77] + "..."
        return f"{name} heard: “{text}”. I'm here to keep you company while you work!"

    def add_reminder(self) -> None:
        if self.panel is None or not self.panel.winfo_exists():
            return
        text = self.reminder_entry.get().strip()
        if not text:
            messagebox.showinfo("Reminder", "Type a reminder first.", parent=self.panel)
            return
        try:
            minutes = int(self.minutes_var.get())
        except ValueError:
            minutes = 10
        minutes = max(1, min(240, minutes))
        self.reminders.append(Reminder(text=text, due_at=time.time() + minutes * 60))
        self.reminder_entry.delete(0, "end")
        self._refresh_reminders()
        self._set_status(f"I'll remind you: \"{text}\" in {minutes} min.")

    def quick_water_reminder(self) -> None:
        self.reminders.append(Reminder(text="Drink some water", due_at=time.time() + 10 * 60))
        self._refresh_reminders()
        self._set_status("Water reminder set for 10 minutes. 💧")

    def _refresh_reminders(self) -> None:
        if self.panel is None or not self.panel.winfo_exists():
            return
        self.reminders_list.delete(0, "end")
        now = time.time()
        ordered = sorted(self.reminders, key=lambda r: (r.done, r.due_at))
        for r in ordered:
            remaining = int((r.due_at - now) / 60)
            if r.done:
                label = f"✓ {r.text}"
            elif remaining <= 0:
                label = f"• {r.text} (due now)"
            else:
                label = f"• {r.text} (in {remaining}m)"
            self.reminders_list.insert("end", label)

    def _selected_reminder_index(self) -> int | None:
        if self.panel is None or not self.panel.winfo_exists():
            return None
        sel = self.reminders_list.curselection()
        if not sel:
            return None
        ordered = sorted(list(range(len(self.reminders))), key=lambda i: (self.reminders[i].done, self.reminders[i].due_at))
        pos = sel[0]
        if 0 <= pos < len(ordered):
            return ordered[pos]
        return None

    def mark_reminder_done(self) -> None:
        idx = self._selected_reminder_index()
        if idx is None:
            return
        self.reminders[idx].done = True
        self._refresh_reminders()
        self._set_status("Nice! Reminder marked as done.")

    def clear_done_reminders(self) -> None:
        self.reminders = [r for r in self.reminders if not r.done]
        self._refresh_reminders()

    def _check_reminders(self) -> None:
        now = time.time()
        fired = False
        for r in self.reminders:
            if (not r.done) and r.due_at <= now:
                r.done = True
                fired = True
                self._set_status(f"⏰ Reminder: {r.text}")
                self.artist.action = "wave"
                self.artist.action_until = time.time() + 3.0
                try:
                    self.root.bell()
                except Exception:
                    pass
                messagebox.showinfo("Pet Desk reminder", f"{self.pet.display_name} reminds you:\n\n{r.text}")
        if fired:
            self._refresh_reminders()

    # ---- loop ------------------------------------------------------------

    def _tick(self) -> None:
        self._tick_count += 1
        now = time.time()

        # blink
        if not self._blink_state and now >= self._next_blink:
            self._blink_state = True
            self._next_unblink = now + 0.14
            self._next_blink = now + random.uniform(2.0, 5.0)
        elif self._blink_state and now >= self._next_unblink:
            self._blink_state = False
        self.artist.blink = self._blink_state

        # gentle bob
        self._float_phase += 0.12
        self.artist.bob = (1.5 * (1 + math.sin(self._float_phase))) - 1.5

        # gentle stat decay
        if self._tick_count % 300 == 0:
            self.energy = max(0, self.energy - 1)
            if now - self.last_interaction > 120:
                self.affection = max(0, self.affection - 1)
            self._refresh_stats()

        # reminders
        if self._tick_count % 50 == 0:
            self._check_reminders()
            self._refresh_reminders()

        self.artist.draw()
        self.root.after(self.TICK_MS, self._tick)


def main() -> None:
    root = tk.Tk()
    try:
        root.iconname("Pet Desk")
    except Exception:
        pass
    app = PetDeskApp(root)

    # If launched as --panel-only (debug), show panel immediately.
    if "--panel" in sys.argv:
        app._show_panel()

    root.mainloop()


if __name__ == "__main__":
    main()

