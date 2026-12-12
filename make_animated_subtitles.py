import json
from pathlib import Path

BASE = Path(__file__).parent
SOURCE = BASE / "subtitles/word_timing_approx.json"
OUTPUT = BASE / "subtitles/captions_animated.ass"

data = json.loads(SOURCE.read_text(encoding="utf-8"))

def stamp(t):
    cs = round(t * 100)
    return f"{cs//360000}:{(cs//6000)%60:02}:{(cs//100)%60:02}.{cs%100:02}"

def split_lines(words):
    if len(" ".join(w["word"] for w in words)) <= 30:
        return words, None

    choices = []
    for i in range(1, len(words)):
        left = len(" ".join(w["word"] for w in words[:i]))
        right = len(" ".join(w["word"] for w in words[i:]))
        choices.append((max(left, right), i))

    _, split = min(choices)
    return words, split

header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Noto Sans Devanagari,72,&H00FFFFFF,&H0000FFFF,&H00101010,&H80000000,-1,0,0,0,100,100,0,0,1,4,2,2,90,90,210,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

lines = [header]
groups = {}

for item in data:
    groups.setdefault(item["group"], []).append(item)

phrase_count = 0

for group_number in sorted(groups):
    words = groups[group_number]

    for start_index in range(0, len(words), 5):
        phrase = words[start_index:start_index + 5]
        _, split = split_lines(phrase)

        total_cs = round((phrase[-1]["end"] - phrase[0]["start"]) * 100)
        durations = [
            round((w["end"] - w["start"]) * 100)
            for w in phrase
        ]

        durations[-1] += total_cs - sum(durations)
        durations = [max(1, d) for d in durations]

        caption = [r"{\fscx85\fscy85\t(0,90,\fscx110\fscy110)\t(90,160,\fscx100\fscy100)}"]

        for i, (word, duration) in enumerate(zip(phrase, durations)):
            if split is not None and i == split:
                caption.append(r"\N")
            caption.append("{\\k" + str(duration) + "}" + word["word"])

        lines.append(
            f"Dialogue: 0,{stamp(phrase[0]['start'])},"
            f"{stamp(phrase[-1]['end'])},Default,,0,0,0,,"
            + " ".join(caption).replace(" \\N ", r"\N")
            + "\n"
        )
        phrase_count += 1

OUTPUT.write_text("".join(lines), encoding="utf-8")

print("Animated subtitle file created:", OUTPUT)
print("Words:", len(data))
print("Subtitle groups:", phrase_count)
print("Highlight: yellow")
print("Maximum words per group: 5")
