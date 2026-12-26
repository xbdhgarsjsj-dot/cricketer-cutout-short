#!/usr/bin/env python3
"""Render a scene.json into a 1080x1920 paper-cutout video plus report.json (read by gate.py).

  python engine.py scene.json out_dir [--stills 0,45,90] [--voice voice.wav]
"""
import argparse, glob, json, math, os, random, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import rigs
from rigs import CREAM, texture, Pen

try:
    import custom_parts  # noqa: F401  (project-specific builders register themselves)
except ImportError:
    pass

W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, '..', 'assets', 'anton-latin-400-normal.woff')
CAPTION_Y = .775
# Look settings the USER may change (scene.json "style"). They change the look, never the quality floors.
STYLE = dict(caption_fill=[245, 238, 230], caption_text=[15, 9, 6], caption_highlight=[245, 52, 29],
             title_fill=[255, 214, 20], title_text=[64, 38, 4], saturation=1.22)
font = lambda s: ImageFont.truetype(FONT, s)
clamp = lambda t: max(0.0, min(1.0, t))
ease = lambda t: 4 * t ** 3 if t < .5 else 1 - (-2 * t + 2) ** 3 / 2
back = lambda t: 1 + 2.2 * (t - 1) ** 3 + 1.2 * (t - 1) ** 2      # overshoot, for gestures
MOODS = {   # sky top, sky low, ground, path  (bright, high-contrast)
    'village_day': ((52, 160, 246), (196, 238, 255), (108, 200, 36), (252, 198, 84)),
    'sunset':      ((245, 100, 100), (255, 212, 112), (186, 150, 34), (246, 164, 70)),
    'night':       ((32, 30, 112), (112, 88, 196), (22, 108, 96), (116, 88, 156)),
    'street':      ((70, 180, 240), (255, 236, 196), (236, 160, 90), (150, 130, 160)),
    'room_day':    ((255, 206, 92), (255, 164, 84), (210, 96, 52), (210, 96, 52)),
    'room_night':  ((112, 70, 196), (178, 100, 206), (158, 52, 108), (158, 52, 108)),
}
# warm glow of each place: x, y, radius, colour, power
LIGHTS = {
    'village_day': (200, 330, 900, (255, 236, 150), .30), 'sunset': (900, 600, 900, (255, 190, 90), .50),
    'night': (860, 300, 700, (170, 196, 255), .36), 'street': (880, 300, 900, (255, 232, 160), .40),
    'room_day': (170, 520, 820, (255, 244, 190), .42), 'room_night': (930, 900, 700, (255, 188, 92), .55),
}


def paste(canvas, im, x, y):
    x, y = int(round(x)), int(round(y))
    sx, sy = max(0, -x), max(0, -y)
    ex, ey = min(im.width, canvas.width - x), min(im.height, canvas.height - y)
    if ex > sx and ey > sy:
        canvas.alpha_composite(im, (x + sx, y + sy), (sx, sy, ex, ey))


# --------------------------------------------------------------- background
def cloud_sprite():
    p = Pen(340, 170, edge=CREAM, ow=0)
    for x, y, rr in ((90, 100, 62), (175, 74, 70), (258, 104, 58)):
        p.oval(x, y, rr, rr * .72, (255, 255, 255), edge=False)
    return p.finish(shadow=False)


