"""Bespoke paper-cutout builder for the India-jersey cricketer reference character.

Registered via @actor('cricketer'). Built entirely from separate layered paper-cutout
pieces using Pen (directional light-shade gradient, lit rim, and layer cast shadows),
with zero paper grain/noise/blotches. Supports lip-sync (closed, small, A, O, E,
smile, frown), eye blinks, all expressions, 9 hand/arm poses, and walking.
"""
import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import rigs
from rigs import Pen, CW, CH, FEET, SS, POSES, actor, polar

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_PATH = os.path.join(HERE, '..', 'assets', 'anton-latin-400-normal.woff')
_FONT_CACHE = {}

INK = (32, 24, 30)

# Sampled & balanced paper-cutout palette from the reference character image
PALETTE = {
    'skin': '#F4AF7A',
    'skin_lit': '#FAD2AC',
    'skin_shade': '#D28654',
    'stubble': '#CF8D5E',
    'lip_upper': '#B96D5D',
    'lip_lower': '#D48673',
    'hair': '#171314',
    'hair_shine': '#302A2D',
    'brow': '#181415',
    'jersey': '#117CEE',
    'jersey_lit': '#2D9AFA',
    'jersey_dark': '#0A59BF',
    'orange': '#FB7410',
    'navy': '#163B82',
    'gold': '#EAB83E',
    'sky_crest': '#5BA2DF',
    'white': '#F8FAFC',
    'shoe_sole': '#2A242E',
    'band_black': '#161416',
    'bead_light': '#E4C696',
    'bead_dark': '#4E3628',
}


def _font(size):
    s = max(8, int(round(size * SS)))
    if s not in _FONT_CACHE:
        _FONT_CACHE[s] = ImageFont.truetype(FONT_PATH, s)
    return _FONT_CACHE[s]


def _rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def _swoosh(p, x, y, scale=1.0, flip=1):
    """Draw a tiny clean white swoosh mark as a flat vector accent."""
    pts = [
        (x - 12 * scale * flip, y - 4 * scale),
        (x - 4 * scale * flip, y + 6 * scale),
        (x + 18 * scale * flip, y - 8 * scale),
        (x - 3 * scale * flip, y + 1 * scale),
    ]
    p.poly(pts, PALETTE['white'], edge=False, rough=0.0)


def _cricketer_hand(p, wrist, ang, shape, skin, r):
    """Articulated paper-cutout hand with readable fingers and thumb."""
    a = math.radians(ang)
    ux, uy = math.sin(a), math.cos(a)
    palm = (wrist[0] + ux * r * 0.90, wrist[1] + uy * r * 0.90)
    fingers = {
        'open': [(-56, 1.50), (-22, 1.80), (6, 1.90), (34, 1.70), (86, 1.28)],
        'point': [(0, 2.25), (84, 1.00)],
        'fist': [(68, 0.85)],
        'relaxed': [(-24, 1.12), (-4, 1.24), (16, 1.14), (62, 0.92)],
    }[shape]
    ends = [polar(palm, ang + off, r * ln) for off, ln in fingers]
    for e in ends:
        p.stroke([palm, e], p.edge, r * 0.48 + p.ow * 1.4)
    p.oval(palm[0], palm[1], r * 0.94, r * 0.92, skin, ow=p.ow * 0.85, rough=0.25)
    for e in ends:
        p.stroke([palm, e], skin, r * 0.48)


def _draw_wrist_bracelets(p, wrist, ang, r):
    """Black rubber band + beaded bracelet hugging the wearer's right wrist (viewer's left)."""
    a = math.radians(ang)
    ux, uy = math.sin(a), math.cos(a)
    nx, ny = math.cos(a), -math.sin(a)
    hw = r * 0.94

    # Black rubber band near wrist
    c1 = (wrist[0] - ux * 7, wrist[1] - uy * 7)
    band1 = [
        (c1[0] - nx * hw - ux * 4.0, c1[1] - ny * hw - uy * 4.0),
        (c1[0] + nx * hw - ux * 4.0, c1[1] + ny * hw - uy * 4.0),
        (c1[0] + nx * hw + ux * 4.0, c1[1] + ny * hw + uy * 4.0),
        (c1[0] - nx * hw + ux * 4.0, c1[1] - ny * hw + uy * 4.0),
    ]
    p.poly(band1, PALETTE['band_black'], ow=2.0, rough=0.1)

    # Thin beaded mala bracelet slightly higher on forearm
    c2 = (wrist[0] - ux * 17, wrist[1] - uy * 17)
    for i, t in enumerate(np.linspace(-0.82, 0.82, 6)):
        bx = c2[0] + nx * hw * t
        by = c2[1] + ny * hw * t
        col = PALETTE['bead_light'] if i % 2 == 0 else PALETTE['bead_dark']
        p.oval(bx, by, 3.6, 3.6, col, ow=1.5, rough=0.0)


