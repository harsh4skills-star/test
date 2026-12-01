"""
SCRIPT WRITING AGENT
---------------------
Kaam: Ek trend leke pehle ek engaging "angle" nikalta hai, phir usi angle se
teen alag platform formats mein script likhta hai:
  1. Reels/Shorts (15-45 sec)
  2. YouTube long-form (8-15 min)
  3. LinkedIn/Twitter text post

Ye trend_agent.py se mile trends ke saath kaam karta hai.
"""

import json
import time
from openai import OpenAI

# ============ CONFIG (trend_agent.py jaisa hi) ============
NVIDIA_API_KEY = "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"
MODEL_NAME = "nvidia/nemotron-3.5-lightning-30b-a3b"
NICHE = "Tech and Education"

client = OpenAI(
    base_url="https://integrate.api.nvidia.com/v1",
    api_key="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",
)


def call_nemotron(prompt: str, max_tokens: int = 3000) -> str:
    """Nemotron ko ek prompt bhejta hai aur text response wapas deta hai."""
    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.8,
        max_tokens=max_tokens,
        extra_body={"chat_template_kwargs": {"enable_thinking": False}},
    )
    return response.choices[0].message.content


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


def generate_angle(trend_title: str, trend_reason: str, niche: str = NICHE):
    """
    Ek raw trend leke usse ek specific, content-worthy 'angle' nikalta hai —
    sirf news repeat karne ke bajaye audience ke liye ek hook/perspective banata hai.
    """
    prompt = f"""Tum ek content strategist ho, niche: "{niche}".

Trend: {trend_title}
Kyun relevant hai: {trend_reason}

Iska ek sharp, specific "content angle" nikalo — sirf news repeat mat karo,
balki batao ye audience ke liye kyun matter karta hai ya unhe kya karna chahiye.

Hinglish mein likho (Hindi + English mix, jaise normal log baat karte hain) —
pure English ya pure Hindi/Devanagari mein mat likho.

Example angle style: "Ye tool students ka coding seekhne ka tarika badal sakta hai — yahan hai kaise use karein"

Sirf ye JSON format mein jawab do (koi extra text nahi):
{{
  "angle": "ek specific, engaging content angle (1-2 lines), Hinglish mein",
  "hook": "ek attention-grabbing opening line jo video/post shuru karega, Hinglish mein"
}}
"""
    raw = call_nemotron(prompt, max_tokens=500)
    result = extract_json(raw)
    return result if result else {"angle": trend_title, "hook": trend_title}


def generate_scripts(trend_title: str, angle: str, hook: str, niche: str = NICHE):
    """
    Ek angle leke teen platform formats mein script generate karta hai:
    Reels/Shorts, YouTube long-form, LinkedIn/Twitter post.

    Note: JSON ki jagah text-delimiters use kiye hain kyunki lambe scripts mein
    quotes/markdown/newlines aksar JSON ko invalid bana dete hain.
    """
    prompt = f"""Tum ek expert content scriptwriter ho, niche: "{niche}".

Trend: {trend_title}
Content angle: {angle}
Hook line: {hook}

Ab isi angle se TEEN alag scripts likho.

LANGUAGE STYLE (bahut important): Scripts **Hinglish** mein likho — jaise
normal log baat karte hain roz-marra mein (Hindi + English mix, jaise
"Ye tool aapka coding seekhna 2x fast kar dega" ya "Is trend ke baare mein
baat karte hain"). PURE English mein mat likho, aur PURE Hindi/Devanagari
mein bhi mat likho — natural Hinglish jo casual conversation jaisa lage.
Technical terms (jaise "AI", "portfolio", "prompt engineering") English mein
hi rakho kyunki wahi normal hai, lekin sentences ka structure Hinglish hona
chahiye.

1. REELS/SHORTS (15-45 sec ka video script):
   - Hook (pehli 3 second mein attention pakadna)
   - Body (quick, punchy explanation ya tip)
   - CTA (follow/comment/share ka call-to-action)

2. YOUTUBE LONG-FORM (8-12 min video ka outline/script):
   - Intro (hook + kya seekhenge)
   - Main content (detailed explanation, examples ke saath, 3-4 points mein)
   - Outro (summary + CTA)

3. LINKEDIN/TWITTER POST (text-only, insight/opinion style):
   - Ek achha opening line
   - 2-3 short paragraphs ya bullet points
   - Ek closing thought ya question (engagement ke liye)

STRICT FORMAT: Apna jawab EXACTLY neeche diye structure mein do. Har section
ka content in markers ke beech mein likho. Markers ko hi-bahi copy karo, kuch
badalna nahi. JSON, backticks, ya koi extra formatting mat use karo.

===REELS_SCRIPT_START===
(yahan reels/shorts ka poora script, Hinglish mein)
===REELS_SCRIPT_END===

===YOUTUBE_SCRIPT_START===
(yahan youtube ka poora script, Hinglish mein)
===YOUTUBE_SCRIPT_END===

===LINKEDIN_POST_START===
(yahan linkedin/twitter post, Hinglish mein)
===LINKEDIN_POST_END===
"""
    raw = call_nemotron(prompt, max_tokens=3000)
    return parse_delimited_scripts(raw)