def background(mood):
    top, low, ground, path = MOODS[mood]
    g = np.linspace(0, 1, 1100)[:, None]
    sky = np.array(top) * (1 - g) + np.array(low) * g
    im = Image.new('RGBA', (W, H), tuple(low) + (255,))
    im.paste(Image.fromarray(np.repeat(sky[:, None, :], W, 1).astype(np.uint8)), (0, 0))
    r = random.Random(11)
    p = Pen(W, H, edge=CREAM, ow=4)
    if mood.startswith('room'):
        p.poly([(-20, 1040), (W + 20, 1040), (W + 20, H + 20), (-20, H + 20)], ground)
        for x in range(-100, W + 100, 150):
            p.stroke([(x + 75, 1046), (x - 40, H)], tuple(int(c * .85) for c in ground), 4)
        p.poly([(-20, 1000), (W + 20, 1000), (W + 20, 1042), (-20, 1042)], (150, 104, 74))   # skirting
        p.oval(560, 420, 66, 66, (246, 242, 232), ow=10)                                     # clock
        p.stroke([(560, 420), (560, 378)], rigs.INK, 7)
        p.stroke([(560, 420), (592, 436)], rigs.INK, 7)
        for x, y, w, col in ((420, 560, 120, (120, 170, 214)), (590, 540, 90, (238, 190, 92)), (710, 600, 100, (142, 188, 128))):
            p.poly([(x, y), (x + w, y), (x + w, y + w * 1.2), (x, y + w * 1.2)], (138, 92, 62))
            p.poly([(x + 14, y + 14), (x + w - 14, y + 14), (x + w - 14, y + w * 1.2 - 14), (x + 14, y + w * 1.2 - 14)], col, ow=3)
            p.oval(x + w / 2, y + w * .5, w * .17, w * .17, (250, 214, 180), ow=3)
        p.poly([(740, 380), (1050, 380), (1050, 408), (740, 408)], (150, 104, 74))           # shelf
        for i, col in enumerate(((217, 83, 79), (62, 120, 180), (242, 193, 78), (110, 164, 90), (190, 110, 170), (232, 130, 60))):
            x = 760 + i * 44
            p.poly([(x, 290 + i % 3 * 18), (x + 34, 290 + i % 3 * 18), (x + 34, 378), (x, 378)], col, ow=3)
        p.poly([(70, 330), (250, 330), (250, 540), (70, 540)], (248, 246, 240))              # calendar
        p.poly([(70, 330), (250, 330), (250, 378), (70, 378)], (212, 66, 56))
        for i in range(20):
            p.oval(96 + (i % 5) * 32, 408 + (i // 5) * 34, 7, 7, (120, 110, 130), edge=False)
        p.oval(540, 1360, 430, 90, (201, 84, 92) if mood == 'room_day' else (164, 74, 112))
        p.oval(540, 1360, 300, 58, (238, 196, 96), ow=3)
    else:
        if mood == 'night':
            for _ in range(70):
                p.oval(r.randint(0, W), r.randint(20, 760), 3, 3, (250, 246, 220), edge=False)
            p.oval(860, 300, 76, 76, (244, 240, 214))
        else:
            p.oval(850, 290 if mood != 'sunset' else 560, 90, 90, (255, 222, 70), edge=False)
        dim = .62 if mood == 'night' else 1
        for cx, cy, rx, ry, col in ((150, 1140, 640, 330, (140, 208, 84)), (940, 1160, 660, 300, (70, 168, 76))):
            p.oval(cx, cy, rx, ry, tuple(int(c * dim) for c in col))
        p.poly([(-40, 1060), (300, 1030), (700, 1070), (1120, 1035), (1120, H + 40), (-40, H + 40)], ground)
        p.poly([(-40, 1215), (400, 1185), (1120, 1230), (1120, 1430), (600, 1465), (-40, 1420)], path)
        for _ in range(110):
            x = r.randint(0, W)
            y = r.choice([r.randint(1080, 1175), r.randint(1490, 1900)])
            for dx in (-12, 0, 12):
                p.stroke([(x, y), (x + dx, y - r.randint(18, 34))], tuple(int(c * .80) for c in ground), 4)
    layer = p.finish(1.0, shadow=False)
    im.alpha_composite(layer)
    return texture(im, .7)


# --------------------------------------------------------------- lip sync
def visemes(line, fps=FPS):
    """Per-frame mouth shape for a spoken line, from its Roman-script text."""
    syl = []
    for word in re.findall(r"[A-Za-z]+", line['text'].lower()):
        found = re.findall(r"([^aeiou]*)([aeiou]+)", word) or [('', 'a')]
        for onset, v in found:
            if onset[-1:] in ('m', 'b', 'p'):
                syl.append(('closed', .5))
            syl.append(({'a': 'A', 'o': 'O', 'u': 'O', 'e': 'E', 'i': 'E'}[v[0]], 1.0))
            syl.append(('small', .45))
        syl.append(('closed', .5))
    total = sum(d for _, d in syl) or 1
    n = max(1, int((line['end'] - line['start']) * fps))
    frames, t = [], 0.0
    for shape, d in syl:
        t += d
        frames += [shape] * (int(round(t / total * n)) - len(frames))
    # a shape lasts at least 3 frames, matching the reference
    i = 0
    while i < len(frames):
        frames[i:i + 3] = [frames[i]] * len(frames[i:i + 3])
        i += 3
    return frames


def voice_env(path):
    from scipy.io import wavfile
    tmp = path + '.env.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', path, '-ac', '1', '-ar', '16000', tmp], check=True)
    sr, x = wavfile.read(tmp)
    os.remove(tmp)
    x = x.astype(np.float32) / 32768
    hop = sr // FPS
    e = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2)) for i in range(0, len(x) - hop, hop)])
    return e / (e.max() + 1e-9)


