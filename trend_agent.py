"""
TREND RESEARCH AGENT
---------------------
Kaam: Tech/Education niche ke liye latest trends dhoondta hai (DuckDuckGo se),
phir Nemotron (via OpenRouter) se unko score/filter karwata hai taaki sirf
content-worthy trends bachein.
"""

import json
import time
from ddgs import DDGS
from openai import OpenAI

# ============ CONFIG ============
# Apni Nemotron API key yahan daalo (NVIDIA build.nvidia.com se mili hui, "nvapi-" se start hoti hai)
NVIDIA_API_KEY = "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"

# NVIDIA ke through Nemotron model (build.nvidia.com free endpoint)
MODEL_NAME = "nvidia/nemotron-3.5-lightning-30b-a3b"

NICHE = "Tech and Education"

# NVIDIA ka API OpenAI-compatible hai, isliye same OpenAI client chalega
client = OpenAI(
    base_url="https://integrate.api.nvidia.com/v1",
    api_key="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",
)


def search_trends(query: str, max_results: int = 8, retries: int = 3):
    """DuckDuckGo se latest news/trends search karta hai (rate-limit safe)."""
    results = []
    for attempt in range(retries):
        try:
            with DDGS() as ddgs:
                for r in ddgs.news(query, max_results=max_results):
                    results.append({
                        "title": r.get("title", ""),
                        "snippet": r.get("body", ""),
                        "date": r.get("date", ""),
                        "url": r.get("url", ""),
                    })
            return results
        except Exception as e:
            wait = 5 * (attempt + 1)
            print(f"⚠️ Search rate-limited ho gaya ('{query}'). {wait}s wait karke retry kar raha hoon... ({attempt+1}/{retries})")
            time.sleep(wait)
    print(f"❌ '{query}' ke liye search fail ho gaya, skip kar raha hoon.")
    return results


def call_nemotron(prompt: str) -> str:
    """Nemotron ko ek prompt bhejta hai aur text response wapas deta hai."""
    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
        max_tokens=2500,
        extra_body={"chat_template_kwargs": {"enable_thinking": False}},
    )
    return response.choices[0].message.content


def score_and_filter_trends(raw_trends: list, niche: str, top_n: int = 5):
    """
    Nemotron se raw trends ko relevance ke hisaab se score aur filter karwata hai.
    Return: top_n trends ki list, har ek ke saath ek 'reason' (kyun relevant hai)
    """
    trends_text = "\n".join(
        f"{i+1}. {t['title']} — {t['snippet'][:150]}"
        for i, t in enumerate(raw_trends)
    )

    prompt = f"""Tum ek content strategist ho jo "{niche}" niche ke liye kaam karte ho.

Neeche kuch aaj ke trending topics/news diye gaye hain:

{trends_text}

Tumhara kaam:
1. In topics ko relevance ke hisaab se score do (1-10) — kya ye "{niche}" audience
   (jaise students, developers, tech enthusiasts) ke liye content-worthy hai?
2. Upar diye topics mein se sirf top {top_n} topics chuno jo sabse zyada engaging aur relevant hain.
3. Har chune hue topic ke liye ek chhota reason do ke ye kyun content ke liye achha hai.

CRITICAL RULES:
- "title" field mein topic ka ASLI/ACTUAL title daalna hai (upar list se), placeholder ya "..." nahi.
- "reason" field mein ek real, specific sentence likhna hai — generic ya khaali nahi.
- Kam se kam {top_n} alag-alag topics honi chahiye (agar utne available hain).
- Sirf neeche jaisa JSON format use karo, lekin values apni khud ki likhna, example ko copy mat karna.

Example ka sirf STRUCTURE follow karo (values yeh nahi honi chahiye):
{{
  "selected_trends": [
    {{
      "title": "Naya AI coding tool launch hua jo developers ka kaam 2x fast karta hai",
      "score": 9,
      "reason": "Developers aur students dono ke liye directly useful hai, high search interest bhi hai"
    }}
  ]
}}

Ab tumhara actual jawab (sirf JSON, koi extra text nahi):
"""

    raw_response = call_nemotron(prompt)

    # JSON nikalne ki koshish karo (agar model ke response mein extra text ho toh bhi handle ho)
    try:
        start = raw_response.index("{")
        end = raw_response.rindex("}") + 1
        json_str = raw_response[start:end]
        parsed = json.loads(json_str)
        trends = parsed.get("selected_trends", [])

        # Placeholder values check karo (agar model ne example copy kiya ho)
        clean_trends = [
            t for t in trends
            if t.get("title", "").strip() not in ("", "...", "…")
            and t.get("reason", "").strip() not in ("", "...", "…")
        ]
        if len(clean_trends) < len(trends):
            print(f"⚠️ {len(trends) - len(clean_trends)} placeholder/khaali entries hata di gayi.")
        return clean_trends
    except (ValueError, json.JSONDecodeError):
        print("⚠️ Nemotron response ko parse nahi kar paya. Raw response neeche hai:")
        print(raw_response)
        return []


def get_top_trends(niche: str = NICHE, top_n: int = 5):
    """Poora trend research pipeline: search + score + filter."""
    print(f"🔍 '{niche}' ke liye trends dhoondh raha hoon...")

    search_queries = [
        "latest AI technology news",
        "new programming tools 2026",
        "tech education trends",
    ]

    all_trends = []
    for i, q in enumerate(search_queries):
        all_trends.extend(search_trends(q, max_results=6))
        if i < len(search_queries) - 1:
            time.sleep(3)  # queries ke beech gap taaki rate-limit na lage

    print(f"✅ {len(all_trends)} raw trends mile. Ab Nemotron se filter kar raha hoon...")

    top_trends = score_and_filter_trends(all_trends, niche, top_n)

    print(f"🎯 Top {len(top_trends)} trends chun liye gaye:\n")
    for t in top_trends:
        print(f"  • [{t['score']}/10] {t['title']}")
        print(f"    Reason: {t['reason']}\n")

    return top_trends


if __name__ == "__main__":
    get_top_trends()
