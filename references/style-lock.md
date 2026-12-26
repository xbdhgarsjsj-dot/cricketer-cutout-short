# Locked look (measured from the user's reference videos)

## Surface
- NO paper grain, noise, blotches, speckles or cracks anywhere. The user adds paper texture in their own editor.
- Cut-out feel comes only from shape: separate layers, slightly irregular edges, light/shade, layer shadows.

## Colour
- Bright, eye-catching, high contrast. Characters must separate clearly from the background (warm on cool, light on dark).
- Read the colours from the reference first (`analyze_reference.py`). Gate floor: saturation 42.
- Real person as a character: ASK the user for skin, hair and clothes colours. Set `real: true` and `colors_from_user: true`. Never guess them.

## Light (per cut-out piece)
- One light side per scene (`light` in the shot). Side facing it: paler and warmer. Far side and lower edge: richer and darker, never grey.
- Upper layers cast a soft shadow on layers below (hat on face, muzzle over teeth).
- A warm glow sits at the light source; vignette is coloured (plum), not black.

## Camera
- Opening: close-up 1.55x pulling out to 1.0x in about 1 s, eased, then hold.
- Emotional line: push in to 1.4-1.5x on that face in about 1 s. Otherwise a slow drift.
- At least one close-up per video. Reference videos zoom in 12-52% of frames.

## Animation
- References: shots about 2-4 s; a new local movement starts about once a second (0.75-1.05/s); estimate of about 3 movements per spoken sentence.
- Always alive: drifting clouds, swaying trees, floating light specks, blink, head nod while talking.
- Gestures move in 5-6 frames with overshoot. Mouth shapes swap, held 3+ frames. Blink 4 frames.

## Frame
- 1080x1920, 30 fps. Transitions: torn push (main), zigzag tear, white flash, fade.
- Title yellow torn box; captions cream torn box, spoken word red. Loudness -14 LUFS.

The reference art is still richer than the base kit. Close the gap by adding detail, never by lowering floors.
