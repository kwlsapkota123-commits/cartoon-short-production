import os
import sys
import json
import urllib.request
from pathlib import Path

if len(sys.argv) < 2:
    print('Usage: python3 generate_script.py "Video topic"')
    sys.exit(1)

topic = " ".join(sys.argv[1:])
research_file = Path("research/research.txt")

if not research_file.exists():
    print("ERROR: Research file not found. Run research.py first.")
    sys.exit(1)

research = research_file.read_text(encoding="utf-8")

prompt = f"""
Create a high-quality Hindi YouTube Shorts script for Aakhir Kyun.

TOPIC: {topic}

RESEARCH MATERIAL:
{research[:14000]}

STRICT REQUIREMENTS:
1. Write fluent, natural, conversational Hindi in Devanagari, suitable for audiences in Nepal and India.
2. The narration must sound like a real Hindi storyteller speaking to viewers, not like a textbook or translated article.
3. Use simple everyday Hindi. Avoid awkward grammar, unnatural phrases, incorrect transliterations and unnecessary English mixing.
4. Use suspense, curiosity and occasional light desi humour without forcing jokes.
5. Tell one complete, engaging story rather than listing unrelated facts.
6. Aim for approximately 120-150 spoken Hindi words, but prioritize a complete and understandable story.
7. Begin with a strong curiosity hook that makes viewers want to continue watching.
8. Build suspense progressively. Reveal information in a logical order.
9. Use only claims supported by the supplied research. Never invent facts, dates, numbers, quotations, historical explanations or scientific details.
10. Prefer scientific studies, official sources and reputable journalism. Treat Wikipedia, Quora and personal blogs as weaker sources.
11. If a claim is uncertain, unsupported or contradicted by sources, omit it.
12. Explain scientific or unfamiliar ideas in simple Hindi that an ordinary viewer can understand.
13. Do not exaggerate danger, mystery or historical significance just to make the story dramatic.
14. End with a memorable question that encourages viewers to comment.
15. Create 6 to 8 chronological 2D cartoon scenes that visually tell the narration.
16. Each scene must have a Hindi narration segment, a detailed English image prompt and simple camera movement.
17. The narration segments together must cover the complete narration in the correct order without adding new facts.
18. Keep character appearance, clothing, age, hairstyle and other visual details consistent throughout the scenes whenever the same character appears.
19. Choose characters and visual settings according to the individual story. Do not reuse unrelated characters from previous topics.
20. Image prompts must describe clear, visually understandable 2D cartoon illustrations with expressive characters, clean outlines and attractive colours.
21. No text, subtitles, logos or watermarks inside generated images.
22. Before returning the JSON, check Hindi grammar, factual consistency, scene order and completeness.

Return ONLY valid JSON in this exact structure:
{{
  "title": "Hindi title",
  "hook": "Opening hook in Hindi",
  "narration": "Complete Hindi narration",
  "ending_question": "Question in Hindi",
  "scenes": [
    {{
      "scene_number": 1,
      "narration_segment": "Hindi spoken lines",
      "image_prompt": "Detailed English 2D cartoon image prompt",
      "camera_motion": "Simple movement"
    }}
  ]
}}
"""

url = (
    "https://api.cloudflare.com/client/v4/accounts/"
    + os.environ["CLOUDFLARE_ACCOUNT_ID"]
    + "/ai/run/@cf/openai/gpt-oss-20b"
)

payload = {
    "messages": [
        {
            "role": "system",
            "content": "You are an expert Hindi short-video storyteller and 2D animation scene planner. Follow the user's format exactly."
        },
        {"role": "user", "content": prompt}
    ],
    "max_tokens": 4000,
    "reasoning_effort": "low",
    "temperature": 0.7
}

request = urllib.request.Request(
    url,
    data=json.dumps(payload).encode(),
    headers={
        "Authorization": "Bearer " + os.environ["CLOUDFLARE_API_TOKEN"],
        "Content-Type": "application/json"
    },
    method="POST"
)

try:
    with urllib.request.urlopen(request, timeout=120) as response:
        result = json.loads(response.read())

    choice = result.get("result", {}).get("choices", [{}])[0]
    message = choice.get("message") or {}
    content = message.get("content")

    if not isinstance(content, str) or not content.strip():
        print("No final script returned by the AI.")
        print("Finish reason:", choice.get("finish_reason"))
        print("Reasoning available:", bool(message.get("reasoning_content")))
        sys.exit(1)
    Path("scripts").mkdir(exist_ok=True)
    Path("scripts/latest_script.txt").write_text(content, encoding="utf-8")

    cleaned = content.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.split("\n", 1)[1].rsplit("```", 1)[0].strip()

    try:
        parsed = json.loads(cleaned)
        Path("scripts/latest_script.json").write_text(
            json.dumps(parsed, ensure_ascii=False, indent=2),
            encoding="utf-8"
        )
        print("SUCCESS: Structured Hindi script created.")
        print("Title:", parsed.get("title", ""))
        print("Scenes:", len(parsed.get("scenes", [])))
        print("Saved in scripts/latest_script.json")
    except json.JSONDecodeError:
        print("The model returned text that is not valid JSON.")
        print("Raw output saved in scripts/latest_script.txt")
        print(content[:2500])

except Exception as error:
    print("SCRIPT GENERATION FAILED:", error)
