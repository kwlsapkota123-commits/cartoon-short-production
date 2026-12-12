import json
from pathlib import Path
from faster_whisper import WhisperModel

BASE = Path(__file__).parent
AUDIO = BASE / "audio/narration.mp3"
OUTPUT = BASE / "subtitles/word_timestamps.json"

print("Loading English speech recognition model...")
model = WhisperModel("small", device="cpu", compute_type="int8")

segments, info = model.transcribe(
    str(AUDIO),
    language="en",
    word_timestamps=True,
    vad_filter=False
)

words = []
for segment in segments:
    for word in segment.words or []:
        words.append({
            "start": round(word.start, 3),
            "end": round(word.end, 3),
            "word": word.word.strip()
        })

OUTPUT.write_text(
    json.dumps(words, indent=2, ensure_ascii=False),
    encoding="utf-8"
)

print("Word timestamps created:", OUTPUT)
print("Words detected:", len(words))
print("Audio duration:", round(info.duration, 2), "seconds")
print("First 15 words:")
for word in words[:15]:
    print(word)
