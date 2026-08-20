import os
import sys
import time
import requests
from dotenv import load_dotenv

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

load_dotenv(override=True)

def post_cast(text, image_url=None):
    api_key = os.getenv("NEYNAR_API_KEY")
    signer = os.getenv("SIGNER_UUID")

    if not api_key:
        print("[-] Error: NEYNAR_API_KEY is missing in .env / secrets.", flush=True)
        return False
    if not signer:
        print("[-] Error: SIGNER_UUID is missing in .env / secrets.", flush=True)
        return False

    url = "https://api.neynar.com/v2/farcaster/cast"
    headers = {
        "accept": "application/json",
        "x-api-key": api_key,
        "content-type": "application/json"
    }
    
    payload = {
        "signer_uuid": signer,
        "text": text
    }

    if image_url:
        payload["embeds"] = [{"url": image_url}]

    print(f"[*] Posting cast: '{text}'...", flush=True)
    if image_url:
        print(f"[*] Attached Image: {image_url}", flush=True)

    # Retry up to 3 times in case of network glitch
    for attempt in range(1, 4):
        try:
            response = requests.post(url, json=payload, headers=headers, timeout=30)
            if response.status_code in (200, 201):
                res_data = response.json()
                cast_hash = res_data.get("cast", {}).get("hash", "N/A")
                print(f"[+] Cast successfully posted! Hash: {cast_hash}", flush=True)
                print(f"[+] Live Link: https://warpcast.com/rashidramzan/{cast_hash[:10]}", flush=True)
                return True
            else:
                print(f"[-] Attempt {attempt} failed. Status: {response.status_code} - {response.text}", flush=True)
        except Exception as e:
            print(f"[-] Attempt {attempt} error: {e}", flush=True)
        
        if attempt < 3:
            time.sleep(5)

    return False

if __name__ == "__main__":
    if len(sys.argv) > 1:
        message = " ".join(sys.argv[1:])
    else:
        message = "Testing updated human-style post on Farcaster 🚀"
    post_cast(message)