def _draw_shoe(p, ankle, side_dir, walk_mode):
    """Clean white-and-blue athletic cricket sneaker with orange stripe."""
    ax, ay = ankle
    d = 1 if walk_mode else side_dir
    sole_y = ay + 20
    upper = [
        (ax - 17 * d, ay - 2),
        (ax + 15 * d, ay - 2),
        (ax + 42 * d, ay + 9),
        (ax + 44 * d, sole_y - 3),
        (ax - 20 * d, sole_y - 3),
    ]
    p.poly(upper, PALETTE['white'], ow=3.5, rough=0.2)
    heel = [
        (ax - 17 * d, ay - 1),
        (ax - 1 * d, ay + 2),
        (ax - 4 * d, sole_y - 4),
        (ax - 19 * d, sole_y - 4),
    ]
    p.poly(heel, PALETTE['jersey'], ow=2.0, rough=0.1)
    p.stroke([(ax + 4 * d, ay + 10), (ax + 26 * d, ay + 12)], PALETTE['orange'], 4.5)
    p.poly(_rect(min(ax - 21 * d, ax + 45 * d), sole_y - 4, max(ax - 21 * d, ax + 45 * d), sole_y + 4),
           PALETTE['shoe_sole'], ow=2.2, rough=0.1)


def _draw_legs_and_shorts(p, cx, hip, leg_len, walk, o):
    """Athletic India-blue track pants with orange pocket piping and sneakers."""
    leg_data = []
    for sgn, phase in ((-1, math.pi), (1, 0)):
        if walk is not None:
            swing = math.sin(walk + phase) * 14
            lift = max(0, math.cos(walk + phase)) * 20
            hip_x = cx + sgn * 36
            ankle_x = hip_x + math.sin(math.radians(swing)) * leg_len
            ankle_y = FEET - 22 - lift
            knee_bend = max(0, math.cos(walk + phase)) * 18
            knee_x = (hip_x + ankle_x) / 2 + knee_bend
            knee_y = (hip + ankle_y) / 2 - lift * 0.25
        else:
            hip_x = cx + sgn * 44
            knee_x = cx + sgn * 49
            ankle_x = cx + sgn * 52
            knee_y = hip + leg_len * 0.48
            ankle_y = FEET - 22
        leg_data.append((sgn, (hip_x, hip + 14), (knee_x, knee_y), (ankle_x, ankle_y)))

    for sgn, _, _, ankle in leg_data:
        _draw_shoe(p, ankle, sgn, walk is not None)

    for sgn, hp, kn, ak in leg_data:
        w_hip, w_knee, w_ank = 44, 33, 25
        pant_poly = [
            (hp[0] - w_hip, hp[1]),
            (hp[0] + w_hip, hp[1]),
            (kn[0] + w_knee, kn[1]),
            (ak[0] + w_ank, ak[1]),
            (ak[0] - w_ank, ak[1]),
            (kn[0] - w_knee, kn[1]),
        ]
        p.poly(pant_poly, o['bottom'], ow=3.8, rough=0.3)
        p.stroke([(kn[0] - sgn * 6, kn[1] - 10), (ak[0] - sgn * 4, ak[1] - 20)], PALETTE['jersey_dark'], 2.4)
        if sgn > 0:
            _swoosh(p, hp[0] + 12, hp[1] + 150, scale=0.95, flip=1)

    pelvis = [
        (cx - 86, hip - 6),
        (cx + 86, hip - 6),
        (cx + 92, hip + 106),
        (cx + 12, hip + 112),
        (cx, hip + 88),
        (cx - 12, hip + 112),
        (cx - 92, hip + 106),
    ]
    p.poly(pelvis, o['bottom'], ow=4.0, rough=0.3)

    for sgn in (-1, 1):
        p0 = (cx + sgn * 66, hip + 26)
        p1 = (cx + sgn * 88, hip + 92)
        p.stroke([p0, p1], PALETTE['orange'], 7.5)
        p.stroke([(p0[0] - sgn * 6, p0[1] - 2), (p0[0] + sgn * 5, p0[1] + 2)], PALETTE['white'], 4.5)

    p.poly([
        (cx - 85, hip - 26),
        (cx + 85, hip - 26),
        (cx + 88, hip + 6),
        (cx - 88, hip + 6),
    ], PALETTE['jersey_dark'], ow=3.6, rough=0.2)
    for gx in range(-66, 70, 22):
        p.stroke([(cx + gx, hip - 23), (cx + gx, hip + 3)], PALETTE['jersey'], 2.4)


