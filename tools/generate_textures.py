#!/usr/bin/env python3
"""
TierForge RPG Expansion v6.0.0 — Palette-Driven Pixel-Art Texture Generator
Generates clean, high-silhouette, 3-4 shade pixel-art sprites WITHOUT baked cel-shade outlines.
- 32x32 px: Swords, Pickaxes, Axe, Shovel, Fishing Rods, Shields, Armor icons, Scanners, Guidebook
- 16x16 px: Ingots, Crystals, Materials, Rings, Modules, Rare Ore Blocks
- 64x32 px: Armor wear layers (layer_1 & layer_2) for Bronzeguard, Runeplate, Aetherbound

Any generated PNG can be replaced with hand-drawn pixel art directly in
src/main/resources/assets/tierforge/textures/ without touching Java or JSON models.
"""
import os
import math
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEX = os.path.join(ROOT, "src/main/resources/assets/tierforge/textures")
ITEM_TEX = os.path.join(TEX, "item")
BLOCK_TEX = os.path.join(TEX, "block")
ARMOR_TEX = os.path.join(TEX, "models/armor")
GUI_TEX = os.path.join(TEX, "gui")

for d in (ITEM_TEX, BLOCK_TEX, ARMOR_TEX, GUI_TEX):
    os.makedirs(d, exist_ok=True)


def hex_rgba(h, a=255):
    return ((h >> 16) & 255, (h >> 8) & 255, h & 255, a)


def mix(c1, c2, t):
    return tuple(int(c1[i] * (1 - t) + c2[i] * t) for i in range(3)) + (255,)


def shade_palette(base_hex):
    """Creates a clean 4-tone limited pixel-art ramp (no pitch-black cartoon outline)."""
    b = hex_rgba(base_hex)
    dark = mix(b, (26, 22, 34, 255), 0.52)
    mid = b
    light = mix(b, (245, 248, 255, 255), 0.36)
    hi = mix(b, (255, 255, 255, 255), 0.72)
    return dark, mid, light, hi


WOOD_D, WOOD_M, WOOD_L, WOOD_H = shade_palette(0x8C5A3C)
DARKWOOD_D, DARKWOOD_M, DARKWOOD_L, DARKWOOD_H = shade_palette(0x4E342E)
GOLD_D, GOLD_M, GOLD_L, GOLD_H = shade_palette(0xE8B949)
STEEL_D, STEEL_M, STEEL_L, STEEL_H = shade_palette(0x9BA7B8)
BRONZE_D, BRONZE_M, BRONZE_L, BRONZE_H = shade_palette(0xC97D45)


def put(px, w, h, x, y, col):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col


def draw_diag_line(px, w, h, x0, y0, x1, y1, col, thick=1):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(steps + 1):
        t = i / steps
        x = int(round(x0 + (x1 - x0) * t))
        y = int(round(y0 + (y1 - y0) * t))
        for dx in range(-thick + 1, thick):
            for dy in range(-thick + 1, thick):
                if abs(dx) + abs(dy) <= thick:
                    put(px, w, h, x + dx, y + dy, col)


