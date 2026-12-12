import os
import json
import base64
import urllib.request
from pathlib import Path

ACCOUNT_ID = os.environ.get("CLOUDFLARE_ACCOUNT_ID")
API_TOKEN = os.environ.get("CLOUDFLARE_API_TOKEN")

if not ACCOUNT_ID or not API_TOKEN:
    raise SystemExit("ERROR: Cloudflare credentials are missing.")

MODEL = "@cf/black-forest-labs/flux-1-schnell"
API_URL = f"https://api.cloudflare.com/client/v4/accounts/{ACCOUNT_ID}/ai/run/{MODEL}"

plan = json.loads(
    Path("scripts/approved_scenes.json").read_text(encoding="utf-8")
)

Path("scenes").mkdir(exist_ok=True)

for scene in plan["scenes"]:
    number = scene["scene_number"]
    output = Path(f"scenes/scene_{number:02d}.jpg")

    prompt = (
        plan["style"] + ". "
        + plan["character_guide"] + ". "
        + scene["image_prompt"]
    )

    payload = json.dumps({"prompt": prompt}).encode("utf-8")

    request = urllib.request.Request(
        API_URL,
        data=payload,
        headers={
            "Authorization": f"Bearer {API_TOKEN}",
            "Content-Type": "application/json"
        },
        method="POST"
    )

    print(f"Generating scene {number}/8...")

    try:
        with urllib.request.urlopen(request, timeout=180) as response:
            result = json.loads(response.read())

        if not result.get("success"):
            raise RuntimeError(str(result.get("errors", "Unknown API error")))

        image_data = result.get("result", {}).get("image")
        if not image_data:
            raise RuntimeError("No image returned by Cloudflare.")

        output.write_bytes(base64.b64decode(image_data))
        print(f"Saved: {output}")

    except Exception as error:
        print(f"FAILED on scene {number}: {error}")
        raise SystemExit(1)

print("\nSUCCESS: All 8 cartoon scenes generated.")
