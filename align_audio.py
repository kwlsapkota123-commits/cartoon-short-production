import json
from pathlib import Path
from faster_whisper import WhisperModel

BASE = Path(__file__).parent
print("Loading Hindi speech model...")
model = WhisperModel("small", device="cpu", compute_type="int8")

segments, info = model.transcribe(
    str(BASE / "audio/narration.mp3"),
    language="hi",
    word_timestamps=True
)

result = []
for segment in segments:
    for word in segment.words or []:
        result.append({
            "start": round(word.start, 3),
            "end": round(word.end, 3),
            "word": word.word.strip()
        })

output = BASE / "subtitles/word_timestamps.json"
output.parent.mkdir(exist_ok=True)
output.write_text(
    json.dumps(result, ensure_ascii=False, indent=2),
    encoding="utf-8"
)

print("Language:", info.language)
print("Words saved:", len(result))
print("File:", output)
print("First 10 words:")
for word in result[:10]:
    print(word)