def _draw_jersey(p, cx, sh, hip, o):
    """Layered India cricket jersey: torso, tonal waves, orange stripes, collar, badges, INDIA text."""
    torso = [
        (cx - 42, sh - 6),
        (cx + 42, sh - 6),
        (cx + 100, sh + 26),
        (cx + 92, sh + 148),
        (cx + 87, hip - 24),
        (cx + 81, hip - 14),
        (cx - 81, hip - 14),
        (cx - 87, hip - 24),
        (cx - 92, sh + 148),
        (cx - 100, sh + 26),
    ]
    p.poly(torso, o['top'], ow=4.0, rough=0.3)

    for i in range(6):
        y0 = sh + 150 + i * 20
        y1 = y0 + 55
        if y1 < hip - 22:
            p.stroke([(cx - 78, y1), (cx + 76, y0 - 30)], PALETTE['jersey_dark'], 4.0)

    # Left-chest (viewer's left) vertical orange stripes
    for sx in range(-80, -10, 9):
        top_y = sh + 2 + max(0, (-sx - 42) * 0.44)
        split_y = sh + 6 + (-sx - 10) * 1.75
        bot_y = min(hip - 42, split_y)
        if bot_y > top_y + 10:
            p.stroke([(cx + sx, top_y), (cx + sx, bot_y)], PALETTE['orange'], 4.0)

    # Right-chest (viewer's right) diagonal orange stripes radiating from collar
    for i in range(6):
        x0 = cx + 8 + i * 10.5
        y0 = sh + 10 + i * 3
        x1 = cx + 2 + i * 4
        y1 = sh + 66 - i * 4
        if y1 > y0 + 8:
            p.stroke([(x0, y0), (x1, y1)], PALETTE['orange'], 3.8)

    # T20 World Twenty20 patch (viewer's left chest)
    px, py = cx - 47, sh + 96
    p.poly([(px - 22, py - 24), (px + 22, py - 24), (px + 20, py + 24), (px - 20, py + 24)],
           PALETTE['navy'], ow=2.5, rough=0.1)
    for ang in (-48, -24, 0, 24, 48):
        tip = (px + math.sin(math.radians(ang)) * 15, py + 2 - math.cos(math.radians(ang)) * 17)
        p.stroke([(px, py + 2), tip], PALETTE['white'], 3.5)
    p.poly(_rect(px - 15, py + 6, px + 15, py + 17), PALETTE['white'], edge=False, rough=0.0)
    p.d = ImageDraw.Draw(p.im)
    p.d.text((px * SS, (py + 11.5) * SS), 'T20', font=_font(10), fill=(18, 52, 126), anchor='mm')

    # Gold-rimmed round BCCI-style crest (viewer's right chest)
    bx, by = cx + 50, sh + 92
    star_outer = [
        (bx + (24 if i % 2 == 0 else 19) * math.cos(i * math.pi / 12),
         by + (24 if i % 2 == 0 else 19) * math.sin(i * math.pi / 12))
        for i in range(24)
    ]
    p.poly(star_outer, PALETTE['gold'], ow=2.2, rough=0.0)
    p.oval(bx, by, 16, 16, PALETTE['navy'], ow=1.8, rough=0.0)
    p.oval(bx, by, 10.5, 10.5, PALETTE['sky_crest'], edge=False, rough=0.0)
    star_inner = [
        (bx + (7 if i % 2 == 0 else 3) * math.cos(i * math.pi / 5 - math.pi / 2),
         by + (7 if i % 2 == 0 else 3) * math.sin(i * math.pi / 5 - math.pi / 2))
        for i in range(10)
    ]
    p.poly(star_inner, PALETTE['gold'], edge=False, rough=0.0)

    # Center chest bold "INDIA" lettering (dark outline -> white outline -> orange fill)
    ix, iy = cx, sh + 158
    ft = _font(50)
    p.d = ImageDraw.Draw(p.im)
    p.d.text((ix * SS, iy * SS), 'INDIA', font=ft, fill=(10, 18, 42),
             anchor='mm', stroke_width=int(7.5 * SS), stroke_fill=(10, 18, 42))
    p.d.text((ix * SS, iy * SS), 'INDIA', font=ft, fill=(255, 255, 255),
             anchor='mm', stroke_width=int(4.2 * SS), stroke_fill=(255, 255, 255))
    p.d.text((ix * SS, iy * SS), 'INDIA', font=ft, fill=(251, 116, 16), anchor='mm')

    # Mandarin collar & front placket with button
    p.poly([
        (cx - 42, sh - 12),
        (cx - 10, sh + 10),
        (cx + 10, sh + 10),
        (cx + 42, sh - 12),
        (cx + 45, sh + 10),
        (cx + 8, sh + 30),
        (cx - 8, sh + 30),
        (cx - 45, sh + 10),
    ], PALETTE['jersey_lit'], ow=3.2, rough=0.15)
    p.poly(_rect(cx - 9, sh + 16, cx + 9, sh + 72), PALETTE['jersey_dark'], ow=2.5, rough=0.1)
    p.oval(cx - 1, sh + 46, 4.5, 4.5, PALETTE['jersey_lit'], ow=1.6, rough=0.0)


