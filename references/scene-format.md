# scene.json
Top: `title`, `cast`, `shots`, `manifest`, `offscreen` [{word, reason}], `style` (caption_fill, caption_text, caption_highlight, title_fill, title_text as [r,g,b]; saturation), `moods` {name: [sky_top, sky_low, ground, path]}.

cast: `{"id": {"type": "human", "kind": "boy|girl|man|woman", ...}}` or `{"type": "hare"}` / `{"type": "tortoise"}`.
Real person: add `"real": true, "colors_from_user": true` only after the user has given the colours.
Human look: skin, hair, top, bottom (hex); hair_style spiky|bowl|short|bun|ponytail|long|bald; outfit uniform|shirt|kurta|saree|frock; mustache, glasses, bindi; scale.

shot: light {x, y, radius, color [r,g,b], power} (optional; each bg has a default), dur, bg (village_day, sunset, night, street, room_day, room_night), transition (push, tear, flash, fade, cut), effect (rain, confetti, "zzz@x,y"), camera {keys: [[start_s, zoom, focus, move_s]], drift} where focus is "wide", an actor id or [x,y] (or the older {from, to, focus}), props [{type,x,y,scale}], actors, lines.

actor: id, x, y (feet), scale, face left|right, walk_to, walk_time [t0,t1], step_rate, expr (neutral happy laugh sad angry shocked scared smug sleep), exprs [[t,expr]], gestures [[t,pose]].
Poses: rest explain point both_up hold wave think reach sad.
line: {who (omit for narrator), start, end, text}. Times in seconds from shot start.

Props: house, tree, building, school, bed, table, window (night), flower_pot, bush, fence, lamp_post, flag, finish_line. Anchor = bottom centre.
