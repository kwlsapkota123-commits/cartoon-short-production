import json
import re
import subprocess
from pathlib import Path

BASE = Path(__file__).parent
NARRATION = BASE / "input/narration.txt"
AUDIO = BASE / "input/audio/narration.mp3"
OUTPUT = BASE / "input/output/word_timing.json"

def get_duration(path):
    return float(subprocess.check_output([
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(path)
    ]))

def main():
    if not NARRATION.exists() or not AUDIO.exists():
        raise FileNotFoundError("Narration text or narration audio is missing.")

    segments = [
        line.strip()
        for line in NARRATION.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]

    if len(segments) != 8:
        raise ValueError(
            f"Expected exactly 8 non-empty paragraphs, found {len(segments)}."
        )

    total = get_duration(AUDIO)
    scene_weights = [max(1, len(s)) for s in segments]
    scene_spans = [
        total * w / sum(scene_weights)
        for w in scene_weights
    ]

    result = []
    scene_start = 0.0

    for group, (segment, span) in enumerate(
        zip(segments, scene_spans), start=1
    ):
        words = re.findall(r"\S+", segment)

        if not words:
            raise ValueError(f"Scene {group} has no words.")

        weights = []
        for word in words:
            weight = max(1, len(word))
            if re.search(r"[,،;؛:]$", word):
                weight += 2
            elif re.search(r"[.!?।॥]$", word):
                weight += 4
            weights.append(weight)

        total_weight = sum(weights)
        current = scene_start

        for index, (word, weight) in enumerate(zip(words, weights)):
            word_duration = span * weight / total_weight
            word_end = (
                scene_start + span
                if index == len(words) - 1
                else current + word_duration
            )

            result.append({
                "start": round(current, 3),
                "end": round(word_end, 3),
                "word": word,
                "group": group
            })
            current = word_end

        scene_start += span

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(
        json.dumps(result, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    print("Word timing file created:", OUTPUT)
    print("Words:", len(result))
    print("Scene groups:", len(segments))
    print("Audio duration:", round(total, 2), "seconds")
    print("Note: Word timings are estimates, not exact speech alignment.")

if __name__ == "__main__":
    main()
