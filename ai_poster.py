import os
import sys
import time
import random
import re
import urllib.parse
from datetime import datetime, timezone
import requests
from dotenv import load_dotenv
from google import genai
from post_cast import post_cast

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

load_dotenv(override=True)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
NEYNAR_API_KEY = os.getenv("NEYNAR_API_KEY")
FARCASTER_FID = os.getenv("FARCASTER_FID", "526264")

TOPICS = [
    "Web3 builder thoughts and the future of open protocols",
    "Developer lifestyle, learning to code, and daily programming insights",
    "Clean code philosophy, problem solving, and building products",
    "Decentralized identity, digital ownership, and crypto tech",
    "AI automation and how smart agents improve developer productivity",
    "Consistency, shipping projects fast, and learning from mistakes"
]

def sanitize_human_text(text):
    """
    Cleans up any robotic symbols, double dashes, underscores, hashtags, or markdown.
    Ensures 100% clean human style.
    """
    # Remove surrounding quotes
    text = text.strip().strip('"\'`')
    
    # Replace em-dashes and double dashes with simple comma or space
    text = text.replace("—", ", ").replace("--", ", ")
    
    # Remove markdown bold/italic/headers/underscores
    text = re.sub(r'[*_#]', '', text)
    
    # Remove any hashtags like #web3 #crypto
    text = re.sub(r'#\w+', '', text)
    
    # Fix multiple spaces
    text = re.sub(r'\s+', ' ', text).strip()
    
    return text

def should_post_now(force=False):
    """
    Checks if 3 to 6 random hours have passed since the last post.
    Protects the account from bot detection by keeping posting natural.
    """
    if force:
        print("[*] Force flag enabled: Skipping time check.", flush=True)
        return True

    if not NEYNAR_API_KEY or not FARCASTER_FID:
        return True

    headers = {"x-api-key": NEYNAR_API_KEY}
    url = f"https://api.neynar.com/v2/farcaster/feed/user/casts?fid={FARCASTER_FID}&limit=1"

    try:
        res = requests.get(url, headers=headers, timeout=20)
        if res.status_code == 200:
            casts = res.json().get("casts", [])
            if casts:
                last_cast_time_str = casts[0].get("timestamp")
                # Format: 2026-08-20T06:20:33.000Z
                last_dt = datetime.fromisoformat(last_cast_time_str.replace("Z", "+00:00"))
                now_dt = datetime.now(timezone.utc)
                hours_passed = (now_dt - last_dt).total_seconds() / 3600.0

                # Pick a random threshold between 3.0 and 6.0 hours
                random_threshold = round(random.uniform(3.0, 5.8), 2)

                print(f"[*] Last cast was {hours_passed:.2f} hours ago.", flush=True)
                print(f"[*] Random target interval for this run: {random_threshold:.2f} hours.", flush=True)

                if hours_passed < random_threshold:
                    print(f"[⏳] Target interval not reached yet ({hours_passed:.2f}h < {random_threshold:.2f}h). Skipping to maintain organic timing.", flush=True)
                    return False
                else:
                    print(f"[+] Time window reached! ({hours_passed:.2f}h >= {random_threshold:.2f}h). Proceeding with post.", flush=True)
                    return True
    except Exception as e:
        print(f"[-] Time check notice: {e}. Proceeding with post.", flush=True)

    return True

def generate_ai_content():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("[-] Error: GEMINI_API_KEY missing.", flush=True)
        return None, None

    client = genai.Client(api_key=api_key)
    topic = random.choice(TOPICS)

    prompt = f"""
Write a short, engaging, 100% human-style post for Farcaster on the topic: '{topic}'.

STRICT RULES:
1. Write like an authentic builder / developer sharing a quick personal insight.
2. Absolutely NO double dashes (--), NO em-dashes (—), NO underscores (__).
3. Absolutely NO bullet points, NO markdown bold/italics, NO headers.
4. Absolutely NO hashtags (#).
5. Absolutely NO quotation marks around the text.
6. Maximum 200 characters. Keep it crisp, sharp, and natural.
7. Include 1 natural emoji.

Also provide a short 3-5 word visual scene description for an AI image on a separate second line starting with 'IMAGE:'.
"""

    print(f"[*] Asking Gemini AI to generate human post on: '{topic}'...", flush=True)

    for model_name in ["gemini-3.6-flash", "gemini-flash-latest", "gemini-2.5-flash"]:
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=prompt
            )
            if response and response.text:
                raw_output = response.text.strip()
                lines = [l.strip() for l in raw_output.split('\n') if l.strip()]
                
                post_text = ""
                image_prompt = "futuristic developer workspace neon aesthetic digital art"

                for line in lines:
                    if line.startswith("IMAGE:"):
                        image_prompt = line.replace("IMAGE:", "").strip()
                    elif not post_text:
                        post_text = line

                clean_post = sanitize_human_text(post_text)
                
                # Generate Pollinations AI image URL
                seed = random.randint(1000, 999999)
                safe_prompt = urllib.parse.quote(f"{image_prompt}, high quality 4k digital art, minimalist aesthetic")
                image_url = f"https://image.pollinations.ai/prompt/{safe_prompt}?width=1024&height=768&nologo=true&seed={seed}"

                print(f"[+] Human-style Cast:\n\"{clean_post}\"", flush=True)
                print(f"[+] AI Image Prompt: {image_prompt}", flush=True)
                print(f"[+] Image URL: {image_url}\n", flush=True)

                return clean_post, image_url
        except Exception as e:
            print(f"[-] Model {model_name} attempt failed: {e}", flush=True)

    return None, None

def run_ai_auto_poster(force=False):
    if not should_post_now(force=force):
        return True

    # Random small jitter delay (10-30 seconds) to avoid robot exact timestamps
    jitter = random.randint(5, 25)
    print(f"[*] Adding {jitter}s natural jitter...", flush=True)
    time.sleep(jitter)

    text, image_url = generate_ai_content()
    if text:
        return post_cast(text, image_url=image_url)
    return False

if __name__ == "__main__":
    force_run = "--force" in sys.argv or "-f" in sys.argv
    run_ai_auto_poster(force=force_run)
