#!/usr/bin/env python3
"""Render Flight 808's spoken lines with ElevenLabs.

Reads voice/lines.json and voice/voices.json, writes voice/<speaker>/<id>.mp3 and voice/manifest.json.
Clips that already exist are skipped, so it is safe to stop and run again.

  set ELEVENLABS_API_KEY first, then from the repo folder:
    python tools/render_voices.py --dry-run            count clips and characters, call nothing
    python tools/render_voices.py --who rook --limit 5 a small trial
    python tools/render_voices.py --fixed-only         the written lines, not the row/name variations
    python tools/render_voices.py                      everything
    python tools/render_voices.py --prune              also delete clips whose line no longer exists
"""
import argparse, json, os, sys, time, urllib.request, urllib.error

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VOICE = os.path.join(ROOT, "voice")

def write_manifest(lines):
    ids = [l["id"] for l in lines if os.path.exists(os.path.join(VOICE, l["who"], l["id"] + ".mp3"))]
    with open(os.path.join(VOICE, "manifest.json"), "w") as f:
        json.dump({"ids": ids}, f)
    return len(ids)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--who", help="comma-separated speakers: me,rook,dana,tiny,perrin,marisol")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--fixed-only", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--prune", action="store_true")
    a = ap.parse_args()

    lines = json.load(open(os.path.join(VOICE, "lines.json"), encoding="utf-8"))
    cfg = json.load(open(os.path.join(VOICE, "voices.json"), encoding="utf-8"))
    todo = [l for l in lines if not os.path.exists(os.path.join(VOICE, l["who"], l["id"] + ".mp3"))]
    if a.who:
        keep = set(a.who.split(","))
        todo = [l for l in todo if l["who"] in keep]
    if a.fixed_only:
        todo = [l for l in todo if l["kind"] != "slot"]
    if a.limit:
        todo = todo[: a.limit]
    chars = sum(len(l["text"]) for l in todo)
    print(f"{len(todo)} clips to render, {chars} characters ({len(lines)} lines in total).")

    if a.prune:
        valid = {(l["who"], l["id"] + ".mp3") for l in lines}
        for who in cfg["voices"]:
            d = os.path.join(VOICE, who)
            for fn in os.listdir(d) if os.path.isdir(d) else []:
                if fn.endswith(".mp3") and (who, fn) not in valid:
                    os.remove(os.path.join(d, fn)); print("pruned", who, fn)

    if a.dry_run:
        print("manifest lists", write_manifest(lines), "existing clips."); return

    key = os.environ.get("ELEVENLABS_API_KEY")
    if not key:
        sys.exit("Set the ELEVENLABS_API_KEY environment variable first.")
    done = 0
    try:
        for l in todo:
            vid = cfg["voices"].get(l["who"], "")
            if not vid or vid.startswith("PASTE_"):
                sys.exit(f"voice/voices.json has no voice id for '{l['who']}'.")
            url = f"https://api.elevenlabs.io/v1/text-to-speech/{vid}?output_format={cfg.get('output_format','mp3_44100_128')}"
            payload = {"text": l["text"], "model_id": cfg.get("model_id", "eleven_multilingual_v2")}
            if l.get("speed"):
                payload["voice_settings"] = {"speed": l["speed"]}
            body = json.dumps(payload).encode()
            for attempt in range(6):
                req = urllib.request.Request(url, data=body, method="POST",
                    headers={"xi-api-key": key, "Content-Type": "application/json", "Accept": "audio/mpeg"})
                try:
                    audio = urllib.request.urlopen(req, timeout=120).read(); break
                except urllib.error.HTTPError as e:
                    msg = e.read().decode(errors="replace")[:300]
                    if e.code in (429, 500, 502, 503) and attempt < 5:
                        time.sleep(3 * (attempt + 1)); continue
                    sys.exit(f"ElevenLabs refused '{l['text'][:40]}': HTTP {e.code} {msg}")
                except urllib.error.URLError as e:
                    if attempt < 5:
                        time.sleep(3 * (attempt + 1)); continue
                    sys.exit(f"Network error: {e}")
            os.makedirs(os.path.join(VOICE, l["who"]), exist_ok=True)
            with open(os.path.join(VOICE, l["who"], l["id"] + ".mp3"), "wb") as f:
                f.write(audio)
            done += 1
            if done % 25 == 0:
                print(f"  {done}/{len(todo)}")
    finally:
        print(f"rendered {done} clips; manifest now lists {write_manifest(lines)}.")

if __name__ == "__main__":
    main()
