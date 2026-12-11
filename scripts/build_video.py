"""
YellowPanda build pipeline: script JSON -> finished vertical video.

Steps:
  1. For each line, synthesize narration with edge-tts (falls back to a
     timed silence clip if TTS is unreachable, so the pipeline still runs
     end-to-end and produces a correctly-timed draft).
  2. Measure each clip's real duration.
  3. Build an ASS subtitle file with per-line timing, styled to match the
     bold-white-caption look of the reference videos, with the hanzi/pinyin
     shown larger when present.
  4. Concatenate narration into one audio track.
  5. Render over a background (solid color placeholder, or a supplied
     image/video loop per scene) at 1080x1920, burn in captions, mux audio.

Usage:
  python3 build_video.py --script ../assets/script_02_hen.json --out ../output/script_02_hen.mp4
"""

import argparse
import asyncio
import json
import os
import subprocess
import sys

try:
    import edge_tts
    HAVE_EDGE_TTS = True
except ImportError:
    HAVE_EDGE_TTS = False

W, H = 1080, 1920
FPS = 30


def ffprobe_duration(path: str) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", path],
        capture_output=True, text=True, check=True,
    )
    return float(out.stdout.strip())


async def synth_line_edge_tts(text: str, voice: str, out_path: str):
    communicate = edge_tts.Communicate(text, voice)
    await communicate.save(out_path)


def synth_line_fallback(out_path: str, seconds: float = 2.5):
    """Produce a silent clip of a reasonable guessed duration when TTS is unreachable."""
    subprocess.run(
        ["ffmpeg", "-y", "-f", "lavfi", "-i", f"anullsrc=r=24000:cl=mono",
         "-t", str(seconds), out_path],
        check=True, capture_output=True,
    )


def estimate_seconds_for_text(text: str) -> float:
    # ~150 wpm narration speed, with a floor so short lines aren't clipped.
    words = max(len(text.split()), 1)
    return max(1.2, words / 2.5)


def synth_all_lines(lines, voice, work_dir):
    clip_paths = []
    for i, line in enumerate(lines):
        out_path = os.path.join(work_dir, f"line_{i:02d}.mp3")
        if HAVE_EDGE_TTS:
            try:
                asyncio.run(synth_line_edge_tts(line["text"], voice, out_path))
            except Exception as e:
                print(f"  [warn] edge-tts failed for line {i} ({e}); using silence fallback")
                est = estimate_seconds_for_text(line["text"])
                silent_wav = out_path.replace(".mp3", ".wav")
                synth_line_fallback(silent_wav, est)
                out_path = silent_wav
        else:
            est = estimate_seconds_for_text(line["text"])
            silent_wav = out_path.replace(".mp3", ".wav")
            synth_line_fallback(silent_wav, est)
            out_path = silent_wav
        clip_paths.append(out_path)
    return clip_paths


def concat_audio(clip_paths, out_path, work_dir):
    list_file = os.path.join(work_dir, "concat_list.txt")
    with open(list_file, "w") as f:
        for p in clip_paths:
            f.write(f"file '{os.path.abspath(p)}'\n")
    subprocess.run(
        ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", list_file,
         "-c:a", "aac", "-b:a", "192k", out_path],
        check=True, capture_output=True,
    )