def parse_delimited_scripts(raw_response: str):
    """Delimiter-based response se teeno scripts nikalta hai."""
    def extract_between(text, start_marker, end_marker):
        try:
            start = text.index(start_marker) + len(start_marker)
            end = text.index(end_marker, start)
            return text[start:end].strip()
        except ValueError:
            return ""

    reels = extract_between(raw_response, "===REELS_SCRIPT_START===", "===REELS_SCRIPT_END===")
    youtube = extract_between(raw_response, "===YOUTUBE_SCRIPT_START===", "===YOUTUBE_SCRIPT_END===")
    linkedin = extract_between(raw_response, "===LINKEDIN_POST_START===", "===LINKEDIN_POST_END===")

    if not (reels or youtube or linkedin):
        print("⚠️ Delimiters nahi mile response mein. Raw response:")
        print(raw_response)
        return None

    return {
        "reels_script": reels,
        "youtube_script": youtube,
        "linkedin_post": linkedin,
    }


def process_trend(trend: dict, niche: str = NICHE):
    """
    Ek trend ko poora pipeline se guzaarta hai: angle nikalna + scripts likhna.
    Return: dict jisme trend, angle, aur teeno scripts hon.
    """
    title = trend.get("title", "")
    reason = trend.get("reason", "")

    print(f"✍️  Angle nikal raha hoon: {title[:60]}...")
    angle_data = generate_angle(title, reason, niche)
    angle = angle_data.get("angle", "")
    hook = angle_data.get("hook", "")

    print(f"   Angle: {angle}")
    print(f"📝 Scripts likh raha hoon (Reels + YouTube + LinkedIn)...")

    scripts = generate_scripts(title, angle, hook, niche)

    if not scripts:
        print(f"   ⚠️ Scripts generate nahi ho paye is trend ke liye, skip kar raha hoon.\n")
        return None

    print(f"   ✅ Scripts ready!\n")

    return {
        "trend_title": title,
        "angle": angle,
        "hook": hook,
        "reels_script": scripts.get("reels_script", ""),
        "youtube_script": scripts.get("youtube_script", ""),
        "linkedin_post": scripts.get("linkedin_post", ""),
    }


def process_all_trends(trends: list, niche: str = NICHE):
    """Sab trends ke liye angle + scripts generate karta hai, ek-ek karke."""
    all_content = []
    for i, trend in enumerate(trends):
        print(f"\n--- Trend {i+1}/{len(trends)} ---")
        content = process_trend(trend, niche)
        if content:
            all_content.append(content)
        if i < len(trends) - 1:
            time.sleep(2)  # API pe zyada load na ho isliye chhota gap
    return all_content


if __name__ == "__main__":
    # Test ke liye ek sample trend (asli use mein ye trend_agent.py se aayega)
    sample_trend = {
        "title": "Top Technology Trends That Will Shape 2026",
        "reason": "Students aur tech enthusiasts ke liye future skills planning mein madad karta hai",
    }
    result = process_trend(sample_trend)
    print(json.dumps(result, indent=2, ensure_ascii=False))
