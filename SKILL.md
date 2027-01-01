---
name: srj-motion-director
description: Turn an existing PNG logo into a five-second MP4 reveal with a moving camera, orbiting accent and synchronized sound effects. Use for logo stings, logo animation, تحريك شعار, موشن لوجو, or branded intros for reels.
---

# SRJ Motion Director

1. Locate the supplied logo. If several exist, use an isolated symbol for spin or a horizontal wordmark for glide. If there is no logo, ask for a transparent PNG. Keep the original artwork intact. For a user-supplied vector, export a transparent PNG with a trusted local vector renderer if available.
2. Check the alpha channel, aspect ratio and color. Prefer a light logo on a dark saturated accent. Match the supplied brand palette. If contrast is poor, change the background accent before changing artwork. Never silently recolor the mark.
3. Map the request to the bundled renderer. Choose spin for energetic symbols, glide for readable names. Choose reel for mobile, square for social tiles, wide for landscape. Default to a reel. Use --mute if requested. The renderer makes short effects only. Add no music by default.
4. Use Python 3.10+ with Pillow >=10 and NumPy >=1.24 and FFmpeg with libx264 and AAC. Resolve scripts/render.py relative to this file. Use fresh paths. Run a small preview first, then repeat without --preview for delivery.

```sh
python scripts/render.py logo.png draft.mp4 --preset spin --format reel --color "#243EFF" --preview
python scripts/render.py logo.png final.mp4 --preset spin --format reel --color "#243EFF"
```

Inspect frames at 0.24, 0.94, 1.68, 2.42, 3.18 and 4.8 seconds. The intentional close-up at 2.42 may crop the logo. The final hold must show the entire mark centered with its original proportions. Check playback, contrast, and a 5-second 30 fps H.264 stream with stereo audio unless muted. Deliver the MP4 and briefly describe the selected motion. For custom motion outside these controls, edit a working copy of frame() and retime mix() to match the new beats. Do not claim a new preset exists until tested.
