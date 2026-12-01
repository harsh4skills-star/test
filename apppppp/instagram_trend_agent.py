"""
INSTAGRAM TREND AGENT
-----------------------
Kaam: Instagram Reels ke liye trending formats, hashtags, aur content styles
dhoondta hai. Instagram ka koi free official trends API nahi hai, isliye
web search (DuckDuckGo) + Nemotron ka combination use karte hain — search se
raw signals milte hain, Nemotron unhe structure aur tech/education niche ke
hisaab se filter karta hai.
"""

import json
import time
from ddgs import DDGS
from openai import OpenAI

# ============ CONFIG (trend_agent.py jaisa hi) ============
NVIDIA_API_KEY = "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"
MODEL_NAME = "nvidia/nemotron-3.5-lightning-30b-a3b"
NICHE = "Tech and Education"

client = OpenAI(
    base_url="https://integrate.api.nvidia.com/v1",
    api_key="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",
)


def call_nemotron(prompt: str, max_tokens: int = 2000) -> str:
    """Nemotron ko ek prompt bhejta hai aur text response wapas deta hai."""
    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
        max_tokens=max_tokens,
        extra_body={"chat_template_kwargs": {"enable_thinking": False}},
    )
    return response.choices[0].message.content


def search_web(query: str, max_results: int = 6, retries: int = 3):
    """DuckDuckGo se search karta hai (rate-limit safe retry ke saath)."""
    results = []
    for attempt in range(retries):
        try:
            with DDGS() as ddgs:
                for r in ddgs.text(query, max_results=max_results):
                    results.append({
                        "title": r.get("title", ""),
                        "snippet": r.get("body", ""),
                        "url": r.get("href", ""),
                    })
            return results
        except Exception:
            wait = 5 * (attempt + 1)
            print(f"⚠️ Search rate-limited ('{query}'). {wait}s wait kar raha hoon... ({attempt+1}/{retries})")
            time.sleep(wait)
    print(f"❌ '{query}' search fail ho gaya, skip kar raha hoon.")
    return results


def extract_json(raw_response: str):
    """Response se JSON block nikalta hai."""
    try:
        start = raw_response.index("{")
        end = raw_response.rindex("}") + 1
        return json.loads(raw_response[start:end])
    except (ValueError, json.JSONDecodeError):
        print("⚠️ JSON parse nahi ho paya. Raw response:")
        print(raw_response)
        return None


def get_instagram_trends(niche: str = NICHE, top_n: int = 5):
    """
    Instagram Reels ke liye trending formats/hashtags/content-styles dhoondta hai,
    specifically "{niche}" ke liye relevant.
    """
    print(f"🔍 Instagram Reels trends dhoondh raha hoon ('{niche}' niche ke liye)...")

    search_queries = [
        "trending Instagram Reels formats 2026",
        "trending Instagram hashtags tech education",
        "viral Reels ideas for tech creators",
    ]

    all_results = []
    for i, q in enumerate(search_queries):
        all_results.extend(search_web(q, max_results=6))
        if i < len(search_queries) - 1:
            time.sleep(3)

    print(f"✅ {len(all_results)} raw results mile. Ab Nemotron se structure kar raha hoon...")

    results_text = "\n".join(
        f"{i+1}. {r['title']} — {r['snippet'][:150]}"
        for i, r in enumerate(all_results)
    )

    prompt = f"""Tum ek Instagram content strategist ho, niche: "{niche}".

Neeche kuch web search results hain jo Instagram Reels trends, formats, aur
hashtags ke baare mein hain:

{results_text}

Tumhara kaam:
1. In results se REAL, SPECIFIC signals nikalo — jaise "abhi ye content format
   trending hai" ya "ye hashtags use ho rahe hain" ya "ye reel style viral hai".
2. Sirf wahi nikalo jo "{niche}" niche ke creators ke liye directly useful ho.
3. Top {top_n} trends/formats/hashtag-groups chuno.
4. Har ek ke liye ek chhota reason do ke ye kyun abhi kaam ka hai.

CRITICAL RULES:
- Placeholder ya generic baatein mat likho ("hashtags use karo" jaisa vague nahi).
- Agar search results mein kaafi specific info nahi hai, toh apna best-effort
  knowledge use karke bhi REAL, USABLE suggestions do (jaise specific hashtag
  examples, specific reel format names jaise "POV style", "Day in the life",
  "3-second hook + text overlay").
- Har entry mein "type" field batao: "format", "hashtag_group", ya "audio_trend".

Sirf neeche jaisa JSON format mein jawab do, koi extra text nahi:

{{
  "instagram_trends": [
    {{
      "title": "specific trend/format ka naam",
      "type": "format",
      "reason": "ye kyun abhi kaam ka hai, specific reason",
      "how_to_use": "is niche ke content mein ise kaise apply karein"
    }}
  ]
}}
"""

    raw_response = call_nemotron(prompt, max_tokens=2500)
    parsed = extract_json(raw_response)

    if not parsed:
        return []

    trends = parsed.get("instagram_trends", [])

    # Placeholder/khaali entries filter karo
    clean_trends = [
        t for t in trends
        if t.get("title", "").strip() not in ("", "...", "…")
    ]

    print(f"🎯 Top {len(clean_trends)} Instagram trends mile:\n")
    for t in clean_trends:
        print(f"  • [{t.get('type', 'N/A')}] {t['title']}")
        print(f"    Reason: {t.get('reason', '')}")
        print(f"    Kaise use karein: {t.get('how_to_use', '')}\n")

    return clean_trends


if __name__ == "__main__":
    get_instagram_trends()