def ass_time(t: float) -> str:
    h = int(t // 3600)
    m = int((t % 3600) // 60)
    s = t % 60
    cs = int((s - int(s)) * 100)
    return f"{h}:{m:02d}:{int(s):02d}.{cs:02d}"


ASS_HEADER = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes
YCbCr Matrix: None

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Caption,Arial Black,72,&H00FFFFFF,&H000000FF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,6,0,2,80,80,260,1
Style: Hanzi,Arial Black,110,&H0000D7FF,&H000000FF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,8,0,8,80,80,40,1
Style: Pinyin,Arial,56,&H00FFFFFF,&H000000FF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,4,0,8,80,80,190,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def escape_ass(text: str) -> str:
    return text.replace("\\", "\\\\").replace("{", "(").replace("}", ")").replace("\n", "\\N")


def build_ass(lines, durations, out_path):
    t = 0.0
    events = []
    for line, dur in zip(lines, durations):
        start, end = t, t + dur
        events.append(
            f"Dialogue: 0,{ass_time(start)},{ass_time(end)},Caption,,0,0,0,,{escape_ass(line['caption'])}"
        )
        if line.get("hanzi"):
            events.append(
                f"Dialogue: 1,{ass_time(start)},{ass_time(end)},Hanzi,,0,0,0,,{escape_ass(line['hanzi'])}"
            )
        if line.get("pinyin"):
            events.append(
                f"Dialogue: 1,{ass_time(start)},{ass_time(end)},Pinyin,,0,0,0,,{escape_ass(line['pinyin'])}"
            )
        t = end
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(ASS_HEADER)
        f.write("\n".join(events))
    return t  # total duration


def is_video_file(path: str) -> bool:
    return os.path.splitext(path)[1].lower() in (".mp4", ".mov", ".webm", ".mkv", ".avi")


def render_video(total_duration, audio_path, ass_path, out_path, bg_color="0x1B2A2E", bg_image=None):
    """Background is a solid color placeholder, a static scene image (scaled+
    cropped to fill the 1080x1920 frame), or a looping animated clip (same
    scale+crop, looped/trimmed to the narration's total duration, its own
    audio discarded in favor of the narration track)."""
    vf = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},ass={ass_path}"

    if bg_image and is_video_file(bg_image):
        subprocess.run(
            ["ffmpeg", "-y",
             "-stream_loop", "-1", "-i", bg_image,
             "-i", audio_path,
             "-t", str(total_duration),
             "-vf", vf,
             "-r", str(FPS),
             "-map", "0:v:0", "-map", "1:a:0",
             "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac",
             "-shortest", out_path],
            check=True, capture_output=True,
        )
    elif bg_image:
        subprocess.run(
            ["ffmpeg", "-y",
             "-loop", "1", "-i", bg_image,
             "-i", audio_path,
             "-t", str(total_duration),
             "-vf", vf,
             "-r", str(FPS),
             "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac",
             "-shortest", out_path],
            check=True, capture_output=True,
        )
    else:
        subprocess.run(
            ["ffmpeg", "-y",
             "-f", "lavfi", "-i", f"color=c={bg_color}:s={W}x{H}:r={FPS}:d={total_duration}",
             "-i", audio_path,
             "-vf", f"ass={ass_path}",
             "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac",
             "-shortest", out_path],
            check=True, capture_output=True,
        )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--script", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--work-dir", default=None)
    ap.add_argument("--bg-image", default=None, help="Static scene image to use as background")
    args = ap.parse_args()

    with open(args.script, "r", encoding="utf-8") as f:
        data = json.load(f)

    work_dir = args.work_dir or os.path.join(os.path.dirname(args.out), "_work_" + os.path.splitext(os.path.basename(args.out))[0])
    os.makedirs(work_dir, exist_ok=True)
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)

    print(f"[1/5] Synthesizing {len(data['lines'])} narration lines "
          f"({'edge-tts' if HAVE_EDGE_TTS else 'edge-tts NOT installed'})...")
    clip_paths = synth_all_lines(data["lines"], data.get("voice", "en-US-GuyNeural"), work_dir)

    print("[2/5] Measuring durations...")
    durations = [ffprobe_duration(p) for p in clip_paths]
    for line, d in zip(data["lines"], durations):
        print(f"   {d:5.2f}s  {line['text'][:60]}")

    print("[3/5] Building captions (.ass)...")
    ass_path = os.path.join(work_dir, "captions.ass")
    total_duration = build_ass(data["lines"], durations, ass_path)

    print("[4/5] Concatenating narration audio...")
    audio_path = os.path.join(work_dir, "narration.m4a")
    concat_audio(clip_paths, audio_path, work_dir)

    print(f"[5/5] Rendering final video ({total_duration:.1f}s)...")
    render_video(total_duration, audio_path, ass_path, args.out, bg_image=args.bg_image)

    print(f"\nDone: {args.out}")
    if not HAVE_EDGE_TTS:
        print("NOTE: edge-tts wasn't reachable in this environment, so narration is "
              "silent placeholder audio timed to estimated speech length. Re-run this "
              "same script on a machine/network that can reach speech.platform.bing.com "
              "(or swap in another TTS engine) to get real narration with correct timing.")


if __name__ == "__main__":
    main()