# --------------------------------------------------------------- overlays
def torn_box(w, h, fill, seed):
    c = Image.new('RGBA', (w + 60, h + 60))
    r = random.Random(seed)
    pts = []
    corners = [(30, 30), (30 + w, 30), (30 + w, 30 + h), (30, 30 + h)]
    for i, a in enumerate(corners):
        b = corners[(i + 1) % 4]
        n = max(1, int(math.dist(a, b) / 16))
        for k in range(n):
            pts.append((a[0] + (b[0] - a[0]) * k / n + r.uniform(-4, 4), a[1] + (b[1] - a[1]) * k / n + r.uniform(-4, 4)))
    s = Image.new('RGBA', c.size)
    ImageDraw.Draw(s).polygon([(x + 4, y + 10) for x, y in pts], fill=(20, 8, 8, 130))
    c.alpha_composite(s.filter(ImageFilter.GaussianBlur(8)))
    ImageDraw.Draw(c).polygon(pts, fill=fill + (255,))
    return texture(c, .8)


def chunks(line):
    words = line['text'].upper().split()
    groups, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) == 3 or len(' '.join(cur)) >= 14 or w[-1] in '.!?,':
            groups.append(cur)
            cur = []
    if cur:
        groups.append(cur)
    total = sum(len(''.join(g)) for g in groups)
    t = line['start']
    for g in groups:
        d = (line['end'] - line['start']) * len(''.join(g)) / total
        yield t, t + d, g
        t += d


def caption(im, t, caps):
    for a, b, words in caps:
        if not a <= t < b:
            continue
        size = 96
        while font(size).getlength(' '.join(words)) > 900:
            size -= 4
        ft = font(size)
        ws = [ft.getlength(w) for w in words]
        box = torn_box(int(sum(ws) + 26 * (len(words) - 1)) + 76, 132, tuple(STYLE['caption_fill']), int(a * 100))
        d = ImageDraw.Draw(box)
        prog, acc, on = (t - a) / (b - a) * sum(map(len, words)), 0, len(words) - 1
        for j, w in enumerate(words):
            acc += len(w)
            if prog < acc:
                on = j
                break
        x = 68
        for j, w in enumerate(words):
            d.text((x, 96), w, font=ft, anchor='lm', fill=tuple(STYLE['caption_highlight'] if j == on else STYLE['caption_text']))
            x += ws[j] + 26
        s = float(np.interp((t - a) * FPS, [0, 3, 7], [.85, 1.14, 1.0]))
        box = box.resize((int(box.width * s), int(box.height * s)), Image.LANCZOS)
        paste(im, box, W / 2 - box.width / 2, H * CAPTION_Y - box.height / 2)
        half = box.height / 2 - 30
        return (W / 2 - box.width / 2 + 30, H * CAPTION_Y - half, W / 2 + box.width / 2 - 30, H * CAPTION_Y + half)
    return None


def title(im, f, text):
    if not text or f >= 70:
        return
    size = 124
    while font(size).getlength(text) > 860:
        size -= 4
    box = torn_box(int(font(size).getlength(text)) + 90, 190, tuple(STYLE['title_fill']), 41)
    ImageDraw.Draw(box).text((box.width / 2, box.height / 2), text, font=font(size), anchor='mm', fill=tuple(STYLE['title_text']))
    s = float(np.interp(f, [0, 3, 5, 12], [.71, .92, 1.03, 1.0]))
    box = box.resize((int(box.width * s), int(box.height * s)), Image.LANCZOS).rotate(2, Image.BICUBIC, expand=True)
    if f > 62:
        box.putalpha(box.getchannel('A').point(lambda v: int(v * (70 - f) / 8)))
    paste(im, box, W / 2 - box.width / 2, H * .14 - box.height / 2)


# --------------------------------------------------------------- transitions
def torn_line(y):
    r = random.Random(3)
    return [(x, y + r.uniform(-16, 16)) for x in range(-20, W + 40, 34)]


