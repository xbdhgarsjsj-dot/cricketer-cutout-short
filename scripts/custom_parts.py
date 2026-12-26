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

INK = (34, 26, 32)

# Sampled & balanced paper-cutout palette from the reference character image
PALETTE = {
    'skin': '#F6B07B',
    'skin_lit': '#FAD0A9',
    'skin_shade': '#D78A58',
    'stubble': '#C8845A',
    'stubble_tick': '#5E4234',
    'lip_upper': '#B66B5B',
    'lip_lower': '#D18270',
    'hair': '#181414',
    'hair_curl': '#282224',
    'brow': '#1A1516',
    'jersey': '#117CEE',
    'jersey_lit': '#2B98FA',
    'jersey_dark': '#0B5DC4',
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


def _oval_pts(cx, cy, rx, ry, n=36):
    return [(cx + rx * math.cos(2 * math.pi * i / n), cy + ry * math.sin(2 * math.pi * i / n)) for i in range(n)]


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
    palm = (wrist[0] + ux * r * 0.92, wrist[1] + uy * r * 0.92)
    fingers = {
        'open': [(-56, 1.55), (-22, 1.85), (6, 1.95), (34, 1.75), (86, 1.32)],
        'point': [(0, 2.35), (84, 1.05)],
        'fist': [(68, 0.85)],
        'relaxed': [(-24, 1.15), (-4, 1.28), (16, 1.18), (62, 0.95)],
    }[shape]
    ends = [polar(palm, ang + off, r * ln) for off, ln in fingers]
    for e in ends:
        p.stroke([palm, e], p.edge, r * 0.50 + p.ow * 1.45)
    p.oval(palm[0], palm[1], r * 0.96, r * 0.94, skin, ow=p.ow * 0.85, rough=0.35)
    for e in ends:
        p.stroke([palm, e], skin, r * 0.50)


def _draw_wrist_bracelets(p, wrist, ang, r):
    """Black rubber band + beaded bracelet on the wearer's right wrist (viewer's left)."""
    a = math.radians(ang)
    # Direction along forearm (from elbow toward wrist) and perpendicular across wrist
    ux, uy = math.sin(a), math.cos(a)
    nx, ny = math.cos(a), -math.sin(a)
    hw = r * 1.06

    # Black rubber band near wrist
    c1 = (wrist[0] - ux * 8, wrist[1] - uy * 8)
    band1 = [
        (c1[0] - nx * hw - ux * 4.5, c1[1] - ny * hw - uy * 4.5),
        (c1[0] + nx * hw - ux * 4.5, c1[1] + ny * hw - uy * 4.5),
        (c1[0] + nx * hw + ux * 4.5, c1[1] + ny * hw + uy * 4.5),
        (c1[0] - nx * hw + ux * 4.5, c1[1] - ny * hw + uy * 4.5),
    ]
    p.poly(band1, PALETTE['band_black'], ow=2.5, rough=0.2)

    # Thin beaded mala bracelet slightly higher on forearm
    c2 = (wrist[0] - ux * 19, wrist[1] - uy * 19)
    for i, t in enumerate(np.linspace(-0.85, 0.85, 6)):
        bx = c2[0] + nx * hw * t
        by = c2[1] + ny * hw * t
        col = PALETTE['bead_light'] if i % 2 == 0 else PALETTE['bead_dark']
        p.oval(bx, by, 4.2, 4.2, col, ow=1.8, rough=0.0)


def _draw_shoe(p, ankle, side_dir, walk_mode):
    """Clean white-and-blue athletic cricket sneaker with orange stripe."""
    ax, ay = ankle
    # Facing direction: point slightly outward when standing front, or forward (+1) when walking
    d = 1 if walk_mode else side_dir
    sole_y = ay + 20
    # Shoe upper cutout
    upper = [
        (ax - 18 * d, ay - 2),
        (ax + 16 * d, ay - 2),
        (ax + 44 * d, ay + 9),
        (ax + 46 * d, sole_y - 3),
        (ax - 22 * d, sole_y - 3),
    ]
    p.poly(upper, PALETTE['white'], ow=3.6, rough=0.25)
    # Blue heel counter layer
    heel = [
        (ax - 18 * d, ay - 1),
        (ax - 1 * d, ay + 2),
        (ax - 4 * d, sole_y - 4),
        (ax - 21 * d, sole_y - 4),
    ]
    p.poly(heel, PALETTE['jersey'], ow=2.2, rough=0.15)
    # Orange sporty side flash
    p.stroke([(ax + 4 * d, ay + 10), (ax + 28 * d, ay + 12)], PALETTE['orange'], 5)
    # Sole
    p.poly(_rect(min(ax - 23 * d, ax + 47 * d), sole_y - 4, max(ax - 23 * d, ax + 47 * d), sole_y + 4),
           PALETTE['shoe_sole'], ow=2.5, rough=0.15)


def _draw_legs_and_shorts(p, cx, hip, leg_len, walk, o):
    """Athletic India-blue track pants with orange pocket piping and shoes."""
    feet_pts = []
    leg_data = []
    for sgn, phase in ((-1, math.pi), (1, 0)):
        if walk is not None:
            swing = math.sin(walk + phase) * 19
            lift = max(0, math.cos(walk + phase)) * 22
            hip_x = cx + sgn * 38
            ankle_x = hip_x + math.sin(math.radians(swing)) * leg_len
            ankle_y = FEET - 22 - lift
            # Subtle knee bend forward during stride
            knee_bend = max(0, math.cos(walk + phase)) * 24
            knee_x = (hip_x + ankle_x) / 2 + knee_bend
            knee_y = (hip + ankle_y) / 2 - lift * 0.25
        else:
            hip_x = cx + sgn * 45
            knee_x = cx + sgn * 50
            ankle_x = cx + sgn * 54
            knee_y = hip + leg_len * 0.48
            ankle_y = FEET - 22
        leg_data.append((sgn, (hip_x, hip + 14), (knee_x, knee_y), (ankle_x, ankle_y)))
        feet_pts.append((ankle_x, ankle_y))

    # Draw shoes behind/under pant cuffs
    for sgn, _, _, ankle in leg_data:
        _draw_shoe(p, ankle, sgn, walk is not None)

    # Draw tailored paper-cutout pant legs (thigh -> knee -> ankle)
    for sgn, hp, kn, ak in leg_data:
        w_hip, w_knee, w_ank = 45, 34, 26
        pant_poly = [
            (hp[0] - w_hip, hp[1]),
            (hp[0] + w_hip, hp[1]),
            (kn[0] + w_knee, kn[1]),
            (ak[0] + w_ank, ak[1]),
            (ak[0] - w_ank, ak[1]),
            (kn[0] - w_knee, kn[1]),
        ]
        p.poly(pant_poly, o['bottom'], ow=4.0, rough=0.35)
        # Subtle inner crease line
        p.stroke([(kn[0] - sgn * 6, kn[1] - 10), (ak[0] - sgn * 4, ak[1] - 20)], PALETTE['jersey_dark'], 2.5)
        # Small white swoosh on viewer's right thigh (matching reference)
        if sgn > 0:
            _swoosh(p, hp[0] + 12, hp[1] + 150, scale=0.95, flip=1)

    # Upper pelvis/shorts block overlapping leg tops
    pelvis = [
        (cx - 88, hip - 6),
        (cx + 88, hip - 6),
        (cx + 95, hip + 108),
        (cx + 12, hip + 114),
        (cx, hip + 88),
        (cx - 12, hip + 114),
        (cx - 95, hip + 108),
    ]
    p.poly(pelvis, o['bottom'], ow=4.2, rough=0.35)

    # Bright orange diagonal pocket piping + white zip tab on both hips
    for sgn in (-1, 1):
        p0 = (cx + sgn * 68, hip + 26)
        p1 = (cx + sgn * 91, hip + 94)
        p.stroke([p0, p1], PALETTE['orange'], 7.5)
        p.stroke([(p0[0] - sgn * 6, p0[1] - 2), (p0[0] + sgn * 5, p0[1] + 2)], PALETTE['white'], 4.5)

    # Elastic ribbed waistband
    p.poly([
        (cx - 87, hip - 26),
        (cx + 87, hip - 26),
        (cx + 90, hip + 6),
        (cx - 90, hip + 6),
    ], PALETTE['jersey_dark'], ow=3.8, rough=0.25)
    for gx in range(-68, 72, 22):
        p.stroke([(cx + gx, hip - 23), (cx + gx, hip + 3)], PALETTE['jersey'], 2.5)


def _draw_jersey(p, cx, sh, hip, o):
    """Layered India cricket jersey: torso, tonal waves, orange stripes, collar, badges, INDIA text."""
    # Main torso cutout with V-tapered shoulders and slight bloused tuck above waist
    torso = [
        (cx - 42, sh - 6),
        (cx + 42, sh - 6),
        (cx + 106, sh + 28),
        (cx + 96, sh + 148),
        (cx + 91, hip - 24),
        (cx + 84, hip - 14),
        (cx - 84, hip - 14),
        (cx - 91, hip - 24),
        (cx - 96, sh + 148),
        (cx - 106, sh + 28),
    ]
    p.poly(torso, o['top'], ow=4.2, rough=0.35)

    # Tonal deep-blue diagonal stripe accent across lower chest/ribcage
    for i in range(6):
        y0 = sh + 150 + i * 19
        y1 = y0 + 55
        if y1 < hip - 22:
            p.stroke([(cx - 82, y1), (cx + 80, y0 - 30)], PALETTE['jersey_dark'], 4.2)

    # Left-chest (viewer's left) vertical orange stripes bounded cleanly below diagonal split
    for sx in range(-84, -10, 9):
        # Shoulder top y slopes gently from collar (-42, sh-6) out to (-106, sh+28)
        top_y = sh + 2 + max(0, (-sx - 42) * 0.42)
        # Diagonal split runs from (cx-10, sh+6) down-left to (cx-88, sh+142)
        split_y = sh + 6 + (-sx - 10) * 1.75
        bot_y = min(hip - 42, split_y)
        if bot_y > top_y + 10:
            p.stroke([(cx + sx, top_y), (cx + sx, bot_y)], PALETTE['orange'], 4.0)

    # Right-chest (viewer's right) diagonal orange stripes radiating from collar
    for i in range(6):
        x0 = cx + 8 + i * 11
        y0 = sh + 10 + i * 3
        x1 = cx + 2 + i * 4
        y1 = sh + 66 - i * 4
        if y1 > y0 + 8:
            p.stroke([(x0, y0), (x1, y1)], PALETTE['orange'], 3.8)

    # T20 World Twenty20 patch (viewer's left chest)
    px, py = cx - 49, sh + 96
    p.poly([(px - 22, py - 24), (px + 22, py - 24), (px + 20, py + 24), (px - 20, py + 24)],
           PALETTE['navy'], ow=2.5, rough=0.15)
    # Stylized white lotus/trophy crown petals + mini T20 bar
    for ang in (-48, -24, 0, 24, 48):
        tip = (px + math.sin(math.radians(ang)) * 15, py + 2 - math.cos(math.radians(ang)) * 17)
        p.stroke([(px, py + 2), tip], PALETTE['white'], 3.5)
    p.poly(_rect(px - 15, py + 6, px + 15, py + 17), PALETTE['white'], edge=False, rough=0.0)
    p.d = ImageDraw.Draw(p.im)
    p.d.text((px * SS, (py + 11.5) * SS), 'T20', font=_font(10), fill=(18, 52, 126), anchor='mm')

    # Gold-rimmed round BCCI-style crest (viewer's right chest)
    bx, by = cx + 52, sh + 92
    star_outer = [
        (bx + (24 if i % 2 == 0 else 19) * math.cos(i * math.pi / 12),
         by + (24 if i % 2 == 0 else 19) * math.sin(i * math.pi / 12))
        for i in range(24)
    ]
    p.poly(star_outer, PALETTE['gold'], ow=2.4, rough=0.0)
    p.oval(bx, by, 16, 16, PALETTE['navy'], ow=1.8, rough=0.0)
    p.oval(bx, by, 10.5, 10.5, PALETTE['sky_crest'], edge=False, rough=0.0)
    star_inner = [
        (bx + (7 if i % 2 == 0 else 3) * math.cos(i * math.pi / 5 - math.pi / 2),
         by + (7 if i % 2 == 0 else 3) * math.sin(i * math.pi / 5 - math.pi / 2))
        for i in range(10)
    ]
    p.poly(star_inner, PALETTE['gold'], edge=False, rough=0.0)

    # Center chest bold "INDIA" lettering (crisp navy + white border + bright orange fill)
    ix, iy = cx, sh + 156
    ft = _font(44)
    p.d = ImageDraw.Draw(p.im)
    p.d.text((ix * SS, iy * SS), 'INDIA', font=ft, fill=(14, 42, 108),
             anchor='mm', stroke_width=int(6 * SS), stroke_fill=(14, 42, 108))
    p.d.text((ix * SS, iy * SS), 'INDIA', font=ft, fill=(255, 255, 255),
             anchor='mm', stroke_width=int(3.6 * SS), stroke_fill=(255, 255, 255))
    p.d.text((ix * SS, iy * SS), 'INDIA', font=ft, fill=(251, 116, 16), anchor='mm')

    # Mandarin collar & front placket with button
    p.poly([
        (cx - 43, sh - 12),
        (cx - 10, sh + 10),
        (cx + 10, sh + 10),
        (cx + 43, sh - 12),
        (cx + 46, sh + 10),
        (cx + 8, sh + 30),
        (cx - 8, sh + 30),
        (cx - 46, sh + 10),
    ], PALETTE['jersey_lit'], ow=3.4, rough=0.2)
    # Short placket + small blue button
    p.poly(_rect(cx - 9, sh + 16, cx + 9, sh + 72), PALETTE['jersey_dark'], ow=2.8, rough=0.1)
    p.oval(cx - 1, sh + 46, 4.5, 4.5, PALETTE['jersey_lit'], ow=1.8, rough=0.0)


def _draw_cricketer_arm(p, side, root, elbow, wrist, ang, hand_shape, o, lr):
    """Draw short-sleeved athletic arm: bare muscular forearm + tailored blue sleeve."""
    # Bare upper-to-lower arm
    p.limb([root, elbow, wrist], lr * 0.96, o['skin'])
    # Wrist bracelets on viewer's left arm ('b')
    if side == 'b':
        _draw_wrist_bracelets(p, wrist, ang, lr)
    # Hand
    _cricketer_hand(p, wrist, ang, hand_shape, o['skin'], lr * 1.12)

    # Tailored short sleeve paper-cutout polygon aligned along shoulder -> elbow
    dx, dy = elbow[0] - root[0], elbow[1] - root[1]
    seg_len = math.hypot(dx, dy) or 1.0
    ux, uy = dx / seg_len, dy / seg_len
    nx, ny = -uy, ux
    slv_end = (root[0] + ux * seg_len * 0.56, root[1] + uy * seg_len * 0.56)
    r_sh = lr * 1.48
    r_cuff = lr * 1.28
    # Extend root slightly inward so sleeve overlaps shoulder cleanly
    slv_top = (root[0] - ux * 16, root[1] - uy * 16)
    sleeve_poly = [
        (slv_top[0] - nx * r_sh, slv_top[1] - ny * r_sh),
        (slv_top[0] + nx * r_sh, slv_top[1] + ny * r_sh),
        (slv_end[0] + nx * r_cuff, slv_end[1] + ny * r_cuff),
        (slv_end[0] - nx * r_cuff, slv_end[1] - ny * r_cuff),
    ]
    p.poly(sleeve_poly, o['top'], ow=4.0, rough=0.3)
    # Cuff hem line
    p.stroke([
        (slv_end[0] - nx * (r_cuff - 3) - ux * 5, slv_end[1] - ny * (r_cuff - 3) - uy * 5),
        (slv_end[0] + nx * (r_cuff - 3) - ux * 5, slv_end[1] + ny * (r_cuff - 3) - uy * 5),
    ], PALETTE['jersey_dark'], 2.5)
    # White sleeve swooshes (2 stacked on viewer's left 'b', 1 on viewer's right 'f')
    outer = -1 if side == 'b' else 1
    mid_slv = ((slv_top[0] + slv_end[0]) * 0.5, (slv_top[1] + slv_end[1]) * 0.5)
    sx_base = mid_slv[0] + nx * r_cuff * 0.42 * outer
    sy_base = mid_slv[1] + ny * r_cuff * 0.42 * outer
    if side == 'b':
        _swoosh(p, sx_base - ux * 10, sy_base - uy * 10, scale=0.65, flip=1)
        _swoosh(p, sx_base + ux * 11, sy_base + uy * 11, scale=0.65, flip=1)
    else:
        _swoosh(p, sx_base + ux * 4, sy_base + uy * 4, scale=0.72, flip=-1)


def _cricketer_mouth(p, cx, cy, w, shape):
    """Natural two-tone lips when closed + clear lip-sync visemes (small, A, O, E, smile, frown)."""
    dark = (108, 30, 36)
    tongue = (224, 96, 98)
    teeth = (250, 248, 244)
    if shape == 'closed':
        # Natural upper & fuller lower lip matching reference
        p.poly([
            (cx - w * 0.42, cy + 1),
            (cx - w * 0.14, cy - 6),
            (cx, cy - 3),
            (cx + w * 0.14, cy - 6),
            (cx + w * 0.42, cy + 1),
            (cx + w * 0.18, cy + 2),
            (cx - w * 0.18, cy + 2),
        ], PALETTE['lip_upper'], ow=2.2, rough=0.15)
        p.poly([
            (cx - w * 0.34, cy + 2),
            (cx + w * 0.34, cy + 2),
            (cx + w * 0.18, cy + 12),
            (cx - w * 0.18, cy + 12),
        ], PALETTE['lip_lower'], ow=2.2, rough=0.15)
        p.stroke([(cx - w * 0.42, cy + 1), (cx, cy + 3), (cx + w * 0.42, cy + 1)], p.edge, 3.8)
    elif shape == 'smile':
        p.stroke([
            (cx - w * 0.50, cy - 5),
            (cx - w * 0.20, cy + 8),
            (cx + w * 0.20, cy + 8),
            (cx + w * 0.50, cy - 5),
        ], p.edge, 5.2)
    elif shape == 'frown':
        p.stroke([
            (cx - w * 0.40, cy + 9),
            (cx, cy - 4),
            (cx + w * 0.40, cy + 9),
        ], p.edge, 5.2)
    elif shape == 'O':
        p.oval(cx, cy + 5, w * 0.28, w * 0.34, PALETTE['lip_lower'], ow=3.2, rough=0.15)
        p.oval(cx, cy + 5, w * 0.21, w * 0.27, dark, ow=3.5, rough=0.1)
        p.oval(cx, cy + 16, w * 0.14, w * 0.09, tongue, edge=False, rough=0.0)
    else:
        hw, hh = {'small': (0.34, 0.16), 'A': (0.48, 0.44), 'E': (0.56, 0.23)}[shape]
        top = [(cx - w * hw, cy), (cx + w * hw, cy)]
        curve = [(cx + w * hw * math.cos(t), cy + w * hh * math.sin(t)) for t in np.linspace(0, math.pi, 14)]
        # Outer lip frame
        lip_pts = [(cx - w * (hw + 0.07), cy - 3), (cx + w * (hw + 0.07), cy - 3)] + [
            (cx + w * (hw + 0.07) * math.cos(t), cy + w * (hh + 0.09) * math.sin(t)) for t in np.linspace(0, math.pi, 14)
        ][1:-1]
        p.poly(lip_pts, PALETTE['lip_lower'], ow=2.5, rough=0.15)
        p.poly(top + curve[1:-1], dark, ow=3.8, rough=0.15)
        if shape in ('A', 'E'):
            p.poly([
                (cx - w * hw * 0.72, cy + 2),
                (cx + w * hw * 0.72, cy + 2),
                (cx + w * hw * 0.56, cy + w * 0.09),
                (cx - w * hw * 0.56, cy + w * 0.09),
            ], teeth, edge=False, rough=0.0)
        if shape == 'A':
            p.oval(cx, cy + w * hh * 0.68, w * 0.21, w * 0.10, tongue, edge=False, rough=0.0)


def _cricketer_face(p, head, hw, hh, o, st):
    """Almond eyes, sculpted black eyebrows, defined nose, stubble, and lip-sync mouth."""
    cx, cy = head
    ex, er = hw * 0.41, hw * 0.175
    ey = cy - hh * 0.05
    look = st.get('look', 0) * er * 0.22
    expr, eyes = st.get('expr', 'neutral'), st.get('eyes', 'open')

    # Subtle jaw/chin stubble contour + crisp stubble ticks (kept flat <=22px to avoid cardboard rim)
    p.oval(cx, cy + hh * 0.78, hw * 0.42, 9.5, PALETTE['stubble'], edge=False, rough=0.0)
    p.oval(cx, cy + hh * 0.39, hw * 0.32, 7.0, PALETTE['stubble'], edge=False, rough=0.0)
    for row in range(3):
        yy = cy + hh * (0.64 + row * 0.11)
        span = 0.60 - row * 0.16
        for dx in np.linspace(-span, span, 9 - row * 2):
            xx = cx + dx * hw
            p.stroke([(xx, yy), (xx, yy + 3.0)], PALETTE['stubble_tick'], 1.7)
    for dx in np.linspace(-0.26, 0.26, 7):
        xx = cx + dx * hw
        p.stroke([(xx, cy + hh * 0.37), (xx, cy + hh * 0.42)], PALETTE['stubble_tick'], 1.7)

    # Eyes (almond-shaped athletic eyes + blink + expressions)
    for sgn in (-1, 1):
        x = cx + sgn * ex
        if eyes == 'closed' or expr == 'sleep':
            p.stroke([(x - er * 0.95, ey + 2), (x, ey + er * 0.38), (x + er * 0.95, ey + 2)], p.edge, 5.2)
        elif expr == 'laugh':
            p.stroke([(x - er * 0.95, ey + 3), (x, ey - er * 0.42), (x + er * 0.95, ey + 3)], p.edge, 5.5)
        else:
            r = er * (1.16 if expr == 'shocked' else 1.0)
            sclera = [
                (x - r * 1.15, ey + 1),
                (x - r * 0.45, ey - r * 0.62),
                (x + r * 0.45, ey - r * 0.62),
                (x + r * 1.15, ey + 1),
                (x + r * 0.45, ey + r * 0.56),
                (x - r * 0.45, ey + r * 0.56),
            ]
            p.poly(sclera, (255, 255, 255), ow=2.8, rough=0.0)
            iris_r = r * (0.42 if expr == 'shocked' else 0.54)
            p.oval(x + look, ey, iris_r, iris_r, (58, 34, 22), edge=False, rough=0.0)
            p.oval(x + look, ey, iris_r * 0.56, iris_r * 0.56, (22, 13, 10), edge=False, rough=0.0)
            p.oval(x + look + iris_r * 0.34, ey - iris_r * 0.32, iris_r * 0.24, iris_r * 0.24, (255, 255, 255), edge=False, rough=0.0)
            # Bold upper eyelid line
            p.stroke([(x - r * 1.18, ey + 1), (x - r * 0.45, ey - r * 0.64), (x + r * 0.45, ey - r * 0.64), (x + r * 1.18, ey + 1)], p.edge, 4.2)
            if eyes == 'half' or expr == 'smug':
                p.poly([(x - r * 1.25, ey - r * 0.8), (x + r * 1.25, ey - r * 0.8), (x + r * 1.25, ey - r * 0.05), (x - r * 1.25, ey - r * 0.05)],
                       o['skin'], edge=False, rough=0.0)
                p.stroke([(x - r * 1.15, ey - r * 0.05), (x + r * 1.15, ey - r * 0.05)], p.edge, 4.0)

        # Sculpted black polygon eyebrows
        tilt = {'sad': -10, 'scared': -9, 'angry': 12}.get(expr, 0)
        by = ey - er * 1.12 - (10 if expr == 'shocked' else 0)
        brow_poly = [
            (x - sgn * er * 1.15, by + tilt * 0.55 - 4.5),
            (x + sgn * er * 0.20, by - 6.0),
            (x + sgn * er * 1.20, by - tilt * 0.55 - 2.0),
            (x + sgn * er * 1.15, by - tilt * 0.55 + 3.5),
            (x + sgn * er * 0.15, by + 2.0),
            (x - sgn * er * 1.15, by + tilt * 0.55 + 3.5),
        ]
        p.poly(brow_poly, PALETTE['brow'], ow=1.5, rough=0.1)

    # Nose (lit bridge + shaded rounded tip + crisp nostril strokes)
    ny = cy + hh * 0.22
    p.stroke([(cx, ey + er * 0.15), (cx, ny - 6)], PALETTE['skin_lit'], 7.0)
    p.poly([(cx - 12, ny - 4), (cx + 12, ny - 4), (cx + 16, ny + 7), (cx, ny + 12), (cx - 16, ny + 7)],
           PALETTE['skin_shade'], edge=False, rough=0.15)
    p.stroke([(cx - 14, ny + 5), (cx - 6, ny + 9), (cx, ny + 11), (cx + 6, ny + 9), (cx + 14, ny + 5)], p.edge, 3.6)

    # Mouth (lip-sync overrides default expression mouth)
    mshape = st.get('mouth') or {
        'happy': 'smile',
        'laugh': 'A',
        'sad': 'frown',
        'angry': 'frown',
        'shocked': 'O',
        'scared': 'small',
    }.get(expr, 'closed')
    _cricketer_mouth(p, cx, cy + hh * 0.54, hw * 0.62, mshape)

    # Tears / sweat expression overlays
    if expr == 'sad' or st.get('tears'):
        for sgn in (-1, 1):
            x = cx + sgn * ex
            p.limb([(x, ey + er * 0.8), (x + sgn * 3, ey + er * 0.8 + 34 + 16 * (st.get('t', 0) % 1))], 5.5, (168, 210, 242))
    if expr in ('scared', 'shocked'):
        slide = (st.get('t', 0) * 60) % 30
        for dx, dy, r_drop in ((0.96, -0.52, 11), (1.14, -0.25, 9)):
            dx_x, dy_y = cx + hw * dx, cy + hh * dy + slide
            p.poly([(dx_x, dy_y - r_drop * 2), (dx_x + r_drop, dy_y), (dx_x, dy_y + r_drop), (dx_x - r_drop, dy_y)],
                   (176, 224, 255), ow=2.5, rough=0.15)


def _draw_hair(p, head, hw, hh, front=True):
    """Layered wavy/curly black hair matching the cricketer's short curly style."""
    cx, cy = head
    if not front:
        # Back hair silhouette behind upper ears & temples
        back = [
            (cx - hw * 1.04, cy - hh * 0.12),
            (cx - hw * 1.06, cy - hh * 0.68),
            (cx - hw * 0.65, cy - hh * 1.12),
            (cx, cy - hh * 1.24),
            (cx + hw * 0.65, cy - hh * 1.12),
            (cx + hw * 1.06, cy - hh * 0.68),
            (cx + hw * 1.04, cy - hh * 0.12),
        ]
        p.poly(back, PALETTE['hair'], ow=4.0, rough=0.45)
        return

    # Curly top & temple hairline cutout
    crown = [
        (cx - hw * 1.02, cy - hh * 0.18),
        (cx - hw * 1.06, cy - hh * 0.56),
        (cx - hw * 0.94, cy - hh * 0.88),
        (cx - hw * 0.72, cy - hh * 1.08),
        (cx - hw * 0.44, cy - hh * 1.22),
        (cx - hw * 0.18, cy - hh * 1.15),
        (cx + 2, cy - hh * 1.28),
        (cx + hw * 0.28, cy - hh * 1.18),
        (cx + hw * 0.56, cy - hh * 1.22),
        (cx + hw * 0.82, cy - hh * 1.02),
        (cx + hw * 1.02, cy - hh * 0.74),
        (cx + hw * 1.04, cy - hh * 0.34),
        (cx + hw * 0.96, cy - hh * 0.18),
        # Tapered wavy hairline across forehead
        (cx + hw * 0.86, cy - hh * 0.46),
        (cx + hw * 0.60, cy - hh * 0.62),
        (cx + hw * 0.25, cy - hh * 0.66),
        (cx, cy - hh * 0.58),
        (cx - hw * 0.28, cy - hh * 0.66),
        (cx - hw * 0.62, cy - hh * 0.60),
        (cx - hw * 0.88, cy - hh * 0.44),
    ]
    p.poly(crown, PALETTE['hair'], ow=4.0, rough=0.45)

    # Layered curl tufts for paper-cutout depth on top of hair
    for tx, ty, rx, ry in (
        (cx - hw * 0.36, cy - hh * 0.94, 24, 15),
        (cx + hw * 0.08, cy - hh * 0.98, 28, 16),
        (cx + hw * 0.48, cy - hh * 0.88, 22, 14),
    ):
        p.oval(tx, ty, rx, ry, PALETTE['hair_curl'], ow=2.2, rough=0.4)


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
    p = Pen(CW, CH, edge=INK, ow=4.2)
    cx = CW / 2
    leg_len, torso_len, sw, lr, arm_len = 355, 295, 102, 25, 136
    hw, hh = 102, 121  # half-width / half-height of head

    walk = st.get('walk')
    bob = abs(math.sin(walk)) * 12 if walk is not None else 0
    breathe = math.sin(st.get('t', 0) * 2 * math.pi / 3) * 2.5
    hip = FEET - 14 - leg_len - bob
    sh = hip - torso_len - breathe
    nod = {'A': -6, 'O': -4, 'E': -2.5, 'small': 0}.get(st.get('mouth'), 1.5 if st.get('mouth') else 0)
    head = (
        cx + st.get('lean', 0) * 9 + nod * 0.4,
        sh - hh - 18 + nod + (12 if st.get('expr') == 'sad' else 0),
    )

    # Interpolate arm poses with overshoot
    a = POSES[st.get('pose_from', 'rest')]
    b = POSES[st.get('pose', 'rest')]
    pt = st.get('pose_t', 1.0)
    arms = {}
    for side, sgn in (('b', -1), ('f', 1)):
        s = a[side][0] + (b[side][0] - a[side][0]) * pt
        e = a[side][1] + (b[side][1] - a[side][1]) * pt
        if walk is not None and st.get('pose', 'rest') == 'rest':
            s += math.sin(walk + (0 if sgn < 0 else math.pi)) * 22
        if st.get('pose') == 'wave' and side == 'f':
            e += math.sin(st.get('t', 0) * 12) * 18 * pt
        root = (cx + sgn * sw * 0.94, sh + 30)
        elbow = polar(root, s, arm_len)
        wrist = polar(elbow, s + e, arm_len * 0.92)
        arms[side] = (root, elbow, wrist, s + e, (b if pt > 0.5 else a)['h' + side])

    # 1. Back hair & back arm (behind torso unless raised)
    _draw_hair(p, head, hw, hh, front=False)
    front_first = arms['b'][2][1] < sh + torso_len * 0.85
    if not front_first:
        _draw_cricketer_arm(p, 'b', *arms['b'], o, lr)

    # 2. Track pants, orange hip trim, shoes & jersey torso
    _draw_legs_and_shorts(p, cx, hip, leg_len, walk, o)
    _draw_jersey(p, cx, sh, hip, o)
    if front_first:
        _draw_cricketer_arm(p, 'b', *arms['b'], o, lr)

    # 3. Athletic neck + chin shadow
    p.poly([
        (cx - 32, sh + 12),
        (cx + 32, sh + 12),
        (head[0] + 34, head[1] + hh * 0.72),
        (head[0] - 34, head[1] + hh * 0.72),
    ], o['skin'], ow=4.0, rough=0.25)

    # 4. Both ears (front-facing athletic portrait)
    for sgn in (-1, 1):
        ex_ear = head[0] + sgn * hw * 0.98
        ey_ear = head[1] + hh * 0.14
        p.oval(ex_ear, ey_ear, hw * 0.18, hh * 0.23, o['skin'], ow=3.8, rough=0.2)
        p.stroke([(ex_ear - sgn * 3, ey_ear - 12), (ex_ear + sgn * 3, ey_ear + 2), (ex_ear - sgn * 2, ey_ear + 13)],
                 PALETTE['skin_shade'], 3.0)

    # 5. Structured athletic head / jaw polygon
    hx, hy = head
    jaw = [
        (hx - hw * 0.92, hy - hh * 0.45),
        (hx - hw * 0.56, hy - hh * 0.95),
        (hx, hy - hh * 1.05),
        (hx + hw * 0.56, hy - hh * 0.95),
        (hx + hw * 0.92, hy - hh * 0.45),
        (hx + hw * 0.96, hy + hh * 0.10),
        (hx + hw * 0.80, hy + hh * 0.56),
        (hx + hw * 0.42, hy + hh * 0.90),
        (hx, hy + hh * 0.99),
        (hx - hw * 0.42, hy + hh * 0.90),
        (hx - hw * 0.80, hy + hh * 0.56),
        (hx - hw * 0.96, hy + hh * 0.10),
    ]
    p.poly(jaw, o['skin'], ow=4.2, rough=0.3)

    # 6. Face features (stubble, eyes, brows, nose, mouth) + curly front hair
    _cricketer_face(p, head, hw, hh, o, st)
    _draw_hair(p, head, hw, hh, front=True)

    # 7. Front arm
    _draw_cricketer_arm(p, 'f', *arms['f'], o, lr)

    im = p.finish(0.0)
    face_box = (head[0] - hw, head[1] - hh, head[0] + hw, head[1] + hh)
    return im, face_box
