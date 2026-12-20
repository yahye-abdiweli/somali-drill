"""Record every Somali line with Microsoft's neural Somali voice (Muuse). Runs on GitHub Actions."""
import asyncio, hashlib, json, os
import edge_tts

VOICE = "so-SO-MuuseNeural"
lines = json.load(open("tts/lines.json"))
os.makedirs("audio", exist_ok=True)
manifest = {}

async def main():
    for ln in lines:
        name = hashlib.sha1(ln["text"].encode()).hexdigest()[:12] + ".mp3"
        path = os.path.join("audio", name)
        if not os.path.exists(path) or os.path.getsize(path) == 0:
            for attempt in range(3):
                try:
                    await edge_tts.Communicate(ln["text"], VOICE, rate="-8%").save(path)
                    break
                except Exception as e:
                    print("retry", ln["text"], e); await asyncio.sleep(3)
        manifest[ln["key"]] = name
    json.dump(manifest, open("audio/manifest.json", "w"), ensure_ascii=False, indent=0)
    print(len(manifest), "lines recorded")

asyncio.run(main())