def transition(kind, a, b, t):
    if kind == 'fade':
        return Image.blend(a, b, ease(t))
    if kind == 'flash':
        white = Image.new('RGBA', (W, H), 'white')
        return Image.blend(a, white, clamp(t * 3)) if t < .3 else Image.blend(white, b, clamp((t - .3) / .7))
    if kind == 'tear':
        r = random.Random(9)
        zig = [(W / 2 + (34 if i % 2 else -34) + r.uniform(-14, 14), y) for i, y in enumerate(range(-40, H + 100, 90))]
        c = b.copy()
        for side in (-1, 1):
            mask = Image.new('L', (W, H), 0)
            ImageDraw.Draw(mask).polygon(zig + [(0 if side < 0 else W, H + 100), (0 if side < 0 else W, -40)], fill=255)
            half = Image.new('RGBA', (W, H))
            half.paste(a, (0, 0), mask)
            ImageDraw.Draw(half).line(zig, fill=CREAM + (255,), width=16)
            paste(c, half, side * t ** 2.2 * (W / 2 + 120), 0)
        return c
    p = ease(t) * (H + 60)                      # default: torn paper push
    c = a.copy()
    paste(c, a, 0, -p)
    line = torn_line(H + 30 - p)
    mask = Image.new('L', (W, H), 0)
    ImageDraw.Draw(mask).polygon(line + [(W + 40, H + 80), (-20, H + 80)], fill=255)
    moved = Image.new('RGBA', (W, H))
    paste(moved, b, 0, max(0, H - p))
    c.paste(moved, (0, 0), mask)
    ImageDraw.Draw(c).line(line, fill=CREAM + (255,), width=16)
    return c


TRANS_LEN = {'push': 24, 'tear': 19, 'flash': 14, 'fade': 8, 'cut': 0}