def _draw_cricketer_arm(p, side, root, elbow, wrist, ang, hand_shape, o, lr):
    """Draw short-sleeved athletic arm with rounded shoulder cap + bare muscular forearm."""
    dx, dy = elbow[0] - root[0], elbow[1] - root[1]
    seg_len = math.hypot(dx, dy) or 1.0
    ux, uy = dx / seg_len, dy / seg_len
    nx, ny = -uy, ux

    # Start bare skin inside mid-sleeve so skin never pokes out above the sleeve shoulder cap
    slv_mid_arm = (root[0] + ux * seg_len * 0.36, root[1] + uy * seg_len * 0.36)
    p.limb([slv_mid_arm, elbow, wrist], lr * 0.94, o['skin'])
    if side == 'b':
        _draw_wrist_bracelets(p, wrist, ang, lr)
    _cricketer_hand(p, wrist, ang, hand_shape, o['skin'], lr * 1.10)

    # Rounded raglan-style short sleeve aligned smoothly from shoulder into upper arm
    slv_end = (root[0] + ux * seg_len * 0.56, root[1] + uy * seg_len * 0.56)
    r_sh = lr * 1.32
    r_cuff = lr * 1.24

    cap_pts = []
    for k in range(9):
        t = -1.0 + 2.0 * k / 8.0
        bulge = math.sqrt(max(0.0, 1.0 - t * t)) * 12.0
        cap_pts.append((
            root[0] + nx * r_sh * t - ux * bulge,
            root[1] + ny * r_sh * t - uy * bulge,
        ))
    sleeve_poly = cap_pts + [
        (slv_end[0] + nx * r_cuff, slv_end[1] + ny * r_cuff),
        (slv_end[0] - nx * r_cuff, slv_end[1] - ny * r_cuff),
    ]
    p.poly(sleeve_poly, o['top'], ow=3.8, rough=0.25)

    p.stroke([
        (slv_end[0] - nx * (r_cuff - 3) - ux * 5, slv_end[1] - ny * (r_cuff - 3) - uy * 5),
        (slv_end[0] + nx * (r_cuff - 3) - ux * 5, slv_end[1] + ny * (r_cuff - 3) - uy * 5),
    ], PALETTE['jersey_dark'], 2.4)

    # White sleeve swooshes (2 stacked on viewer's left 'b', 1 on viewer's right 'f')
    outer = -1 if side == 'b' else 1
    mid_slv = (root[0] + ux * seg_len * 0.30, root[1] + uy * seg_len * 0.30)
    sx_base = mid_slv[0] + nx * r_cuff * 0.42 * outer
    sy_base = mid_slv[1] + ny * r_cuff * 0.42 * outer
    if side == 'b':
        _swoosh(p, sx_base - ux * 9, sy_base - uy * 9, scale=0.62, flip=1)
        _swoosh(p, sx_base + ux * 10, sy_base + uy * 10, scale=0.62, flip=1)
    else:
        _swoosh(p, sx_base + ux * 3, sy_base + uy * 3, scale=0.68, flip=-1)


