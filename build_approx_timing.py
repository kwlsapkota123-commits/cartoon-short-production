import json
import re
from pathlib import Path

base = Path(__file__).parent

text = (base / "subtitles/approved_words.txt").read_text(encoding="utf-8")
sentences = [s.strip() for s in re.split(r'(?<=[।?!])\s*', text.strip()) if s.strip()]

times = [
    (0.00, 4.12),
    (4.12, 6.12),
    (6.70, 12.44),
    (12.44, 14.40),
    (14.72, 18.22),
    (18.22, 22.44),
    (22.44, 27.30),
    (27.80, 31.74),
    (31.74, 34.84),
    (34.84, 39.52),
    (39.52, 43.60),
    (43.60, 46.94),
]

if len(sentences) != len(times):
    raise ValueError(f"Expected 12 sentences, found {len(sentences)}")

result = []

for group, (sentence, (start, end)) in enumerate(zip(sentences, times), 1):
    words = sentence.split()
    weights = [max(1, len(re.sub(r'[।?!,;:]', '', w))) for w in words]
    total_weight = sum(weights)
    cursor = start

    for i, (word, weight) in enumerate(zip(words, weights)):
        word_end = end if i == len(words) - 1 else cursor + (end - start) * weight / total_weight
        result.append({
            "start": round(cursor, 3),
            "end": round(word_end, 3),
            "word": word,
            "group": group
        })
        cursor = word_end

output = base / "subtitles/word_timing_approx.json"
output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

print("Sentence groups:", len(sentences))
print("Words timed:", len(result))
print("Output:", output)
print("First 5:", result[:5])
print("Last 5:", result[-5:])