def save_img(img, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save(path, "PNG")


# =========================================================================
# 1. SWORDS (32x32) — Long slender blade, gradient body, ornate guard, gem
# =========================================================================
def make_sword(filename, blade_base, blade_tip, guard_hex, gem_hex, tier=3):
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()
    bd, bm, bl, bh = shade_palette(blade_base)
    td, tm, tl, th = shade_palette(blade_tip)
    gd, gm, gl, gh = shade_palette(guard_hex)
    jd, jm, jl, jh = shade_palette(gem_hex)

    # Pommel (bottom-left: x=2..5, y=26..29)
    for x in range(2, 6):
        for y in range(26, 30):
            if (x - 3.5) ** 2 + (y - 27.5) ** 2 <= 3.5:
                put(px, 32, 32, x, y, gd if y > 27 else gl)
    put(px, 32, 32, 3, 27, jh)

    # Grip (x=4..9, y=22..27)
    for i in range(6):
        gx, gy = 4 + i, 27 - i
        put(px, 32, 32, gx, gy, DARKWOOD_M)
        put(px, 32, 32, gx + 1, gy, DARKWOOD_D)
        put(px, 32, 32, gx, gy - 1, DARKWOOD_L if i % 2 == 0 else DARKWOOD_M)

    # Crossguard (centered around 10,21 extending perpendicular)
    guard_span = 5 if tier >= 5 else 4
    for d in range(-guard_span, guard_span + 1):
        cx, cy = 10 + d, 21 + d
        col = gh if abs(d) <= 1 else (gl if d < 0 else gd)
        put(px, 32, 32, cx, cy, col)
        put(px, 32, 32, cx + 1, cy, gm)
        put(px, 32, 32, cx, cy - 1, gl if d <= 0 else gm)
        if tier >= 5 and abs(d) == guard_span:
            # Winged guard tips
            put(px, 32, 32, cx + (1 if d < 0 else 0), cy - 1, gh)

    # Guard jewel
    put(px, 32, 32, 10, 21, jm)
    put(px, 32, 32, 10, 20, jh)
    put(px, 32, 32, 11, 21, jd)

    # Long slender tapered blade (from 11,20 up to 30,1)
    length = 19
    for i in range(length):
        t = i / max(1, length - 1)
        bx, by = 11 + i, 20 - i
        # Gradient from blade_tip (light lavender/ice near core) to blade_base (deep violet/steel)
        c_mid = mix(tm, bm, t * 0.85)
        c_light = mix(tl, bl, t * 0.75)
        c_dark = mix(td, bd, t * 0.90)
        c_hi = mix(th, bh, t * 0.6)

        if i < length - 2:
            # Fuller / bright core
            put(px, 32, 32, bx, by, c_hi if i % 3 == 0 else c_light)
            # Upper-left bevel (bright edge)
            put(px, 32, 32, bx - 1, by, c_light)
            put(px, 32, 32, bx, by - 1, c_hi if i > 3 else c_light)
            # Lower-right bevel (shaded edge)
            put(px, 32, 32, bx + 1, by, c_dark)
            put(px, 32, 32, bx, by + 1, c_mid)
            if i < 11 and tier >= 5:
                put(px, 32, 32, bx - 1, by - 1, c_mid)
                put(px, 32, 32, bx + 1, by + 1, c_dark)
        elif i == length - 2:
            put(px, 32, 32, bx, by, c_hi)
            put(px, 32, 32, bx - 1, by, c_light)
            put(px, 32, 32, bx, by + 1, c_dark)
        else:
            # Sharp tip
            put(px, 32, 32, bx, by, c_hi)
            put(px, 32, 32, bx + 1, by - 1, c_hi)

    # Arcane rune glow pixels along fuller for high tier
    if tier >= 3:
        for k in (4, 8, 12):
            put(px, 32, 32, 11 + k, 20 - k, jh if k == 4 else jl)

    save_img(img, os.path.join(ITEM_TEX, filename))


# =========================================================================
# 2. PICKAXES (32x32) — Tier-escalating silhouette + bright gem core
# =========================================================================
def make_pickaxe(filename, head_hex, accent_hex, tier=1):
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()
    hd, hm, hl, hh = shade_palette(head_hex)
    ad, am, al, ah = shade_palette(accent_hex)
    wd, wm, wl, wh = (DARKWOOD_D, DARKWOOD_M, DARKWOOD_L, DARKWOOD_H) if tier >= 4 else (WOOD_D, WOOD_M, WOOD_L, WOOD_H)

    # Diagonal handle from (4,27) to (22,9)
    for i in range(19):
        hx, hy = 4 + i, 27 - i
        put(px, 32, 32, hx, hy, wm)
        put(px, 32, 32, hx + 1, hy, wd)
        put(px, 32, 32, hx, hy - 1, wl)
    # Grip wrapping & pommel
    put(px, 32, 32, 3, 28, ad)
    put(px, 32, 32, 4, 28, am)
    put(px, 32, 32, 3, 27, al)

    # Curved pickaxe head centered at (21,10)
    span = 7 + min(3, tier // 2)
    # Upper-left prong: going from (21,10) towards (10,3) -> (7,7)
    upper_pts = [
        (20, 9), (19, 8), (18, 7), (16, 6), (14, 5), (12, 5), (10, 6), (8, 7), (6, 9)
    ]
    lower_pts = [
        (22, 11), (23, 12), (24, 13), (25, 15), (26, 17), (26, 19), (25, 21), (24, 23), (22, 25)
    ]
    max_pts = min(len(upper_pts), 6 + tier // 2)

    for idx in range(max_pts):
        ux, uy = upper_pts[idx]
        lx, ly = lower_pts[idx]
        thick = 2 if idx < max_pts - 2 else 1
        col_u = hh if idx == max_pts - 1 else (hl if idx % 2 == 0 else hm)
        col_l = hh if idx == max_pts - 1 else (hm if idx % 2 == 0 else hd)
        for dx in range(-thick + 1, thick + 1):
            for dy in range(-thick + 1, thick + 1):
                if abs(dx) + abs(dy) <= thick:
                    put(px, 32, 32, ux + dx, uy + dy, col_u if dy <= 0 else hd)
                    put(px, 32, 32, lx + dx, ly + dy, col_l if dx <= 0 else hd)

    # Tier 5-6 rear crystalline flanges / drill fins
    if tier >= 5:
        for (fx, fy) in [(23, 7), (24, 6), (25, 7), (24, 8), (25, 8)]:
            put(px, 32, 32, fx, fy, al if fy < 8 else am)
        put(px, 32, 32, 25, 6, ah)

    # Central socket collar + bright jewel
    for dx in range(-2, 3):
        for dy in range(-2, 3):
            if abs(dx) + abs(dy) <= 2:
                put(px, 32, 32, 21 + dx, 10 + dy, hm if dx + dy <= 0 else hd)
    put(px, 32, 32, 21, 10, am)
    put(px, 32, 32, 20, 9, ah)
    put(px, 32, 32, 22, 10, ad)
    put(px, 32, 32, 21, 9, al)

    save_img(img, os.path.join(ITEM_TEX, filename))


# =========================================================================
# 3. AXE & SHOVEL (32x32)
# =========================================================================
def make_axe(filename, head_hex, gem_hex):
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()
    hd, hm, hl, hh = shade_palette(head_hex)
    jd, jm, jl, jh = shade_palette(gem_hex)

    # Handle
    for i in range(21):
        hx, hy = 4 + i, 27 - i
        put(px, 32, 32, hx, hy, WOOD_M)
        put(px, 32, 32, hx + 1, hy, WOOD_D)
        put(px, 32, 32, hx, hy - 1, WOOD_L)

    # Broad curved axe blade on upper-left side of head
    for y in range(4, 18):
        for x in range(11, 24):
            dx = x - 21
            dy = y - 10
            dist = math.hypot(dx, dy)
            if 2.0 <= dist <= 9.5 and dx <= 2 and dy >= -6 and (dx + dy * 0.7) <= 3.2:
                if dist >= 8.0:
                    col = hh
                elif dy < 0:
                    col = hl
                elif dx < -3:
                    col = hm
                else:
                    col = hd
                put(px, 32, 32, x, y, col)

    # Socket & Emerald gem
    for dx in range(-1, 2):
        for dy in range(-1, 2):
            put(px, 32, 32, 21 + dx, 10 + dy, GOLD_M if dx <= 0 else GOLD_D)
    put(px, 32, 32, 19, 10, jm)
    put(px, 32, 32, 18, 9, jh)
    save_img(img, os.path.join(ITEM_TEX, filename))


def make_shovel(filename, head_hex, gem_hex):
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()
    hd, hm, hl, hh = shade_palette(head_hex)
    jd, jm, jl, jh = shade_palette(gem_hex)

    # Handle
    for i in range(17):
        hx, hy = 4 + i, 27 - i
        put(px, 32, 32, hx, hy, WOOD_M)
        put(px, 32, 32, hx + 1, hy, WOOD_D)
        put(px, 32, 32, hx, hy - 1, WOOD_L)

    # Spade blade at top-right (18..29, 2..13)
    for y in range(2, 14):
        for x in range(18, 30):
            u = (x - 19) - (12 - y)
            v = (x - 19) + (12 - y)
            if 0 <= v <= 16 and abs(u) <= (5.5 - abs(v - 7) * 0.45):
                col = hh if v >= 13 else (hl if u < 0 else (hm if u < 2 else hd))
                put(px, 32, 32, x, y, col)

    put(px, 32, 32, 21, 10, jm)
    put(px, 32, 32, 22, 9, jh)
    save_img(img, os.path.join(ITEM_TEX, filename))


# =========================================================================
# 4. FISHING RODS (32x32)
# =========================================================================
def make_rod(filename, rod_hex, gem_hex, tier=2):
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()
    rd, rm, rl, rh = shade_palette(rod_hex)
    jd, jm, jl, jh = shade_palette(gem_hex)

    # Curved rod shaft from (4,28) to (26,4)
    pts = []
    for i in range(24):
        t = i / 23.0
        x = int(round(4 + 22 * t))
        y = int(round(28 - 24 * (t ** 0.85)))
        pts.append((x, y))
        put(px, 32, 32, x, y, rl if i > 10 else WOOD_M)
        put(px, 32, 32, x + 1, y, rd if i > 10 else WOOD_D)
        if i < 6:
            put(px, 32, 32, x, y - 1, WOOD_L)

    # Reel near grip (10,23)
    for dx in range(-2, 3):
        for dy in range(-2, 3):
            if dx * dx + dy * dy <= 4:
                put(px, 32, 32, 11 + dx, 23 + dy, GOLD_M if dy <= 0 else GOLD_D)
    put(px, 32, 32, 11, 23, jh)

    # Fishing line hanging from tip (26,4) down to (26,22)
    for y in range(5, 22):
        put(px, 32, 32, 26, y, (215, 235, 245, 220))
    # Glowing bobber & hook
    for dx in range(-1, 2):
        for dy in range(-1, 2):
            put(px, 32, 32, 26 + dx, 22 + dy, jm if dy >= 0 else jh)
    put(px, 32, 32, 26, 25, STEEL_L)
    put(px, 32, 32, 25, 26, STEEL_H)
    put(px, 32, 32, 24, 25, STEEL_M)
    if tier >= 5:
        # Sovereign crest rings along rod
        for rx, ry in [(15, 16), (20, 10), (25, 5)]:
            put(px, 32, 32, rx, ry - 1, jh)
            put(px, 32, 32, rx + 1, ry + 1, jm)

    save_img(img, os.path.join(ITEM_TEX, filename))


# =========================================================================
# 5. MODULE OVERLAY LAYER1 (32x32) — Adds glowing arcane core/runes on tools
# =========================================================================
def make_module_overlay(filename, gem_hex, style="tool"):
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()
    jd, jm, jl, jh = shade_palette(gem_hex)

    if style == "sword":
        # Glowing rune bands along guard & lower blade
        for (x, y, c) in [(10, 21, jh), (11, 20, jl), (13, 18, jh), (16, 15, jl), (19, 12, jh), (9, 22, jm), (11, 22, jm)]:
            put(px, 32, 32, x, y, c)
    elif style == "rod":
        for (x, y, c) in [(11, 23, jh), (16, 15, jl), (21, 9, jh), (26, 21, jh), (26, 22, jl)]:
            put(px, 32, 32, x, y, c)
    else:
        # Pickaxe/Axe/Shovel glowing socket crystal & shaft energy ring
        for (x, y, c) in [(21, 10, jh), (20, 9, jh), (22, 11, jl), (21, 9, jl), (15, 16, jh), (14, 17, jm), (16, 15, jl)]:
            put(px, 32, 32, x, y, c)

    save_img(img, os.path.join(ITEM_TEX, filename))


# =========================================================================
# 6. SHIELDS (32x32) — Crisp heater/tower kite shield with emblem & gem
# =========================================================================
def make_shield(filename, body_hex, trim_hex, gem_hex, tier=2):
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()
    bd, bm, bl, bh = shade_palette(body_hex)
    td, tm, tl, th = shade_palette(trim_hex)
    jd, jm, jl, jh = shade_palette(gem_hex)

    for y in range(3, 30):
        # Tapered shield silhouette
        if y < 6:
            half_w = 10 + (y - 3)
        elif y < 18:
            half_w = 12
        else:
            half_w = max(1, int(round(12 * (1.0 - ((y - 17) / 13.0) ** 1.35))))
        for x in range(16 - half_w, 16 + half_w):
            dist_edge = min(x - (16 - half_w), (16 + half_w - 1) - x, y - 3, 29 - y)
            if dist_edge <= 1:
                col = th if (x < 16 and y < 12) else (tl if x < 16 else td)
            else:
                # Subtle vertical center ridge lighting
                col = bl if x < 15 else (bm if x == 15 else bd)
                if y < 6:
                    col = bh if x < 16 else bl
            put(px, 32, 32, x, y, col)

    # Center metallic cross/chevron boss
    for y in range(8, 25):
        put(px, 32, 32, 15, y, tl)
        put(px, 32, 32, 16, y, td)
    for x in range(8, 24):
        put(px, 32, 32, x, 14, tl)
        put(px, 32, 32, x, 15, td)

    # Glowing center gem
    for dx in range(-2, 3):
        for dy in range(-2, 3):
            if abs(dx) + abs(dy) <= 2:
                col = jh if (dx <= 0 and dy <= 0) else (jl if dy <= 0 else jd)
                put(px, 32, 32, 15 + dx + (1 if dx > 0 else 0), 14 + dy, col)
    if tier >= 6:
        # Winged crown accents at top corners
        for (x, y) in [(5, 3), (6, 2), (26, 3), (25, 2)]:
            put(px, 32, 32, x, y, jh)

    save_img(img, os.path.join(ITEM_TEX, filename))


# =========================================================================
# 7. ARMOR ICONS (32x32) + WORN LAYER TEXTURES (64x32)
# =========================================================================
def make_armor_icons(prefix, main_hex, trim_hex, gem_hex):
    md, mm, ml, mh = shade_palette(main_hex)
    td, tm, tl, th = shade_palette(trim_hex)
    jd, jm, jl, jh = shade_palette(gem_hex)

    # HELMET
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()
    for y in range(6, 25):
        for x in range(6, 26):
            dx = abs(x - 15.5)
            if y < 10 and dx > 6 + (y - 6): continue
            if y > 16 and dx < 4.5: continue  # Face visor opening
            if y > 22 and dx > 8.5: continue
            is_trim = (y in (6, 7, 15, 16)) or (dx > 8.2) or (y > 16 and abs(dx - 4.5) < 1.2)
            col = (th if x < 16 else td) if is_trim else (ml if x < 15 else md)
            put(px, 32, 32, x, y, col)
    put(px, 32, 32, 15, 10, jh); put(px, 32, 32, 16, 10, jl); put(px, 32, 32, 15, 11, jm); put(px, 32, 32, 16, 11, jd)
    save_img(img, os.path.join(ITEM_TEX, f"{prefix}_helmet.png"))

    # CHESTPLATE
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()
    for y in range(5, 27):
        for x in range(4, 28):
            dx = abs(x - 15.5)
            if y < 14:
                if dx > 11.5: continue
                if y < 8 and dx < 3.5: continue  # Neck cutout
            else:
                if dx > 7.5: continue
            is_trim = (y in (5, 6, 25, 26)) or (y < 14 and dx > 9.5) or (y >= 14 and dx > 6.2)
            col = (tl if x < 16 else td) if is_trim else (ml if x < 15 else (mm if x == 15 else md))
            put(px, 32, 32, x, y, col)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            if abs(dx) + abs(dy) <= 1:
                put(px, 32, 32, 15 + dx, 13 + dy, jh if dy < 0 else (jl if dx <= 0 else jd))
    save_img(img, os.path.join(ITEM_TEX, f"{prefix}_chestplate.png"))

    # LEGGINGS
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()
    for y in range(5, 28):
        for x in range(7, 25):
            dx = abs(x - 15.5)
            if y > 13 and dx < 2.2: continue  # Leg split
            is_trim = (y in (5, 6, 7, 26, 27)) or (dx > 7.2)
            col = (tl if x < 16 else td) if is_trim else (ml if x < 15 else md)
            put(px, 32, 32, x, y, col)
    put(px, 32, 32, 15, 6, jh); put(px, 32, 32, 16, 6, jm)
    save_img(img, os.path.join(ITEM_TEX, f"{prefix}_leggings.png"))

    # BOOTS
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()
    for side in (-1, 1):
        cx = 10 if side == -1 else 21
        for y in range(11, 27):
            for x in range(cx - 5, cx + 6):
                if y < 20 and abs(x - cx) > 3: continue
                if y >= 20 and side == -1 and x > cx + 3: continue
                if y >= 20 and side == 1 and x < cx - 3: continue
                is_trim = (y in (11, 12, 25, 26))
                col = (tl if y < 20 else td) if is_trim else (ml if x <= cx else md)
                put(px, 32, 32, x, y, col)
        put(px, 32, 32, cx, 14, jh)
    save_img(img, os.path.join(ITEM_TEX, f"{prefix}_boots.png"))


def make_armor_layers(prefix, main_hex, trim_hex, gem_hex):
    """Generates vanilla-UV compatible 64x32 armor layer_1 (head/body/arms/boots) and layer_2 (legs)."""
    md, mm, ml, mh = shade_palette(main_hex)
    td, tm, tl, th = shade_palette(trim_hex)
    jd, jm, jl, jh = shade_palette(gem_hex)

    # LAYER 1 (64x32): Helmet (0..32, 0..16), Boots (0..16, 16..32), Chest (16..40, 16..32), Arms (40..56, 16..32)
    l1 = Image.new("RGBA", (64, 32), (0, 0, 0, 0))
    d1 = ImageDraw.Draw(l1)
    # Helmet region
    d1.rectangle([0, 0, 31, 15], fill=mm)
    d1.rectangle([0, 0, 31, 2], fill=tl)
    d1.rectangle([0, 13, 31, 15], fill=td)
    # Visor cutout on front face (8..15, 8..15)
    d1.rectangle([9, 10, 14, 14], fill=(0, 0, 0, 0))
    d1.rectangle([11, 8, 12, 9], fill=jh)
    # Boots (0..15, 16..31)
    d1.rectangle([0, 16, 15, 31], fill=md)
    d1.rectangle([0, 24, 15, 26], fill=tm)
    d1.rectangle([0, 29, 15, 31], fill=td)
    # Torso (16..39, 16..31)
    d1.rectangle([16, 16, 39, 31], fill=mm)
    d1.rectangle([16, 16, 39, 19], fill=ml)
    d1.rectangle([16, 29, 39, 31], fill=tl)
    # Chest emblem on front torso (20..27, 20..31)
    d1.rectangle([22, 22, 25, 26], fill=tl)
    d1.rectangle([23, 23, 24, 24], fill=jh)
    # Arms / Pauldrons (40..55, 16..31)
    d1.rectangle([40, 16, 55, 31], fill=mm)
    d1.rectangle([40, 20, 55, 23], fill=tl)
    d1.rectangle([40, 29, 55, 31], fill=td)
    save_img(l1, os.path.join(ARMOR_TEX, f"{prefix}_layer_1.png"))

    # LAYER 2 (64x32): Leggings (0..15, 16..31) + Waist (16..39, 16..31)
    l2 = Image.new("RGBA", (64, 32), (0, 0, 0, 0))
    d2 = ImageDraw.Draw(l2)
    d2.rectangle([0, 16, 15, 31], fill=md)
    d2.rectangle([0, 16, 15, 19], fill=mm)
    d2.rectangle([0, 24, 15, 25], fill=tl)
    d2.rectangle([16, 16, 39, 31], fill=mm)
    d2.rectangle([16, 20, 39, 22], fill=tm)
    d2.rectangle([23, 20, 24, 21], fill=jh)
    save_img(l2, os.path.join(ARMOR_TEX, f"{prefix}_layer_2.png"))


# =========================================================================
# 8. MATERIALS, INGOTS, RINGS, MODULES, SCANNERS, GUIDEBOOK
# =========================================================================
def make_ingot(filename, hex_col, glint_hex=None):
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = img.load()
    d, m, l, h = shade_palette(hex_col)
    for y in range(4, 13):
        for x in range(2, 14):
            u = (x - 8) + (y - 8) * 0.7
            v = (y - 8) - (x - 8) * 0.45
            if abs(u) <= 5.2 and abs(v) <= 2.6:
                col = h if v < -1.1 else (l if v < 0 else (m if v < 1.2 else d))
                put(px, 16, 16, x, y, col)
    if glint_hex:
        _, _, gl, gh = shade_palette(glint_hex)
        put(px, 16, 16, 7, 7, gh); put(px, 16, 16, 8, 7, gl)
    save_img(img, os.path.join(ITEM_TEX, filename))


def make_crystal_or_orb(filename, hex_col, core_hex=None, shape="crystal"):
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = img.load()
    d, m, l, h = shade_palette(hex_col)
    cd, cm, cl, ch = shade_palette(core_hex if core_hex else hex_col)
    for y in range(2, 14):
        for x in range(2, 14):
            dx = abs(x - 7.5)
            dy = abs(y - 7.5)
            if shape == "crystal":
                if dx * 1.45 + dy <= 6.3:
                    col = h if (x < 7 and y < 7) else (l if x < 8 else (m if y < 9 else d))
                    put(px, 16, 16, x, y, col)
            elif shape == "plate":
                if dx <= 5.2 and dy <= 5.2 and dx + dy <= 8.8:
                    is_rim = dx > 4.0 or dy > 4.0
                    col = (l if y < 8 else d) if is_rim else (m if x < 8 else d)
                    put(px, 16, 16, x, y, col)
            elif shape == "rod":
                if abs((x - 7.5) + (y - 7.5)) <= 1.6 and abs((x - 7.5) - (y - 7.5)) <= 9.5:
                    col = l if (x + y) < 15 else d
                    put(px, 16, 16, x, y, col)
            else:  # orb/core
                dist = math.hypot(dx, dy)
                if dist <= 5.5:
                    col = ch if dist < 1.8 else (l if (x < 7 and y < 7) else (m if dist < 4.0 else d))
                    put(px, 16, 16, x, y, col)
    if shape in ("crystal", "plate"):
        put(px, 16, 16, 7, 7, ch); put(px, 16, 16, 8, 8, cl)
    save_img(img, os.path.join(ITEM_TEX, filename))


def make_ring(filename, band_hex, gem_hex):
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = img.load()
    bd, bm, bl, bh = shade_palette(band_hex)
    jd, jm, jl, jh = shade_palette(gem_hex)
    for y in range(3, 14):
        for x in range(3, 14):
            dist = math.hypot(x - 7.5, y - 8.5)
            if 3.0 <= dist <= 5.2:
                col = bh if y < 6 else (bl if x < 7 else (bm if y < 11 else bd))
                put(px, 16, 16, x, y, col)
    # Top gemstone
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            if abs(dx) + abs(dy) <= 1:
                put(px, 16, 16, 7 + dx, 4 + dy, jh if dy < 0 else (jl if dx <= 0 else jd))
    put(px, 16, 16, 8, 4, jm)
    save_img(img, os.path.join(ITEM_TEX, filename))


def make_module(filename, frame_hex, core_hex):
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = img.load()
    fd, fm, fl, fh = shade_palette(frame_hex)
    cd, cm, cl, ch = shade_palette(core_hex)
    for y in range(2, 14):
        for x in range(2, 14):
            dx, dy = abs(x - 7.5), abs(y - 7.5)
            if dx <= 5.2 and dy <= 5.2 and dx + dy <= 8.5:
                if dx <= 2.2 and dy <= 2.2:
                    col = ch if (x <= 7 and y <= 7) else cm
                elif dx > 4.0 or dy > 4.0:
                    col = fl if y < 8 else fd
                else:
                    col = fm
                put(px, 16, 16, x, y, col)
    save_img(img, os.path.join(ITEM_TEX, filename))


def make_scanner(filename, body_hex, screen_hex):
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()
    bd, bm, bl, bh = shade_palette(body_hex)
    sd, sm, sl, sh = shade_palette(screen_hex)
    # Antenna
    for y in range(3, 10):
        put(px, 32, 32, 22, y, STEEL_L); put(px, 32, 32, 23, y, STEEL_D)
    put(px, 32, 32, 22, 2, sh); put(px, 32, 32, 23, 2, sm)
    # Body
    for y in range(9, 28):
        for x in range(7, 25):
            if (x in (7, 24)) and (y in (9, 27)): continue
            is_border = x in (7, 8, 23, 24) or y in (9, 10, 26, 27)
            put(px, 32, 32, x, y, (bl if x < 16 else bd) if is_border else bm)
    # Radar Screen
    for y in range(12, 21):
        for x in range(10, 22):
            dist = math.hypot(x - 15.5, y - 16.0)
            col = sh if dist < 1.8 else (sl if abs(dist - 3.6) < 0.7 else sd)
            put(px, 32, 32, x, y, col)
    # Control LEDs
    for bx in (11, 15, 19):
        put(px, 32, 32, bx, 23, GOLD_L); put(px, 32, 32, bx + 1, 23, GOLD_D)
    save_img(img, os.path.join(ITEM_TEX, filename))


def make_guidebook(filename):
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()
    cd, cm, cl, ch = shade_palette(0x2B3A67)
    for y in range(4, 28):
        for x in range(6, 26):
            if x < 9:
                col = DARKWOOD_L if y % 4 != 0 else GOLD_M
            elif x >= 24:
                col = (232, 224, 200, 255) if y % 2 == 0 else (206, 196, 170, 255)
            elif y in (4, 5, 26, 27) or x in (9, 23):
                col = GOLD_L if y < 14 else GOLD_D
            else:
                col = cl if x < 16 else cd
            put(px, 32, 32, x, y, col)
    # Golden anvil/gem emblem
    for dx in (-2, -1, 0, 1, 2):
        for dy in (-2, -1, 0, 1, 2):
            if abs(dx) + abs(dy) <= 2:
                put(px, 32, 32, 16 + dx, 15 + dy, GOLD_H if dy <= 0 else GOLD_M)
    put(px, 32, 32, 16, 15, hex_rgba(0x38BDF8))
    save_img(img, os.path.join(ITEM_TEX, filename))


# =========================================================================
# 9. RARE ORE BLOCK TEXTURES (16x16) — Stone + Deepslate variants
# =========================================================================
def make_ore_block(filename, vein_hex, deepslate=False, seed=1):
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = img.load()
    base = 0x4A4E57 if deepslate else 0x7D8085
    sd, sm, sl, _ = shade_palette(base)
    vd, vm, vl, vh = shade_palette(vein_hex)

    # Deterministic stone/deepslate grain
    for y in range(16):
        for x in range(16):
            hval = ((x * 73 + y * 139 + seed * 31) ^ (x * y * 17)) & 15
            if deepslate:
                col = sd if (y % 4 == 0 or hval < 5) else (sm if hval < 12 else sl)
            else:
                col = sd if hval < 4 else (sm if hval < 11 else sl)
            put(px, 16, 16, x, y, col)

    # Crisp mineral crystal veins
    clusters = [
        ((3 + (seed % 2), 3), (4 + (seed % 2), 4), (3 + (seed % 2), 4), (5 + (seed % 2), 3)),
        ((10, 4 + (seed % 3)), (11, 5 + (seed % 3)), (12, 4 + (seed % 3)), (11, 4 + (seed % 3))),
        ((4, 10 + (seed % 2)), (5, 11 + (seed % 2)), (6, 10 + (seed % 2)), (5, 10 + (seed % 2))),
        ((11 - (seed % 2), 11), (12 - (seed % 2), 12), (10 - (seed % 2), 12), (11 - (seed % 2), 12)),
    ]
    for cl in clusters:
        for idx, (ox, oy) in enumerate(cl):
            col = vh if idx == 0 else (vl if idx == 1 else (vm if idx == 2 else vd))
            put(px, 16, 16, ox % 16, oy % 16, col)

    save_img(img, os.path.join(BLOCK_TEX, filename))


def main():
    # Swords (32x32)
    make_sword("runesteel_blade.png", 0x38BDF8, 0xBAE6FD, 0xCBD5E1, 0x7DD3FC, tier=3)
    make_sword("voidreaver_blade.png", 0x6D28D9, 0xE9D5FF, 0xF5B942, 0xF472B6, tier=6)

    # Pickaxes (32x32) — matching ForgeToolSpec.accentColor
    make_pickaxe("copper_prospector_pickaxe.png", 0xD97742, 0x4ADE80, tier=1)
    make_pickaxe("ironclad_breaker_pickaxe.png", 0xB6C2D1, 0x60A5FA, tier=2)
    make_pickaxe("crystal_resonator_pickaxe.png", 0x9B6BFF, 0xE879F9, tier=3)
    make_pickaxe("obsidian_vein_pickaxe.png", 0x5B3AA8, 0xA855F7, tier=4)
    make_pickaxe("magmaforge_pickaxe.png", 0xEA580C, 0xFACC15, tier=5)
    make_pickaxe("aetherium_drill_pickaxe.png", 0x0EA5E9, 0x7DD3FC, tier=6)

    # Gathering Tools (32x32)
    make_axe("timberfell_axe.png", 0x34D399, 0xA7F3D0)
    make_shovel("terra_excavator_shovel.png", 0xF59E0B, 0xFEF08A)

    # Fishing Rods (32x32)
    make_rod("angler_tide_rod.png", 0x2DD4BF, 0x67E8F9, tier=2)
    make_rod("abyssal_sovereign_rod.png", 0x6366F1, 0xC084FC, tier=5)

    # Module overlay layer1 sprites (32x32)
    make_module_overlay("tool_module_overlay.png", 0x38BDF8, style="tool")
    make_module_overlay("sword_module_overlay.png", 0xF472B6, style="sword")
    make_module_overlay("rod_module_overlay.png", 0x2DD4BF, style="rod")

    # New Shields (32x32)
    make_shield("bronzeguard_bulwark.png", 0xA86434, 0xE5A362, 0x4ADE80, tier=2)
    make_shield("runeplate_aegis.png", 0x4C5F9E, 0x93C5FD, 0xC084FC, tier=4)
    make_shield("aetherbound_bastion.png", 0x1E3A5F, 0xF5B942, 0x38BDF8, tier=6)

    # New Armor Icons (32x32) + Worn Armor Layers (64x32)
    make_armor_icons("bronzeguard", 0xB87344, 0xE6B17A, 0x4ADE80)
    make_armor_layers("bronzeguard", 0xB87344, 0xE6B17A, 0x4ADE80)
    make_armor_icons("runeplate", 0x5B6FB8, 0xA5B4FC, 0xC084FC)
    make_armor_layers("runeplate", 0x5B6FB8, 0xA5B4FC, 0xC084FC)
    make_armor_icons("aetherbound", 0x224E78, 0xF5B942, 0x38BDF8)
    make_armor_layers("aetherbound", 0x224E78, 0xF5B942, 0x38BDF8)

    # Scanners & Guidebook (32x32)
    make_scanner("geological_scanner.png", 0x64748B, 0x4ADE80)
    make_scanner("deep_resonance_prospector.png", 0x4C1D95, 0x38BDF8)
    make_guidebook("tierforge_guidebook.png")

    # Ingots (16x16)
    make_ingot("forged_bronze_ingot.png", 0xC87D44, 0xFDE68A)
    make_ingot("reinforced_alloy_ingot.png", 0x8BA0B8, 0xBAE6FD)
    make_ingot("runic_metal_ingot.png", 0x7C5CE6, 0xE9D5FF)
    make_ingot("aetherium_ingot.png", 0x38BDF8, 0xFEF08A)

    # Crystals / Cores / Plates / Raw Materials (16x16)
    make_crystal_or_orb("raw_verdigris_ore.png", 0x4ADE80, 0xD97742, "crystal")
    make_crystal_or_orb("mineral_catalyst.png", 0xF59E0B, 0xFEF08A, "orb")
    make_crystal_or_orb("reinforced_handle_rod.png", 0x94A3B8, 0xD97742, "rod")
    make_crystal_or_orb("resonance_fragment.png", 0x38BDF8, 0xE0F2FE, "crystal")
    make_crystal_or_orb("ancient_forged_plate.png", 0xC08A3E, 0xFDE68A, "plate")
    make_crystal_or_orb("tempered_core.png", 0xFB923C, 0xFEF08A, "orb")
    make_crystal_or_orb("abyssal_crystal.png", 0xA855F7, 0xF0ABFC, "crystal")
    make_crystal_or_orb("ancient_relic_shard.png", 0xEAB308, 0xFEF9C3, "crystal")
    make_crystal_or_orb("celestial_binding.png", 0x22D3EE, 0xFFFFFF, "orb")
    make_crystal_or_orb("lost_mine_relic.png", 0xD97706, 0x38BDF8, "plate")
    make_crystal_or_orb("reforge_crystal.png", 0x38BDF8, 0xA5F3FC, "crystal")
    make_crystal_or_orb("ascension_core.png", 0xC084FC, 0xFDE047, "orb")
    make_crystal_or_orb("purification_catalyst.png", 0x4ADE80, 0xBBF7D0, "orb")
    make_crystal_or_orb("notchs_blessing.png", 0xF5B942, 0xFFFFFF, "orb")

    # Rings (16x16)
    make_ring("miner_signet_ring.png", 0xC87D44, 0x38BDF8)
    make_ring("ironheart_band_ring.png", 0xB8C4D4, 0xF87171)
    make_ring("windstep_ring.png", 0x94A3B8, 0x4ADE80)
    make_ring("tidecaller_ring.png", 0x7DD3FC, 0x2DD4BF)
    make_ring("bloodforge_warrior_ring.png", 0x991B1B, 0xFB923C)
    make_ring("aether_sovereign_ring.png", 0xF5B942, 0xC084FC)

    # Modules (16x16)
    make_module("module_reinforced_head.png", 0x94A3B8, 0xFB923C)
    make_module("module_reinforced_handle.png", 0x8C5A3C, 0x4ADE80)
    make_module("module_resonance_core.png", 0x6366F1, 0x38BDF8)
    make_module("module_mining_stabilizer.png", 0x64748B, 0xFACC15)
    make_module("module_precision_lens.png", 0x475569, 0x22D3EE)
    make_module("module_aether_durability.png", 0xF5B942, 0xC084FC)

    # 6 Rare Ore Blocks + Deepslate Variants (16x16)
    ores = [
        ("verdigris_ore", 0x4ADE80, 1),
        ("resonance_quartz_ore", 0x38BDF8, 2),
        ("runic_slate_ore", 0x818CF8, 3),
        ("pyroclast_ore", 0xFB923C, 4),
        ("abyssal_crystal_ore", 0xC084FC, 5),
        ("aetherium_ore", 0xF5B942, 6),
    ]
    for name, color, seed in ores:
        make_ore_block(f"{name}.png", color, deepslate=False, seed=seed)
        make_ore_block(f"deepslate_{name}.png", color, deepslate=True, seed=seed + 10)

    print("Generated all TierForge v6.0.0 pixel-art textures successfully.")


if __name__ == "__main__":
    main()