def _cricketer_mouth(p, cx, cy, w, shape):
    """Natural lips when closed + crisp lip-sync visemes (small, A, O, E, smile, frown)."""
    dark = (104, 28, 34)
    tongue = (224, 96, 98)
    teeth = (250, 248, 244)
    if shape == 'closed':
        p.poly([
            (cx - w * 0.46, cy + 1),
            (cx - w * 0.14, cy - 5),
            (cx, cy - 2.5),
            (cx + w * 0.14, cy - 5),
            (cx + w * 0.46, cy + 1),
            (cx + w * 0.18, cy + 2),
            (cx - w * 0.18, cy + 2),
        ], PALETTE['lip_upper'], edge=False, rough=0.0)
        p.poly([
            (cx - w * 0.36, cy + 2),
            (cx + w * 0.36, cy + 2),
            (cx + w * 0.18, cy + 11),
            (cx - w * 0.18, cy + 11),
        ], PALETTE['lip_lower'], ow=1.5, rough=0.1)
        p.stroke([(cx - w * 0.46, cy + 1), (cx, cy + 2.5), (cx + w * 0.46, cy + 1)], p.edge, 3.4)
    elif shape == 'smile':
        p.stroke([
            (cx - w * 0.50, cy - 5),
            (cx - w * 0.20, cy + 8),
            (cx + w * 0.20, cy + 8),
            (cx + w * 0.50, cy - 5),
        ], p.edge, 4.8)
    elif shape == 'frown':
        p.stroke([
            (cx - w * 0.40, cy + 8),
            (cx, cy - 4),
            (cx + w * 0.40, cy + 8),
        ], p.edge, 4.8)
    elif shape == 'O':
        p.oval(cx, cy + 5, w * 0.29, w * 0.35, PALETTE['lip_lower'], edge=False, rough=0.0)
        p.oval(cx, cy + 5, w * 0.21, w * 0.27, dark, ow=3.2, rough=0.0)
        p.oval(cx, cy + 14, w * 0.13, w * 0.08, tongue, edge=False, rough=0.0)
    else:
        hw, hh = {'small': (0.34, 0.16), 'A': (0.48, 0.43), 'E': (0.56, 0.23)}[shape]
        top = [(cx - w * hw, cy), (cx + w * hw, cy)]
        curve = [(cx + w * hw * math.cos(t), cy + w * hh * math.sin(t)) for t in np.linspace(0, math.pi, 14)]
        lip_pts = [(cx - w * (hw + 0.07), cy - 3), (cx + w * (hw + 0.07), cy - 3)] + [
            (cx + w * (hw + 0.07) * math.cos(t), cy + w * (hh + 0.09) * math.sin(t)) for t in np.linspace(0, math.pi, 14)
        ][1:-1]
        p.poly(lip_pts, PALETTE['lip_lower'], edge=False, rough=0.0)
        p.poly(top + curve[1:-1], dark, ow=3.5, rough=0.1)
        if shape in ('A', 'E'):
            p.poly([
                (cx - w * hw * 0.72, cy + 2),
                (cx + w * hw * 0.72, cy + 2),
                (cx + w * hw * 0.56, cy + w * 0.09),
                (cx - w * hw * 0.56, cy + w * 0.09),
            ], teeth, edge=False, rough=0.0)
        if shape == 'A':
            p.oval(cx, cy + w * hh * 0.66, w * 0.20, w * 0.09, tongue, edge=False, rough=0.0)


