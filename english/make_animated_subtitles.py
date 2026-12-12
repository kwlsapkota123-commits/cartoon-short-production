import json
import re
from pathlib import Path
from difflib import SequenceMatcher

BASE = Path(__file__).parent
TIMINGS = BASE / "subtitles/word_timestamps.json"
SCENES = BASE / "scripts/approved_scenes.json"
OUTPUT = BASE / "subtitles/captions_animated.ass"

def stamp(t):
    cs = round(t * 100)
    return f"{cs//360000}:{(cs//6000)%60:02}:{(cs//100)%60:02}.{cs%100:02}"

def clean(word):
    return re.sub(r"[^a-z0-9]", "", word.lower())

def main():
    data = json.loads(SCENES.read_text(encoding="utf-8"))
    scenes = sorted(data["scenes"], key=lambda x: x["scene_number"])
    approved = " ".join(s["narration_segment"] for s in scenes)
    canonical = re.findall(r"[A-Za-z0-9]+(?:[-'][A-Za-z0-9]+)*[.,!?;:]?", approved)

    raw = json.loads(TIMINGS.read_text(encoding="utf-8"))
    detected = []
    i = 0
    while i < len(raw):
        word = raw[i]["word"]
        start, end = float(raw[i]["start"]), float(raw[i]["end"])
        if i + 1 < len(raw) and raw[i+1]["word"].startswith("-"):
            word += raw[i+1]["word"]
            end = float(raw[i+1]["end"])
            i += 1
        detected.append((clean(word), start, end))
        i += 1

    a = [clean(w) for w in canonical]
    b = [w[0] for w in detected]
    matcher = SequenceMatcher(None, a, b, autojunk=False)
    anchors = {}
    for block in matcher.get_matching_blocks():
        for j in range(block.size):
            anchors[block.a+j] = detected[block.b+j][1:]

    if len(anchors) < len(canonical) * 0.5:
        raise ValueError("Too few matching words. Alignment needs review.")

    mapped = {}
    keys = sorted(anchors)
    for k in keys:
        mapped[k] = anchors[k]

    for i in range(len(canonical)):
        if i in mapped:
            continue
        left = max((k for k in keys if k < i), default=None)
        right = min((k for k in keys if k > i), default=None)
        if left is not None and right is not None:
            ls, le = mapped[left]
            rs, right_end = mapped[right]
            count = right - left
            start = le + (rs - le) * (i-left) / count
            end = le + (rs - le) * (i-left+1) / count
        elif right is not None:
            rs, right_end = mapped[right]
            start = max(0, rs - 0.32 * (right-i+1))
            end = rs - 0.32 * (right-i)
        else:
            ls, le = mapped[left]
            start = le + 0.32 * (i-left-1)
            end = start + 0.28
        mapped[i] = (start, max(start+0.08, end))

    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,DejaVu Sans,68,&H00FFFFFF,&H0000FFFF,&H00101010,&H90000000,-1,0,0,0,100,100,0,0,1,4,2,2,90,90,210,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = [header]

    for pos in range(0, len(canonical), 5):
        group = canonical[pos:pos+5]
        indexes = list(range(pos, pos+len(group)))
        start = mapped[indexes[0]][0]
        end = mapped[indexes[-1]][1]
        words = []
        for idx, word in zip(indexes, group):
            s, e = mapped[idx]
            duration = max(1, round((e-s)*100))
            words.append(r"{\kf" + str(duration) + "}" + word)

        if len(words) > 3:
            text = " ".join(words[:3]) + r"\N" + " ".join(words[3:])
        else:
            text = " ".join(words)

        text = r"{\fscx92\fscy92\t(0,120,\fscx100\fscy100)}" + text
        lines.append(
            f"Dialogue: 0,{stamp(start)},{stamp(end)},Default,,0,0,0,,{text}\n"
        )

    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_text("".join(lines), encoding="utf-8")
    print("Animated subtitles created:", OUTPUT)
    print("Approved words:", len(canonical))
    print("Matched audio words:", len(anchors))
    print("Caption groups:", (len(canonical)+4)//5)

if __name__ == "__main__":
    main()
