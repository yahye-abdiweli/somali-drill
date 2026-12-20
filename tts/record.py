"""Record every Somali line with both Microsoft neural Somali voices, Muuse (male) and Ubax (female). Runs on GitHub Actions."""
import asyncio, hashlib, json, os
import edge_tts

VOICES = {"muuse": "so-SO-MuuseNeural", "ubax": "so-SO-UbaxNeural"}
lines = json.load(open("tts/lines.json"))
manifest = {}

async def one(text, voice, path):
    for attempt in range(4):
        try:
            await edge_tts.Communicate(text, voice, rate="-8%").save(path)
            if os.path.getsize(path) > 0:
                return
        except Exception as e:
            print("retry", voice, text, e)
        await asyncio.sleep(3 + attempt * 3)

async def main():
    for v in VOICES:
        os.makedirs(os.path.join("audio", v), exist_ok=True)
    for ln in lines:
        name = hashlib.sha1(ln["text"].encode()).hexdigest()[:12] + ".mp3"
        for v, voice in VOICES.items():
            path = os.path.join("audio", v, name)
            if not os.path.exists(path) or os.path.getsize(path) == 0:
                await one(ln["text"], voice, path)
        manifest[ln["key"]] = name
    json.dump(manifest, open("audio/manifest.json", "w"), ensure_ascii=False, indent=0)
    print(len(manifest), "lines recorded in", len(VOICES), "voices")

asyncio.run(main())