def _cricketer_face(p, head, hw, hh, o, st):
    """Focused almond eyes, sculpted black eyebrows, defined nose, smooth stubble, and lip-sync mouth."""
    cx, cy = head
    ex, er = hw * 0.42, hw * 0.18
    ey = cy - hh * 0.05
    look = st.get('look', 0) * er * 0.22
    expr, eyes = st.get('expr', 'neutral'), st.get('eyes', 'open')

    # Clean contoured stubble shadow along jawline, chin & faint upper-lip shadow (zero picket lines!)
    for sgn in (-1, 1):
        p.stroke([
            (cx + sgn * hw * 0.78, cy + hh * 0.26),
            (cx + sgn * hw * 0.64, cy + hh * 0.58),
            (cx + sgn * hw * 0.34, cy + hh * 0.86),
            (cx, cy + hh * 0.92),
        ], PALETTE['stubble'], 11)
    p.oval(cx, cy + hh * 0.78, hw * 0.38, 9.0, PALETTE['stubble'], edge=False, rough=0.0)
    p.oval(cx, cy + hh * 0.39, hw * 0.30, 5.5, PALETTE['stubble'], edge=False, rough=0.0)

    # Eyes (focused almond shape matching reference + blink + expressions)
    for sgn in (-1, 1):
        x = cx + sgn * ex
        if eyes == 'closed' or expr == 'sleep':
            p.stroke([(x - er * 0.95, ey + 2), (x, ey + er * 0.35), (x + er * 0.95, ey + 2)], p.edge, 4.8)
        elif expr == 'laugh':
            p.stroke([(x - er * 0.95, ey + 3), (x, ey - er * 0.38), (x + er * 0.95, ey + 3)], p.edge, 5.0)
        else:
            r = er * (1.16 if expr == 'shocked' else 1.0)
            sclera = [
                (x - r * 1.15, ey + 1),
                (x - r * 0.45, ey - r * 0.52),
                (x + r * 0.45, ey - r * 0.52),
                (x + r * 1.15, ey + 1),
                (x + r * 0.45, ey + r * 0.48),
                (x - r * 0.45, ey + r * 0.48),
            ]
            p.poly(sclera, (255, 255, 255), ow=2.5, rough=0.0)
            iris_r = r * (0.40 if expr == 'shocked' else 0.50)
            p.oval(x + look, ey, iris_r, iris_r, (58, 34, 22), edge=False, rough=0.0)
            p.oval(x + look, ey, iris_r * 0.55, iris_r * 0.55, (20, 12, 10), edge=False, rough=0.0)
            p.oval(x + look + iris_r * 0.34, ey - iris_r * 0.30, iris_r * 0.24, iris_r * 0.24, (255, 255, 255), edge=False, rough=0.0)
            p.stroke([(x - r * 1.18, ey + 1), (x - r * 0.45, ey - r * 0.54), (x + r * 0.45, ey - r * 0.54), (x + r * 1.18, ey + 1)], p.edge, 3.8)
            if eyes == 'half' or expr == 'smug':
                p.poly([(x - r * 1.25, ey - r * 0.7), (x + r * 1.25, ey - r * 0.7), (x + r * 1.25, ey - r * 0.04), (x - r * 1.25, ey - r * 0.04)],
                       o['skin'], edge=False, rough=0.0)
                p.stroke([(x - r * 1.15, ey - r * 0.04), (x + r * 1.15, ey - r * 0.04)], p.edge, 3.6)

        # Focused sculpted black eyebrows closer to eyes
        tilt = {'sad': -9, 'scared': -8, 'angry': 11}.get(expr, 0)
        by = ey - er * 0.92 - (9 if expr == 'shocked' else 0)
        brow_poly = [
            (x - sgn * er * 1.12, by + tilt * 0.55 - 4.0),
            (x + sgn * er * 0.20, by - 5.2),
            (x + sgn * er * 1.16, by - tilt * 0.55 - 1.8),
            (x + sgn * er * 1.12, by - tilt * 0.55 + 3.0),
            (x + sgn * er * 0.15, by + 1.8),
            (x - sgn * er * 1.12, by + tilt * 0.55 + 3.0),
        ]
        p.poly(brow_poly, PALETTE['brow'], ow=1.2, rough=0.0)

    # Defined athletic nose
    ny = cy + hh * 0.22
    p.stroke([(cx, ey + er * 0.12), (cx, ny - 6)], PALETTE['skin_lit'], 6.5)
    p.poly([(cx - 11, ny - 4), (cx + 11, ny - 4), (cx + 14, ny + 6), (cx, ny + 10), (cx - 14, ny + 6)],
           PALETTE['skin_shade'], edge=False, rough=0.1)
    p.stroke([(cx - 13, ny + 4), (cx - 5, ny + 8), (cx, ny + 10), (cx + 5, ny + 8), (cx + 13, ny + 4)], p.edge, 3.2)

    mshape = st.get('mouth') or {
        'happy': 'smile',
        'laugh': 'A',
        'sad': 'frown',
        'angry': 'frown',
        'shocked': 'O',
        'scared': 'small',
    }.get(expr, 'closed')
    _cricketer_mouth(p, cx, cy + hh * 0.54, hw * 0.60, mshape)

    if expr == 'sad' or st.get('tears'):
        for sgn in (-1, 1):
            x = cx + sgn * ex
            p.limb([(x, ey + er * 0.75), (x + sgn * 3, ey + er * 0.75 + 32 + 16 * (st.get('t', 0) % 1))], 5.0, (168, 210, 242))
    if expr in ('scared', 'shocked'):
        slide = (st.get('t', 0) * 60) % 28
        for dx, dy, r_drop in ((0.98, -0.50, 10), (1.16, -0.24, 8)):
            dx_x, dy_y = cx + hw * dx, cy + hh * dy + slide
            p.poly([(dx_x, dy_y - r_drop * 2), (dx_x + r_drop, dy_y), (dx_x, dy_y + r_drop), (dx_x - r_drop, dy_y)],
                   (176, 224, 255), ow=2.2, rough=0.1)


