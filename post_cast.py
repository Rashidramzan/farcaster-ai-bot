import os
import sys
import requests
from dotenv import load_dotenv

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

load_dotenv(override=True)

def post_cast(text):
    api_key = os.getenv("NEYNAR_API_KEY")
    signer = os.getenv("SIGNER_UUID")

    if not api_key:
        print("[-] Error: NEYNAR_API_KEY is missing in .env file.", flush=True)
        return False
    if not signer or signer == "your_signer_uuid_here":
        print("[-] Error: SIGNER_UUID is missing in .env file.", flush=True)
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

    print(f"[*] Posting cast: '{text}'...", flush=True)
    response = requests.post(url, json=payload, headers=headers)
    
    if response.status_code in (200, 201):
        res_data = response.json()
        cast_hash = res_data.get("cast", {}).get("hash", "N/A")
        print(f"[+] Cast successfully posted! Hash: {cast_hash}", flush=True)
        print(f"[+] Live Link: https://warpcast.com/rashidramzan/{cast_hash[:10]}", flush=True)
        return True
    else:
        print(f"[-] Failed to post cast. Status code: {response.status_code}", flush=True)
        print("Response:", response.text, flush=True)
        return False

if __name__ == "__main__":
    if len(sys.argv) > 1:
        message = " ".join(sys.argv[1:])
    else:
        message = "Hello from my Python automation script on Farcaster! 🚀"
    post_cast(message)