class Film:
    def __init__(self, scene, voice=None):
        self.s = scene
        STYLE.update(scene.get('style', {}))
        for mood, cols in scene.get('moods', {}).items():
            MOODS[mood] = tuple(tuple(c) for c in cols)
        self.cast = scene['cast']
        for aid, c in self.cast.items():
            if c['type'] not in rigs.ACTORS:
                sys.exit(f"NO BUILDER for actor type '{c['type']}' ({aid}). Draw it in custom_parts.py; never substitute or skip it.")
        self.shots, start = [], 0
        for sh in scene['shots']:
            n = int(round(sh['dur'] * FPS))
            self.shots.append(dict(sh, start=start, n=n))
            start += n
            for pr in sh.get('props', []):
                if pr['type'] not in rigs.PROPS:
                    sys.exit(f"NO BUILDER for prop '{pr['type']}'. Draw it in custom_parts.py; never substitute or skip it.")
        self.n = start
        self.env = voice_env(voice) if voice else None
        self.caps, self.mouths = [], {}
        for sh in self.shots:
            for ln in sh.get('lines', []):
                ln = dict(ln, start=ln['start'] + sh['start'] / FPS, end=ln['end'] + sh['start'] / FPS)
                self.caps += list(chunks(ln))
                if ln.get('who'):
                    f0 = int(ln['start'] * FPS)
                    for i, m in enumerate(visemes(ln)):
                        if self.env is not None and f0 + i < len(self.env) and self.env[f0 + i] < .06:
                            m = 'closed'
                        self.mouths[(ln['who'], f0 + i)] = m
        self.bgs, self.props, self.cache = {}, {}, {}
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        rad = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / math.sqrt(2)
        self.vig = np.interp(rad, [0, .25, .4, .6, .8, 1.0], [1, 1, .97, .89, .77, .66]).astype(np.float32)[..., None]
        self.gy, self.gx = yy, xx
        self.glows, self.cloud = {}, cloud_sprite()
        self.report = {'shots': [dict(actors={}, props=[], caption_over_face=0, bg=sh['bg']) for sh in self.shots]}

    def prop_image(self, spec):
        key = json.dumps({k: v for k, v in spec.items() if k not in ('x', 'y', 'scale', 'flip', 'manifest')}, sort_keys=True)
        if key not in self.props:
            self.props[key] = rigs.PROPS[spec['type']](spec)
        return self.props[key]

    def state(self, sh, a, f, local):
        t = local / FPS
        st = dict(t=t, expr=a.get('expr', 'neutral'), look=a.get('look', 1))
        for at, ex in a.get('exprs', []):
            if t >= at:
                st['expr'] = ex
        keys = [[-1, 'rest']] + sorted(a.get('gestures', []))
        i = max(j for j, (at, _) in enumerate(keys) if at <= t)
        st['pose'], st['pose_from'] = keys[i][1], keys[max(0, i - 1)][1]
        st['pose_t'] = back(clamp((t - keys[i][0]) * FPS / 6)) if i else 1.0
        x = a['x']
        if 'walk_to' in a:
            t0, t1 = a.get('walk_time', [0, sh['dur']])
            u = clamp((t - t0) / max(.01, t1 - t0))
            x = a['x'] + (a['walk_to'] - a['x']) * u
            if 0 < u < 1:
                st['walk'] = t * a.get('step_rate', 1.7) * math.pi * 2
        st['mouth'] = self.mouths.get((a['id'], f))
        if (f + sum(map(ord, a['id']))) % 90 < 4:
            st['eyes'] = 'closed'
        return st, x

    def shot(self, k, f, log=True):
        sh = self.shots[k]
        local = max(0, min(f - sh['start'], sh['n'] - 1))
        f = sh['start'] + local
        if sh['bg'] not in self.bgs:
            self.bgs[sh['bg']] = background(sh['bg'])
        c = self.bgs[sh['bg']].copy()
        rep = self.report['shots'][k]
        lx, ly = self.light(sh)[:2]
        rigs.set_light(lx - W / 2, ly - 1100)
        t = local / FPS
        if not sh['bg'].startswith('room') and sh['bg'] != 'night':      # drifting clouds
            for i, (cx, cy, s_) in enumerate(((80, 380, 1.0), (520, 520, .75), (860, 200, .9))):
                im_ = self.cloud if s_ == 1 else self.cloud.resize((int(self.cloud.width * s_), int(self.cloud.height * s_)), Image.LANCZOS)
                paste(c, im_, (cx + f * (.55 + i * .2) + 200) % (W + 400) - 300, cy)
        layers = []
        for spec in sh.get('props', []):
            im = self.prop_image(spec)
            s = spec.get('scale', 1)
            if s != 1:
                im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
            if spec['type'] in ('tree', 'bush', 'flag', 'flower_pot'):       # sway in the breeze
                im = im.rotate(math.sin(t * 2.2 + spec['x']) * 1.6, Image.BICUBIC, center=(im.width / 2, im.height))
            layers.append((spec.get('y', 1200), 'prop', spec, im, spec['x'] - im.width / 2, spec['y'] - im.height))
        for a in sh.get('actors', []):
            look = self.cast[a['id']]
            st, x = self.state(sh, a, f, local)
            q = {k_: (round(v, 1) if isinstance(v, float) else v) for k_, v in st.items()}
            mirrored = a.get('face', 'right') == 'left'
            rigs.set_light((lx - x) * (-1 if mirrored else 1), ly - (a['y'] - 500))
            key = a['id'] + json.dumps(q, sort_keys=True) + f'{rigs.LIGHT[0]:.1f}'
            if key not in self.cache:
                if len(self.cache) > 80:
                    self.cache.clear()
                self.cache[key] = rigs.ACTORS[look['type']](look, q)
            im, face = self.cache[key]
            s = a.get('scale', look.get('scale', 1))
            if s != 1:
                im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
                face = tuple(v * s for v in face)
            if a.get('face', 'right') == 'left':
                im = im.transpose(Image.FLIP_LEFT_RIGHT)
                face = (im.width - face[2], face[1], im.width - face[0], face[3])
            px, py = x - im.width / 2, a['y'] - rigs.FEET * s
            layers.append((a['y'] + 1, 'actor', (a, st), im, px, py, face))
        zoom, x0, y0 = self.camera(sh, local, layers)
        cw, ch = W / zoom, H / zoom
        if log:
            rep['max_zoom'] = max(rep.get('max_zoom', 1), round(zoom, 2))
        view = lambda bx: ((bx[0] - x0) * zoom, (bx[1] - y0) * zoom, (bx[2] - x0) * zoom, (bx[3] - y0) * zoom)
        faces = []
        for layer in sorted(layers, key=lambda v: v[0]):
            _, kind, spec, im, px, py = layer[:6]
            if kind == 'actor':
                sw, sh_ = im.width * .34, 36
                shd = Image.new('RGBA', (int(sw) + 40, sh_ + 40))
                ImageDraw.Draw(shd).ellipse([20, 20, 20 + sw, 20 + sh_], fill=(48, 25, 29, 75))
                paste(c, shd.filter(ImageFilter.GaussianBlur(9)), px + im.width / 2 - shd.width / 2, spec[0]['y'] - shd.height / 2)
            paste(c, im, px, py)
            bb = im.getchannel('A').point(lambda v: 255 if v > 128 else 0).getbbox()
            box = view((px + bb[0], py + bb[1], px + bb[2], py + bb[3]))
            vis = max(0, min(W, box[2]) - max(0, box[0])) * max(0, min(H, box[3]) - max(0, box[1]))
            vis /= max(1, (box[2] - box[0]) * (box[3] - box[1]))
            if kind == 'prop':
                if log and local == sh['n'] // 2:
                    rep['props'].append(dict(type=spec['type'], manifest=spec.get('manifest'), visible=round(vis, 2)))
            else:
                a, st = spec
                face = layer[6]
                faces.append(view((px + face[0], py + face[1], px + face[2], py + face[3])))
                if log:
                    r = rep['actors'].setdefault(a['id'], dict(frames=0, visible=0, height=0, mouths=[], poses=[], speaking=0, walking=0))
                    r['frames'] += 1
                    if zoom <= 1.2:
                        r['wframes'] = r.get('wframes', 0) + 1
                        r['visible'] += vis
                        r['height'] += (box[3] - box[1]) / H
                    r['walking'] += 'walk' in st
                    if st['mouth']:
                        r['speaking'] += 1
                        if st['mouth'] not in r['mouths']:
                            r['mouths'].append(st['mouth'])
                    if st['pose'] not in r['poses']:
                        r['poses'].append(st['pose'])
        fx_ = sh.get('effect')
        if fx_:
            effect(c, fx_, local)
        for i in range(26):                                  # floating light specks
            rr = random.Random(i * 7 + k)
            x = (rr.uniform(0, W) + math.sin(t * 1.3 + i) * 30) % W
            y = (rr.uniform(200, 1500) - t * rr.uniform(18, 46)) % 1500
            r_ = rr.uniform(3, 7)
            ImageDraw.Draw(c, 'RGBA').ellipse([x - r_, y - r_, x + r_, y + r_], fill=(255, 246, 190, int(90 + 70 * math.sin(t * 3 + i))))
        return c.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch)), faces

    def light(self, sh):
        d = dict(zip(('x', 'y', 'radius', 'color', 'power'), LIGHTS[sh['bg']]))
        d.update(sh.get('light', {}))
        return d['x'], d['y'], d['radius'], tuple(d['color']), d['power']

    def glow(self, sh):
        key = self.light(sh)
        if key not in self.glows:
            x, y, r, col, power = key
            a = np.clip(1 - np.hypot(self.gx - x, self.gy - y) / r, 0, 1) ** 1.6 * power
            self.glows[key] = (a[..., None], np.array(col, np.float32))
        return self.glows[key]

    def camera(self, sh, local, layers):
        """camera.keys = [[start_s, zoom, focus, move_s]]; focus is "wide", an actor id or [x, y]."""
        cam, t = sh.get('camera', {}), local / FPS
        faces = {l[2][0]['id']: ((l[6][0] + l[6][2]) / 2 + l[4], (l[6][1] + l[6][3]) / 2 + l[5]) for l in layers if l[1] == 'actor'}

        def place(zoom, focus):
            if focus == 'wide':
                fx, fy = W / 2, 1150
            elif isinstance(focus, str):
                fx, fy = faces[focus]
            else:
                fx, fy = focus
            cw, ch = W / zoom, H / zoom
            return zoom, min(max(fx - cw / 2, 0), W - cw), min(max(fy - ch * .47, 0), H - ch)

        if 'keys' not in cam:
            u = local / max(1, sh['n'] - 1)
            zoom = cam.get('from', 1.0) + (cam.get('to', 1.08) - cam.get('from', 1.0)) * u
            fx, fy = cam.get('focus', [W / 2, 1100])
            return zoom, min(max(fx - fx / zoom, 0), W - W / zoom), min(max(fy - fy / zoom, 0), H - H / zoom)
        keys = cam['keys']
        state = place(*keys[0][1:3])
        for key in keys[1:]:
            u = ease(clamp((t - key[0]) / (key[3] if len(key) > 3 else 1.0)))
            goal = place(*key[1:3])
            state = tuple(a + (b - a) * u for a, b in zip(state, goal))
        zoom = state[0] * (1 + cam.get('drift', .015) * t)
        cw, ch = W / zoom, H / zoom
        mx, my = state[1] + W / state[0] / 2, state[2] + H / state[0] / 2
        return zoom, min(max(mx - cw / 2, 0), W - cw), min(max(my - ch / 2, 0), H - ch)

    def frame(self, f):
        k = max(i for i, s in enumerate(self.shots) if s['start'] <= f)
        im, faces = self.shot(k, f)
        sh = self.shots[k]
        kind = sh.get('transition', 'push')
        n = TRANS_LEN[kind]
        if k and n and f - sh['start'] < n:
            prev, _ = self.shot(k - 1, sh['start'] - 1, log=False)
            im = transition(kind, prev, im, (f - sh['start']) / n)
            faces = []
        a = np.asarray(im, np.float32)[..., :3]
        ga, gcol = self.glow(sh)
        a = a + (255 - a) * ga * gcol / 255
        a = a * self.vig + np.array([74, 24, 66], np.float32) * (1 - self.vig) * .55
        lum = a @ np.array([.299, .587, .114], np.float32)
        a = lum[..., None] + (a - lum[..., None]) * STYLE['saturation']
        a = 10 + a * (250 - 10) / 255
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGB').convert('RGBA')
        title(im, f, self.s.get('title'))
        box = caption(im, f / FPS, self.caps)
        if box and any(min(box[2], fc[2]) > max(box[0], fc[0]) and min(box[3], fc[3]) > max(box[1], fc[1]) for fc in faces):
            self.report['shots'][k]['caption_over_face'] += 1
        return im.convert('RGB')

    def finish_report(self):
        for s in self.report['shots']:
            for r in s['actors'].values():
                w = r.get('wframes', 0)
                r['visible'] = round(r['visible'] / w, 2) if w else 1.0
                r['height'] = round(r['height'] / w, 3) if w else 1.0
        self.report.update(width=W, height=H, fps=FPS, frames=self.n)
        return self.report