def _draw_hair(p, head, hw, hh, front=True):
    """Tousled short curly black hair matching the cricketer's hairline and wavy top."""
    cx, cy = head
    if not front:
        back = [
            (cx - hw * 1.03, cy - hh * 0.14),
            (cx - hw * 1.05, cy - hh * 0.66),
            (cx - hw * 0.64, cy - hh * 1.12),
            (cx, cy - hh * 1.24),
            (cx + hw * 0.64, cy - hh * 1.12),
            (cx + hw * 1.05, cy - hh * 0.66),
            (cx + hw * 1.03, cy - hh * 0.14),
        ]
        p.poly(back, PALETTE['hair'], ow=3.8, rough=0.4)
        return

    # Jagged wavy curly silhouette across crown (no shiny round blobs!)
    crown = [
        (cx - hw * 1.00, cy - hh * 0.16),
        (cx - hw * 1.05, cy - hh * 0.56),
        (cx - hw * 0.96, cy - hh * 0.88),
        (cx - hw * 0.82, cy - hh * 1.02),
        (cx - hw * 0.66, cy - hh * 1.15),
        (cx - hw * 0.50, cy - hh * 1.10),
        (cx - hw * 0.34, cy - hh * 1.24),
        (cx - hw * 0.16, cy - hh * 1.16),
        (cx + hw * 0.02, cy - hh * 1.30),
        (cx + hw * 0.22, cy - hh * 1.18),
        (cx + hw * 0.42, cy - hh * 1.25),
        (cx + hw * 0.58, cy - hh * 1.14),
        (cx + hw * 0.78, cy - hh * 1.12),
        (cx + hw * 0.96, cy - hh * 0.88),
        (cx + hw * 1.04, cy - hh * 0.52),
        (cx + hw * 0.98, cy - hh * 0.16),
        # Tapered wavy hairline across forehead
        (cx + hw * 0.84, cy - hh * 0.48),
        (cx + hw * 0.56, cy - hh * 0.62),
        (cx + hw * 0.24, cy - hh * 0.67),
        (cx, cy - hh * 0.60),
        (cx - hw * 0.26, cy - hh * 0.67),
        (cx - hw * 0.58, cy - hh * 0.61),
        (cx - hw * 0.86, cy - hh * 0.46),
    ]
    p.poly(crown, PALETTE['hair'], ow=3.8, rough=0.45)

    # Subtle curved hair lock highlights (crisp dark strokes, zero pebbles)
    for pts in (
        [(cx - hw * 0.54, cy - hh * 0.84), (cx - hw * 0.30, cy - hh * 0.98), (cx - hw * 0.08, cy - hh * 0.88)],
        [(cx - hw * 0.04, cy - hh * 1.02), (cx + hw * 0.22, cy - hh * 1.08), (cx + hw * 0.44, cy - hh * 0.94)],
        [(cx + hw * 0.48, cy - hh * 0.84), (cx + hw * 0.68, cy - hh * 0.92)],
    ):
        p.stroke(pts, PALETTE['hair_shine'], 3.2)


