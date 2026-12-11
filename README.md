# YellowPanda Pipeline

Automated short-form video pipeline for **YellowPanda**, a Chinese-teaching
video channel in the style of punchy, caption-driven educational Shorts
(vocab, grammar, idioms/culture), hosted by a recurring cartoon panda
character ("Panda Laoshi").

Pipeline: **script (JSON) → AI narration (TTS) → auto-synced captions
(+ large hanzi/pinyin overlay) → rendered 1080x1920 vertical video**,
with the panda's scene as either a static image or a looping animated clip.

## Structure

```
scripts/
  script_schema.py       # VideoScript / Line dataclasses + JSON (de)serialization
  make_sample_script.py  # Example script generator (grammar: 很 / hěn)
  build_video.py         # Main pipeline: script.json -> finished .mp4

assets/
  script_02_hen.json     # Sample script data (grammar video)
  media/
    panda_scene_study.jpg  # Panda Laoshi base reference (static scene image)
    panda_walk_talk.mp4    # Panda Laoshi walking/talking loop (animated background)

docs/
  scripts_batch1.md          # 3 sample scripts (vocab / grammar / idiom)
  character_and_prompts.md   # "Panda Laoshi" character spec + image-gen prompts

output/                  # Rendered videos land here (gitignored)
```

## Requirements

```bash
pip install edge-tts
# ffmpeg must be installed and on PATH
```

## Usage

1. Write a script as JSON (see `assets/script_02_hen.json` for the shape, or
   generate one with `make_sample_script.py` as a template).
2. Run the pipeline:

```bash
python3 scripts/build_video.py \
  --script assets/script_02_hen.json \
  --out output/my_video.mp4 \
  --bg-image assets/media/panda_walk_talk.mp4   # optional: still image or looping video clip
```

Try the bundled sample media directly:

```bash
# Static scene background
python3 scripts/build_video.py --script assets/script_02_hen.json \
  --out output/demo_static.mp4 --bg-image assets/media/panda_scene_study.jpg

# Looping animated background (panda walks, turns, talks)
python3 scripts/build_video.py --script assets/script_02_hen.json \
  --out output/demo_animated.mp4 --bg-image assets/media/panda_walk_talk.mp4
```

If `--bg-image` is omitted, a solid-color placeholder background is used.
If it's a video file (`.mp4`, `.mov`, `.webm`, `.mkv`, `.avi`), it is looped
seamlessly to match the narration's total length and its own audio is
discarded in favor of the generated narration track.

### How it works

1. **Narration** — each line of the script is synthesized individually via
   [`edge-tts`](https://github.com/rany2/edge-tts) (free Microsoft Edge TTS).
   If the TTS service is unreachable (e.g. sandboxed/offline environments),
   the pipeline falls back to correctly-timed silence so you still get a
   draft with accurate pacing.
2. **Timing** — each line's real audio duration is measured with `ffprobe`
   and drives the caption timing — no manual syncing.
3. **Captions** — an `.ass` subtitle file is generated with three styles:
   - `Caption` — bold white caption text, bottom of frame
   - `Hanzi` — large, brand-yellow Chinese characters, top of frame
   - `Pinyin` — smaller romanization directly under the hanzi
4. **Assembly** — narration clips are concatenated into one audio track;
   the background (color / image / looping video) is combined with the
   burned-in captions and audio via `ffmpeg` into the final vertical video.

## Character: Panda Laoshi

A flat 2D cartoon panda — round body, black-and-white markings, signature
mustard-yellow round glasses — designed to stay visually consistent across
every video. Full design spec and ready-to-paste image-gen prompts (base
reference, turnaround sheet, scene plates) are in `docs/character_and_prompts.md`.

## Notes / next steps

- Swap `--bg-image` per script once more character scenes/animations exist,
  to vary the visual backdrop across videos without touching the code.
- For production narration quality/voice selection, see the `voice` field
  in the script JSON (edge-tts voice IDs, e.g. `en-US-GuyNeural`).
- Scripts for a first content batch (vocab / grammar / idiom) are in
  `docs/scripts_batch1.md`.