def effect(c, kind, local):
    d = ImageDraw.Draw(c, 'RGBA')
    if kind.startswith('zzz'):                     # "zzz@x,y"
        x, y = map(int, kind.split('@')[1].split(','))
        for i in range(3):
            a = (local / 40 + i / 3) % 1
            d.text((x + a * 190, y - a * 280), 'Z', font=font(int(46 + a * 56)), fill=(255, 255, 255, 255),
                   stroke_width=5, stroke_fill=(96, 64, 50, 255))
        return
    r = random.Random(5)
    t = local / FPS
    for i in range(130):
        x, y0, sp = r.uniform(0, W), r.uniform(0, H), r.uniform(.8, 1.2)
        if kind == 'rain':
            y = (y0 + t * 1500 * sp) % H
            d.line([(x, y), (x - 9, y + 52)], fill=(225, 232, 250, 110), width=3)
        elif kind == 'confetti':
            y = y0 - 1300 + t * 800 * sp
            col = r.choice([(245, 210, 42), (243, 52, 29), (62, 88, 160), (255, 255, 255)])
            a = t * 9 + i
            d.line([(x, y), (x + math.cos(a) * 24, y + math.sin(a) * 24)], fill=col, width=10)


# --------------------------------------------------------------- audio
def make_audio(film, path, voice=None):
    from scipy.io import wavfile
    sr, dur = 44100, film.n / FPS
    out = np.zeros(int(sr * dur), np.float32)

    def add(at, sig, gain):
        i = int(at * sr)
        n = min(len(sig), len(out) - i)
        if n > 0:
            out[i:i + n] += sig[:n] * gain

    tt = lambda d: np.arange(int(sr * d)) / sr
    notes = [261.63, 329.63, 392.0, 329.63, 440.0, 392.0, 329.63, 293.66]
    for i in range(int(dur / .3)):
        t = tt(.5)
        f = notes[i % 8]
        add(i * .3, (np.sin(2 * np.pi * f * t) + .3 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 7) * np.minimum(1, t * 200), .16)
        if i % 2 == 0:
            add(i * .3, np.sin(np.pi * notes[(i // 8 * 2) % 8] * t) * np.exp(-t * 5), .2)
    rng = np.random.default_rng(2)
    for sh in film.shots[1:]:
        n = rng.normal(0, 1, int(sr * .7))
        n = n - np.convolve(n, np.ones(12) / 12, 'same')
        add(max(0, sh['start'] / FPS + .05), n * np.sin(np.pi * np.linspace(0, 1, len(n))) ** 2, .1)
    out *= np.minimum(1, np.linspace(dur, 0, len(out)) * 3)
    wavfile.write(path, sr, (np.clip(out, -1, 1) * 32767).astype(np.int16))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('scene')
    ap.add_argument('out')
    ap.add_argument('--stills')
    ap.add_argument('--voice')
    ap.add_argument('--frames', help='A:B render only this range (long videos: keep B-A <= 250)')
    ap.add_argument('--join', action='store_true', help='join rendered parts, add audio, write report')
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    film = Film(json.load(open(args.scene)), args.voice)
    if args.stills:
        tiles = [film.frame(int(i)).resize((360, 640), Image.LANCZOS) for i in args.stills.split(',')]
        sheet = Image.new('RGB', (360 * 4, 640 * ((len(tiles) + 3) // 4)), 'white')
        for i, t in enumerate(tiles):
            sheet.paste(t, (360 * (i % 4), 640 * (i // 4)))
        sheet.save(os.path.join(args.out, 'sheet.jpg'), quality=88)
        return
    if not args.join:
        lo, hi = map(int, args.frames.split(':')) if args.frames else (0, film.n)
        hi = min(hi, film.n)
        part = os.path.join(args.out, f'part_{lo:06d}')
        proc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                                 '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', part + '.mp4'], stdin=subprocess.PIPE)
        for f in range(lo, hi):
            proc.stdin.write(film.frame(f).tobytes())
        proc.stdin.close()
        if proc.wait():
            sys.exit('ffmpeg failed')
        json.dump(dict(lo=lo, hi=hi, shots=film.report['shots']), open(part + '.json', 'w'))
        print('rendered frames', lo, hi, 'of', film.n)
        if args.frames:
            return
    join(film, args)


def join(film, args):
    parts = sorted(glob.glob(os.path.join(args.out, 'part_*.json')))
    seen = 0
    for path in parts:
        d = json.load(open(path))
        if d['lo'] != seen:
            sys.exit(f"missing frames {seen}:{d['lo']}")
        seen = d['hi']
        for total, got in zip(film.report['shots'], d['shots']):
            total['props'] += got['props']
            total['caption_over_face'] += got['caption_over_face']
            total['max_zoom'] = max(total.get('max_zoom', 1), got.get('max_zoom', 1))
            for aid, r in got['actors'].items():
                t = total['actors'].setdefault(aid, dict(frames=0, visible=0, height=0, mouths=[], poses=[], speaking=0, walking=0))
                for k in ('frames', 'visible', 'height', 'speaking', 'walking', 'wframes'):
                    t[k] = t.get(k, 0) + r.get(k, 0)
                for k in ('mouths', 'poses'):
                    t[k] = sorted(set(t[k]) | set(r[k]))
    if seen != film.n:
        sys.exit(f'missing frames {seen}:{film.n}')
    listing = os.path.join(args.out, 'parts.txt')
    open(listing, 'w').write(''.join(f"file '{os.path.abspath(p[:-5])}.mp4'\n" for p in parts))
    bed, mp4 = os.path.join(args.out, 'bed.wav'), os.path.join(args.out, 'video.mp4')
    make_audio(film, bed)
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', listing, '-i', bed]
    if args.voice:
        cmd += ['-i', args.voice, '-filter_complex', '[1:a]volume=0.35[b];[b][2:a]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5[a]']
    else:
        cmd += ['-filter_complex', '[1:a]loudnorm=I=-14:TP=-1.5[a]']
    cmd += ['-map', '0:v', '-map', '[a]', '-ar', '44100', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k',
            '-t', str(film.n / FPS), '-movflags', '+faststart', mp4]
    subprocess.run(cmd, check=True)
    for p in parts:
        os.remove(p)
        os.remove(p[:-5] + '.mp4')
    os.remove(bed)
    os.remove(listing)
    report = film.finish_report()
    report['engine'] = 'paper-cutout-studio'
    json.dump(report, open(os.path.join(args.out, 'report.json'), 'w'), indent=1)
    print('wrote', mp4)


if __name__ == '__main__':
    main()
