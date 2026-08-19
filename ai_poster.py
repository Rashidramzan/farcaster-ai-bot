import os
import sys
import random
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

TOPICS = [
    "Web3 and the future of decentralized social networks like Farcaster",
    "Practical AI, coding and automation tips for developers and builders",
    "Software engineering wisdom, clean architecture, and developer productivity",
    "Open source culture, decentralized protocols, and digital ownership",
    "Future of autonomous AI agents and smart developer workflows",
    "Insightful thoughts about consistency, shipping fast, and building in public"
]

def generate_ai_post():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("[-] Error: GEMINI_API_KEY missing in .env file.", flush=True)
        return None

    client = genai.Client(api_key=api_key)
    
    topic = random.choice(TOPICS)
    prompt = f"""
Write a single, original, engaging, high-signal post (cast) for Farcaster on the topic: '{topic}'.

Rules:
1. Maximum 240 characters.
2. Direct, thoughtful, and natural tone (authentic builder vibe, not marketing spam).
3. Include 1-2 relevant emojis naturally.
4. Do NOT include hashtags (#).
5. Do NOT include surrounding quotation marks or intro text like 'Here is your cast:'.
6. Output ONLY the raw post content.
"""
    
    print(f"[*] Asking Gemini AI to generate post on: '{topic}'...", flush=True)
    
    # Try gemini-3.6-flash or fallback
    for model_name in ["gemini-3.6-flash", "gemini-flash-latest", "gemini-2.5-flash"]:
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=prompt
            )
            if response and response.text:
                cast_text = response.text.strip().strip('"\'')
                print(f"[+] AI Generated Cast ({model_name}):\n\"{cast_text}\"\n", flush=True)
                return cast_text
        except Exception as e:
            print(f"[-] Model {model_name} attempt failed: {e}", flush=True)
            continue
            
    return None

def run_ai_auto_post():
    cast_text = generate_ai_post()
    if cast_text:
        return post_cast(cast_text)
    else:
        print("[-] Could not generate content from Gemini AI.", flush=True)
        return False

if __name__ == "__main__":
    run_ai_auto_post()
