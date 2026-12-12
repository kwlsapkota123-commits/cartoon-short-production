#!/usr/bin/env bash
set -e

cd "$(dirname "$0")"

echo "======================================"
echo " AAKHIR KYUN VIDEO PRODUCTION"
echo "======================================"

echo ""
echo "Checking required files..."

if [ ! -f input/narration.txt ]; then
    echo "ERROR: input/narration.txt is missing."
    exit 1
fi

PARAGRAPHS=$(grep -cve '^[[:space:]]*$' input/narration.txt || true)

if [ "$PARAGRAPHS" -ne 8 ]; then
    echo "ERROR: narration.txt must contain exactly 8 non-empty paragraphs."
    echo "Found: $PARAGRAPHS"
    exit 1
fi

if [ ! -f input/audio/narration.mp3 ]; then
    echo "ERROR: Add narration.mp3 to input/audio/"
    exit 1
fi

for i in {1..8}; do
    FILE=$(printf "input/scenes/scene_%02d.jpg" "$i")
    if [ ! -f "$FILE" ]; then
        echo "ERROR: Missing $FILE"
        exit 1
    fi
done

if [ ! -f fonts/NotoSansDevanagari.ttf ]; then
    echo "ERROR: Devanagari font is missing."
    exit 1
fi

echo "All required files found."

echo ""
echo "[1/3] Generating word timings..."
python make_word_timing_auto.py

echo ""
echo "[2/3] Creating animated subtitles..."
python make_animated_subtitles_auto.py

echo ""
echo "[3/3] Rendering final video..."
python render_video_auto.py

echo ""
echo "======================================"
echo " VIDEO PRODUCTION COMPLETE"
echo " Output: input/output/aakhir-kyun.mp4"
echo "======================================"
