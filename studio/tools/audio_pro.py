#!/usr/bin/env python3
"""
audio_pro.py — premium narration (ElevenLabs) STUDENT ki APNI key se.
Key sirf studio/config.env mein:  ELEVENLABS_API_KEY=...   (kabhi commit/chat nahi)

  python3 studio/tools/audio_pro.py check
  python3 studio/tools/audio_pro.py say "One line of narration." out.mp3

Key na ho to story.py/commentary.py free edge-tts par gir jaate hain.
"""
import json, os, sys, urllib.request

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CFG = os.path.join(ROOT, "studio", "config.env")
DEFAULT_VOICE = "nPczCjzI2devNBz1zQrb"  # deep documentary style; config se override


def load_env():
    env = {}
    if os.path.exists(CFG):
        for ln in open(CFG):
            ln = ln.strip()
            if ln and not ln.startswith("#") and "=" in ln:
                k, v = ln.split("=", 1)
                env[k.strip()] = v.strip()
    env.setdefault("ELEVENLABS_API_KEY", os.environ.get("ELEVENLABS_API_KEY", ""))
    return env


def say(text, out):
    env = load_env()
    key = env.get("ELEVENLABS_API_KEY", "")
    if not key:
        print("❌ ELEVENLABS_API_KEY nahi (studio/config.env). Free voice use karo.")
        return 1
    voice = env.get("ELEVENLABS_VOICE_ID", DEFAULT_VOICE)
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice}"
    body = json.dumps({"text": text, "model_id": "eleven_multilingual_v2",
                       "voice_settings": {"stability": 0.4, "similarity_boost": 0.8}}).encode()
    req = urllib.request.Request(url, data=body, method="POST", headers={
        "xi-api-key": key, "Content-Type": "application/json", "Accept": "audio/mpeg"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            open(out, "wb").write(r.read())
        return 0 if os.path.exists(out) else 1
    except Exception as e:
        print("❌ ElevenLabs fail:", str(e)[:200])
        return 1


def check():
    env = load_env()
    if env.get("ELEVENLABS_API_KEY"):
        print("✅ ELEVENLABS_API_KEY config.env mein mili — premium voice available.")
    else:
        print("ℹ️  Key nahi. studio/config.env mein ELEVENLABS_API_KEY=... likho (elevenlabs.io).")
        print("   Us ke baghair free edge-tts chalegi.")


def main():
    if len(sys.argv) < 2:
        sys.exit("usage: audio_pro.py check | say <text> <out.mp3>")
    if sys.argv[1] == "check":
        check()
    elif sys.argv[1] == "say" and len(sys.argv) >= 4:
        sys.exit(say(sys.argv[2], sys.argv[3]))
    else:
        sys.exit("usage: audio_pro.py check | say <text> <out.mp3>")


if __name__ == "__main__":
    main()
