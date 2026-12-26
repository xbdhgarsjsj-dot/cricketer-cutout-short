#!/usr/bin/env python3
"""Render character preview sheets for user review before creating a video."""
import os
import sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rigs  # noqa: E402
import custom_parts  # noqa: F401, E402

FONT_PATH = os.path.join(HERE, '..', 'assets', 'anton-latin-400-normal.woff')


def make_tile(label, st, w=560, h=960, crop_face=False):
    im, face = rigs.ACTORS['cricketer']({}, st)
    if crop_face:
        fx0, fy0, fx1, fy1 = face
        cx, cy = (fx0 + fx1) / 2, (fy0 + fy1) / 2
        box = (int(cx - 175), int(cy - 200), int(cx + 175), int(cy + 190))
        im = im.crop(box).resize((w, w), Image.LANCZOS)
        tile = Image.new('RGB', (w, w + 70), (247, 248, 252))
        tile.paste(im, (0, 62), im)
    else:
        tile = Image.new('RGB', (w, h), (247, 248, 252))
        # Subtle shadow on floor
        d0 = ImageDraw.Draw(tile)
        d0.ellipse([w // 2 - 120, h - 75, w // 2 + 120, h - 35], fill=(224, 228, 236))
        scale = min((w - 10) / im.width, (h - 70) / im.height)
        nw, nh = int(im.width * scale), int(im.height * scale)
        im_r = im.resize((nw, nh), Image.LANCZOS)
        tile.paste(im_r, ((w - nw) // 2, h - nh - 30), im_r)

    d = ImageDraw.Draw(tile)
    ft = ImageFont.truetype(FONT_PATH, 32 if not crop_face else 28)
    d.rectangle([0, 0, tile.width, 56], fill=(24, 42, 86))
    d.text((tile.width // 2, 28), label, font=ft, fill=(255, 255, 255), anchor='mm')
    return tile


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else 'preview_out'
    os.makedirs(out, exist_ok=True)

    # 1. Three main preview poses requested by the user: front, talking mouth, raised hand
    p1 = make_tile('SAAMNE KA POSE', dict(pose='rest', mouth='closed', expr='neutral', t=0.0))
    p2 = make_tile('BOLTA MOOH (A)', dict(pose='explain', mouth='A', expr='happy', look=1, t=0.4))
    p3 = make_tile('HAATH UTHA HUA', dict(pose='wave', mouth='smile', expr='happy', look=1, t=0.3))
    strip = Image.new('RGB', (p1.width * 3, p1.height), (255, 255, 255))
    for i, t_im in enumerate((p1, p2, p3)):
        strip.paste(t_im, (i * p1.width, 0))
    strip.save(os.path.join(out, 'char_3poses.png'))

    # 2. Full verification sheet: lip-sync (closed, small, A, O, E), blink, expressions, walk
    face_tiles = [
        make_tile('MOUTH: CLOSED', dict(mouth='closed', expr='neutral', t=0.0), w=320, crop_face=True),
        make_tile('MOUTH: SMALL', dict(mouth='small', expr='neutral', t=0.1), w=320, crop_face=True),
        make_tile('MOUTH: A', dict(mouth='A', expr='neutral', t=0.2), w=320, crop_face=True),
        make_tile('MOUTH: O', dict(mouth='O', expr='neutral', t=0.3), w=320, crop_face=True),
        make_tile('MOUTH: E', dict(mouth='E', expr='neutral', t=0.4), w=320, crop_face=True),
        make_tile('BLINK (EYES CLOSED)', dict(eyes='closed', expr='neutral', t=0.0), w=320, crop_face=True),
        make_tile('EXPR: HAPPY', dict(expr='happy', t=0.0), w=320, crop_face=True),
        make_tile('EXPR: LAUGH', dict(expr='laugh', t=0.0), w=320, crop_face=True),
        make_tile('EXPR: ANGRY', dict(expr='angry', t=0.0), w=320, crop_face=True),
        make_tile('EXPR: SAD', dict(expr='sad', t=0.0), w=320, crop_face=True),
        make_tile('EXPR: SHOCKED', dict(expr='shocked', t=0.0), w=320, crop_face=True),
        make_tile('EXPR: SMUG', dict(expr='smug', t=0.0), w=320, crop_face=True),
    ]
    body_tiles = [
        make_tile('POSE: POINT', dict(pose='point', mouth='E', expr='neutral', t=0.2), w=320, h=540),
        make_tile('POSE: BOTH UP', dict(pose='both_up', mouth='A', expr='laugh', t=0.2), w=320, h=540),
        make_tile('POSE: THINK', dict(pose='think', mouth='closed', expr='smug', t=0.2), w=320, h=540),
        make_tile('WALKING MID-STRIDE', dict(pose='rest', walk=1.2, mouth='closed', expr='happy', t=0.5), w=320, h=540),
    ]
    cols = 4
    rows_f = 3
    fw, fh = face_tiles[0].size
    bw, bh = body_tiles[0].size
    sheet = Image.new('RGB', (cols * fw, rows_f * fh + bh), (255, 255, 255))
    for i, t_im in enumerate(face_tiles):
        sheet.paste(t_im, ((i % cols) * fw, (i // cols) * fh))
    for i, t_im in enumerate(body_tiles):
        sheet.paste(t_im, (i * bw, rows_f * fh))
    sheet.save(os.path.join(out, 'char_all_checks.png'))
    print('Saved char_3poses.png and char_all_checks.png in', out)


if __name__ == '__main__':
    main()