@actor('cricketer')
def cricketer(o, st):
    """Bespoke India-jersey cricketer paper-cutout actor.

    o: optional look overrides (skin, hair, top, bottom)
    st: per-frame state (pose, pose_from, pose_t, mouth, eyes, expr, walk, look, lean, t)
    """
    o = {
        'skin': PALETTE['skin'],
        'hair': PALETTE['hair'],
        'top': PALETTE['jersey'],
        'bottom': PALETTE['jersey'],
        **o,
    }
    p = Pen(CW, CH, edge=INK, ow=4.0)
    cx = CW / 2
    # Athletic adult cricketer proportions (head fits cleanly without bobblehead look; arms stay inside CW=760)
    leg_len, torso_len, sw, lr, arm_len = 372, 308, 96, 23, 122
    hw, hh = 88, 108

    walk = st.get('walk')
    bob = abs(math.sin(walk)) * 12 if walk is not None else 0
    breathe = math.sin(st.get('t', 0) * 2 * math.pi / 3) * 2.5
    hip = FEET - 14 - leg_len - bob
    sh = hip - torso_len - breathe
    nod = {'A': -5, 'O': -4, 'E': -2.5, 'small': 0}.get(st.get('mouth'), 1.5 if st.get('mouth') else 0)
    head = (
        cx + st.get('lean', 0) * 9 + nod * 0.4,
        sh - hh - 20 + nod + (10 if st.get('expr') == 'sad' else 0),
    )

    a = POSES[st.get('pose_from', 'rest')]
    b = POSES[st.get('pose', 'rest')]
    pt = st.get('pose_t', 1.0)
    arms = {}
    for side, sgn in (('b', -1), ('f', 1)):
        s = a[side][0] + (b[side][0] - a[side][0]) * pt
        e = a[side][1] + (b[side][1] - a[side][1]) * pt
        if walk is not None and st.get('pose', 'rest') == 'rest':
            # Natural outward-angled arm swing during walk (never crosses inward over waist)
            s = sgn * 20 + math.sin(walk + (0 if sgn < 0 else math.pi)) * 14
            e = sgn * 6
        if st.get('pose') == 'wave' and side == 'f':
            e += math.sin(st.get('t', 0) * 12) * 18 * pt
        root = (cx + sgn * sw * 0.90, sh + 32)
        elbow = polar(root, s, arm_len)
        wrist = polar(elbow, s + e, arm_len * 0.92)
        arms[side] = (root, elbow, wrist, s + e, (b if pt > 0.5 else a)['h' + side])

    _draw_hair(p, head, hw, hh, front=False)
    front_first = arms['b'][2][1] < sh + torso_len * 0.85
    if not front_first:
        _draw_cricketer_arm(p, 'b', *arms['b'], o, lr)

    _draw_legs_and_shorts(p, cx, hip, leg_len, walk, o)
    _draw_jersey(p, cx, sh, hip, o)
    if front_first:
        _draw_cricketer_arm(p, 'b', *arms['b'], o, lr)

    # Athletic muscular neck
    p.poly([
        (cx - 33, sh + 12),
        (cx + 33, sh + 12),
        (head[0] + 34, head[1] + hh * 0.72),
        (head[0] - 34, head[1] + hh * 0.72),
    ], o['skin'], ow=3.8, rough=0.2)

    # Both ears
    for sgn in (-1, 1):
        ex_ear = head[0] + sgn * hw * 0.98
        ey_ear = head[1] + hh * 0.12
        p.oval(ex_ear, ey_ear, hw * 0.18, hh * 0.22, o['skin'], ow=3.6, rough=0.15)
        p.stroke([(ex_ear - sgn * 3, ey_ear - 10), (ex_ear + sgn * 2, ey_ear + 2), (ex_ear - sgn * 2, ey_ear + 11)],
                 PALETTE['skin_shade'], 2.8)

    # Athletic tapered jawline matching reference
    hx, hy = head
    jaw = [
        (hx - hw * 0.92, hy - hh * 0.45),
        (hx - hw * 0.58, hy - hh * 0.95),
        (hx, hy - hh * 1.05),
        (hx + hw * 0.58, hy - hh * 0.95),
        (hx + hw * 0.92, hy - hh * 0.45),
        (hx + hw * 0.94, hy + hh * 0.08),
        (hx + hw * 0.73, hy + hh * 0.55),
        (hx + hw * 0.36, hy + hh * 0.90),
        (hx, hy + hh * 0.98),
        (hx - hw * 0.36, hy + hh * 0.90),
        (hx - hw * 0.73, hy + hh * 0.55),
        (hx - hw * 0.94, hy + hh * 0.08),
    ]
    p.poly(jaw, o['skin'], ow=4.0, rough=0.25)

    _cricketer_face(p, head, hw, hh, o, st)
    _draw_hair(p, head, hw, hh, front=True)
    _draw_cricketer_arm(p, 'f', *arms['f'], o, lr)

    im = p.finish(0.0)
    face_box = (head[0] - hw, head[1] - hh, head[0] + hw, head[1] + hh)
    return im, face_box
