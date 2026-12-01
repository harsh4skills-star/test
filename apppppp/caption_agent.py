"""
CAPTION + HASHTAG AGENT
-------------------------
Kaam: Ek content angle/script leke har platform (Instagram, YouTube, LinkedIn/
Twitter) ke liye alag caption aur relevant hashtags generate karta hai.

Har platform ka caption style alag hota hai:
- Instagram: chhota, emoji-heavy, hashtags zyada
- YouTube: thoda detailed, SEO-friendly, keywords wale
- LinkedIn/Twitter: professional/insight tone, kam hashtags
"""

import time
from openai import OpenAI

# ============ CONFIG (baaki agents jaisa hi) ============
NVIDIA_API_KEY = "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"
MODEL_NAME = "nvidia/nemotron-3.5-lightning-30b-a3b"
NICHE = "Tech and Education"

client = OpenAI(
    base_url="https://integrate.api.nvidia.com/v1",
    api_key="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",
)


def call_nemotron(prompt: str, max_tokens: int = 1500) -> str:
    """Nemotron ko ek prompt bhejta hai aur text response wapas deta hai."""
    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
        max_tokens=max_tokens,
        extra_body={"chat_template_kwargs": {"enable_thinking": False}},
    )
    return response.choices[0].message.content


def parse_delimited_captions(raw_response: str):
    """Delimiter-based response se sab captions nikalta hai."""
    def extract_between(text, start_marker, end_marker):
        try:
            start = text.index(start_marker) + len(start_marker)
            end = text.index(end_marker, start)
            return text[start:end].strip()
        except ValueError:
            return ""

    instagram = extract_between(raw_response, "===INSTAGRAM_CAPTION_START===", "===INSTAGRAM_CAPTION_END===")
    youtube = extract_between(raw_response, "===YOUTUBE_CAPTION_START===", "===YOUTUBE_CAPTION_END===")
    linkedin = extract_between(raw_response, "===LINKEDIN_CAPTION_START===", "===LINKEDIN_CAPTION_END===")

    if not (instagram or youtube or linkedin):
        print("⚠️ Delimiters nahi mile response mein. Raw response:")
        print(raw_response)
        return None

    return {
        "instagram_caption": instagram,
        "youtube_caption": youtube,
        "linkedin_caption": linkedin,
    }


def generate_captions(trend_title: str, angle: str, niche: str = NICHE):
    """
    Ek content angle leke har platform ke liye caption + hashtags generate karta hai.
    """
    prompt = f"""Tum ek social media caption expert ho, niche: "{niche}".

Content topic: {trend_title}
Content angle: {angle}

Ab har platform ke liye ALAG caption likho — kyunki har platform ka style
alag hota hai:

1. INSTAGRAM CAPTION:
   - Chhota, punchy, emoji thoda use karo
   - End mein ek CTA line (comment/save/share karne ko bolo)
   - 8-12 hashtags: 1 badi tag, 3-4 mid-tier niche tags, baaki specific tags
     (jaise #edtech #learnontiktok #pythonforbeginners style)

2. YOUTUBE CAPTION (description):
   - Thoda detailed (3-4 lines) — SEO keywords use karo jo log search karte hain
   - Video mein kya milega uska summary
   - 4-6 relevant hashtags end mein (YouTube pe kam hashtags better hain)

3. LINKEDIN/TWITTER CAPTION:
   - Professional, insight-driven tone
   - Zyada emoji nahi, 1-2 hi kaafi hain
   - 3-5 hashtags (professional tags jaise #TechTrends #FutureOfWork)

LANGUAGE: Hinglish mein likho (Hindi + English mix jaise normal log likhte
hain social media pe) — pure English ya pure Hindi/Devanagari mein mat likho.

STRICT FORMAT: Apna jawab EXACTLY neeche diye structure mein do, koi JSON ya
extra text nahi. Hashtags caption ke end mein hi likhna, same block ke andar.

===INSTAGRAM_CAPTION_START===
(caption + hashtags yahan)
===INSTAGRAM_CAPTION_END===

===YOUTUBE_CAPTION_START===
(caption + hashtags yahan)
===YOUTUBE_CAPTION_END===

===LINKEDIN_CAPTION_START===
(caption + hashtags yahan)
===LINKEDIN_CAPTION_END===
"""
    raw = call_nemotron(prompt, max_tokens=1500)
    return parse_delimited_captions(raw)


def process_captions_for_content(content_item: dict, niche: str = NICHE):
    """
    Ek content item (jo script_agent se aaya ho) leke uske liye captions banata hai.
    content_item mein 'trend_title' aur 'angle' honi chahiye.
    """
    title = content_item.get("trend_title", "")
    angle = content_item.get("angle", "")

    print(f"🏷️  Captions bana raha hoon: {title[:60]}...")
    captions = generate_captions(title, angle, niche)

    if not captions:
        print("   ⚠️ Captions generate nahi ho paye, skip kar raha hoon.\n")
        return {"instagram_caption": "", "youtube_caption": "", "linkedin_caption": ""}

    print("   ✅ Captions ready!\n")
    return captions


if __name__ == "__main__":
    # Test ke liye sample content
    sample = {
        "trend_title": "Top Technology Trends That Will Shape 2026",
        "angle": "AI-powered personalized learning pathways will replace one-size-fits-all curricula",
    }
    result = process_captions_for_content(sample)
    print("\n--- INSTAGRAM ---")
    print(result["instagram_caption"])
    print("\n--- YOUTUBE ---")
    print(result["youtube_caption"])
    print("\n--- LINKEDIN ---")
    print(result["linkedin_caption"])
