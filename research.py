import os, json, urllib.request, sys
from pathlib import Path

if len(sys.argv) < 2:
    print('Usage: python3 research.py "Your video topic"')
    sys.exit(1)

topic = " ".join(sys.argv[1:])
payload = {
    "api_key": os.environ["TAVILY_API_KEY"],
    "query": topic + " interesting facts history evidence reliable sources",
    "search_depth": "advanced",
    "max_results": 7
}

request = urllib.request.Request(
    "https://api.tavily.com/search",
    data=json.dumps(payload).encode(),
    headers={"Content-Type": "application/json"},
    method="POST"
)

with urllib.request.urlopen(request, timeout=60) as response:
    data = json.loads(response.read())

Path("research").mkdir(exist_ok=True)
Path("research/research.json").write_text(
    json.dumps(data, ensure_ascii=False, indent=2),
    encoding="utf-8"
)

with open("research/research.txt", "w", encoding="utf-8") as f:
    f.write("VIDEO TOPIC: " + topic + "\n\n")
    for i, item in enumerate(data.get("results", []), 1):
        f.write(f"SOURCE {i}: {item.get('title', '')}\n")
        f.write(f"URL: {item.get('url', '')}\n")
        f.write(item.get("content", "") + "\n\n")

print("Research completed.")
print("Sources found:", len(data.get("results", [])))
print("Saved: research/research.txt")
