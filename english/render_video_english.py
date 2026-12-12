import json
import subprocess
import math
import textwrap
from pathlib import Path

BASE = Path(__file__).parent
AUDIO = BASE / "audio/narration.mp3"
FONT = BASE / "fonts/DejaVuSans.ttf"
OUT = BASE / "output/aakhir-kyun-english.mp4"
ASS = BASE / "subtitles/captions_animated.ass"

W, H, FPS = 1080, 1920, 30
TRANS = 0.45

def run(cmd):
    subprocess.run(cmd, check=True)

def duration(path):
    return float(subprocess.check_output([
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(path)
    ]))

def stamp(t):
    cs = round(t * 100)
    return f"{cs//360000}:{(cs//6000)%60:02}:{(cs//100)%60:02}.{cs%100:02}"

def main():
    data = json.loads(
        (BASE / "scripts/approved_scenes.json").read_text(encoding="utf-8")
    )
    scenes = sorted(data["scenes"], key=lambda x: x["scene_number"])
    images = [BASE / f"scenes/scene_{i:02}.jpg" for i in range(1, 9)]

    for p in [AUDIO, FONT, *images]:
        if not p.exists():
            raise FileNotFoundError(p)

    total = duration(AUDIO)
    segments = [s["narration_segment"] for s in scenes]
    weights = [max(1, len(s)) for s in segments]
    spans = [total * w / sum(weights) for w in weights]

    print("Generating synchronized animated captions...")
    subprocess.run(
        [".venv-align/bin/python", str(BASE / "make_animated_subtitles.py")],
        check=True
    )

    inputs = []
    filters = []

    for i, (img, span) in enumerate(zip(images, spans)):
        length = span + (TRANS if i < 7 else 0)
        frames = math.ceil(length * FPS)

        inputs += [
            "-loop", "1", "-framerate", str(FPS),
            "-t", str(length), "-i", str(img)
        ]

        filters.append(
            f"[{i}:v]scale={W}:{H}:force_original_aspect_ratio=increase,"
            f"crop={W}:{H},"
            f"zoompan=z='min(zoom+0.0005,1.08)':"
            f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
            f"d=1:s={W}x{H}:fps={FPS},"
            f"trim=end_frame={frames},setpts=PTS-STARTPTS,"
            f"format=yuv420p[v{i}]"
        )

    previous = "v0"
    elapsed = spans[0]

    for i in range(1, 8):
        current = f"mix{i}"
        filters.append(
            f"[{previous}][v{i}]xfade=transition=fade:"
            f"duration={TRANS}:offset={elapsed:.4f}[{current}]"
        )
        previous = current
        elapsed += spans[i]

    ass_path = str(ASS.resolve())
    font_path = str(FONT.parent.resolve())

    filters.append(
        f"[{previous}]subtitles=filename='{ass_path}':"
        f"fontsdir='{font_path}'[final]"
    )

    command = [
        "ffmpeg", "-y", *inputs, "-i", str(AUDIO),
        "-filter_complex", ";".join(filters),
        "-map", "[final]", "-map", "8:a",
        "-t", str(total),
        "-c:v", "libx264", "-preset", "veryfast",
        "-crf", "21", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k",
        "-movflags", "+faststart", str(OUT)
    ]

    OUT.parent.mkdir(exist_ok=True)
    print("Rendering your Aakhir Kyun video...")
    run(command)
    print("VIDEO CREATED:", OUT)
    print("Duration:", duration(OUT), "seconds")

if __name__ == "__main__":
    main()
