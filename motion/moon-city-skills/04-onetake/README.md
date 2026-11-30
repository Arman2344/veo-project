# Moon City — one dot home (onetake)

Segment 4 of the reel. 1080×1920, 30 fps, 9 s, 180° shutter (render.py). Look: `dusk` preset (looks/looks.json), Persian type in Vazirmatn (inlined, OFL).

Concepts considered (§2):
1. **One element transforms through everything — chosen.** A single gold dot (a light in Moon City) is tapped, opens into a message card, folds back into the dot, and the dot itself flies home to Earth. Carries every boundary; rules out cards that swap.
2. One camera move through scale (city → window → a desk) — too close to the Lemo opener's zoom.
3. Before/after split (Earth today / Moon City) — reads as a slideshow in 9 s.

| t | beat | what moves | what is still | carries into next |
|---|---|---|---|---|
| 0.0–0.55 | hook: one dot, close | nothing (rest) | everything | the dot |
| 0.55–1.35 | pull out: the dot is a city light on a map card | camera (expoOut) | map | the dot |
| 1.15–1.6 | headline "از ماه / به زمین" rises | two lines, spring | map | — |
| 1.2–2.05 | the hand comes up, taps the light | hand, press ring | camera | the dot |
| 2.15–2.75 | the dot opens into the message card (morphRect, spring) | card | map dims | the card |
| 2.9–4.3 | "سلام زمین، رسیدیم" typed RTL | caret | card (hold) | — |
| 4.85 | send pressed | button | — | the card |
| 4.95–5.3 | the card folds back into the dot | card → dot | — | the dot |
| 5.3–6.35 | the dot flies to Earth; camera chases it | dot, camera (whip) | — | the dot |
| 6.35 | lands: Earth squashes, ripples, a gold spot stays | impact, shake | — | — |
| 6.6–7.3 | "رسید ✓" lands | word, tick | — | — |
| 7.3–9.0 | rest, slow push | camera (drift) | everything else | end card |

Render: `python3 <onetake>/scripts/render.py comp.html --out out/video.mp4 --width 1080 --height 1920` (270 frames, 1364 captures).
