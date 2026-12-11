#!/usr/bin/env python3
"""
Ziya Şakir - Hazreti Ali: Hayatı, Öğütleri, Cenkleri
Her bölüm ve sahne için:
1. edge-tts ile Türkçe dış ses (.mp3) ve kelime/cümle bazlı senkronize altyazı üretir.
2. Atmosferik arka plan müziği (ambient_bed.wav) sentezler.
3. src/data/manifest.json dosyasını kesin süre ve kare (frame) hesaplarıyla oluşturur.
"""

import asyncio
import json
import math
import struct
import subprocess
import wave
from pathlib import Path
import edge_tts

from chapters_data import CHAPTERS

ROOT = Path(__file__).resolve().parent.parent
PUBLIC_DIR = ROOT / "public"
AUDIO_DIR = PUBLIC_DIR / "audio"
VIDEOS_DIR = PUBLIC_DIR / "videos"
DATA_DIR = ROOT / "src" / "data"

VOICE = "tr-TR-AhmetNeural"
RATE = "-4%"
PITCH = "-2Hz"
FPS = 30
WIDTH = 1920
HEIGHT = 1080


def get_audio_duration(path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        text=True,
    ).strip()
    return float(out)


def build_subtitle_cues(word_boundaries: list[dict], lead_pad: float, max_words: int = 8) -> list[dict]:
    if not word_boundaries:
        return []
    cues = []
    chunk = []
    for wb in word_boundaries:
        chunk.append(wb)
        text_so_far = " ".join(w["text"] for w in chunk)
        ends_sentence = wb["text"].endswith((".", "!", "?", ":", ";"))
        if len(chunk) >= max_words or (ends_sentence and len(chunk) >= 3) or len(text_so_far) > 64:
            cues.append({
                "start": round(lead_pad + chunk[0]["offset"], 3),
                "end": round(lead_pad + chunk[-1]["offset"] + chunk[-1]["duration"] + 0.15, 3),
                "text": text_so_far,
            })
            chunk = []
    if chunk:
        cues.append({
            "start": round(lead_pad + chunk[0]["offset"], 3),
            "end": round(lead_pad + chunk[-1]["offset"] + chunk[-1]["duration"] + 0.25, 3),
            "text": " ".join(w["text"] for w in chunk),
        })
    return cues


async def generate_tts_for_scene(scene: dict) -> tuple[Path, list[dict]]:
    audio_path = AUDIO_DIR / f"{scene['id']}.mp3"
    communicate = edge_tts.Communicate(
        scene["narration"],
        VOICE,
        rate=RATE,
        pitch=PITCH,
        boundary="WordBoundary",
    )
    word_boundaries = []
    with open(audio_path, "wb") as f:
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                offset_sec = chunk["offset"] / 10_000_000.0
                dur_sec = chunk["duration"] / 10_000_000.0
                word_boundaries.append({
                    "text": chunk["text"],
                    "offset": offset_sec,
                    "duration": dur_sec,
                })
    cues = build_subtitle_cues(word_boundaries, scene["leadPad"])
    return audio_path, cues


def synthesize_ambient_bed(out_path: Path, duration_sec: float = 120.0, sample_rate: int = 22050):
    """Düşük frekanslı, sıcak ve huzurlu ney/tanbur benzeri armonik arka plan."""
    if out_path.exists():
        return
    n_samples = int(duration_sec * sample_rate)
    freqs = [110.0, 164.81, 220.0, 329.63]
    amps = [0.22, 0.14, 0.10, 0.05]
    with wave.open(str(out_path), "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        frames = bytearray()
        for i in range(n_samples):
            t = i / sample_rate
            env = 0.75 + 0.25 * math.sin(2 * math.pi * 0.08 * t)
            fade = 1.0
            if t < 2.0:
                fade = t / 2.0
            elif t > duration_sec - 2.0:
                fade = (duration_sec - t) / 2.0
            val = 0.0
            for f, a in zip(freqs, amps):
                val += a * math.sin(2 * math.pi * f * t + 0.3 * math.sin(2 * math.pi * 0.15 * t))
            sample = int(max(-1.0, min(1.0, val * env * fade * 0.35)) * 32767)
            frames.extend(struct.pack("<h", sample))
        wf.writeframes(frames)


async def main():
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    VIDEOS_DIR.mkdir(parents=True, exist_ok=True)
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    bg_music = AUDIO_DIR / "ambient_bed.wav"
    synthesize_ambient_bed(bg_music, duration_sec=120.0)

    manifest_chapters = []
    for ch in CHAPTERS:
        print(f"Processing {ch['id']}: {ch['title']}...")
        scenes_out = []
        total_sec = 0.0
        for sc in ch["scenes"]:
            audio_path, cues = await generate_tts_for_scene(sc)
            audio_dur = get_audio_duration(audio_path)
            scene_dur = round(sc["leadPad"] + audio_dur + sc["tailPad"], 3)
            total_sec += scene_dur
            scenes_out.append({
                "id": sc["id"],
                "title": sc["title"],
                "subtitleYear": sc["subtitleYear"],
                "quote": sc["quote"],
                "quoteSource": sc["quoteSource"],
                "narration": sc["narration"],
                "videoPrompt": sc["videoPrompt"],
                "videoFile": f"videos/{sc['id']}.mp4",
                "videoFiles": [
                    f"videos/{sc['id']}_a.mp4",
                    f"videos/{sc['id']}_b.mp4",
                    f"videos/{sc['id']}_c.mp4",
                ],
                "audioFile": f"audio/{sc['id']}.mp3",
                "durationSec": scene_dur,
                "leadPad": sc["leadPad"],
                "tailPad": sc["tailPad"],
                "subtitles": cues,
            })
            print(f"  - {sc['id']}: audio={audio_dur:.2f}s -> scene={scene_dur:.2f}s")

        # 5.0s series intro + 5.0s next-episode outro
        intro_sec = 5.0
        outro_sec = 5.0
        total_chapter_sec = round(intro_sec + total_sec + outro_sec, 3)
        total_frames = math.ceil(total_chapter_sec * FPS)

        manifest_chapters.append({
            "id": ch["id"],
            "chapterNumber": ch["chapterNumber"],
            "part": ch["part"],
            "title": ch["title"],
            "subtitle": ch["subtitle"],
            "description": ch["description"],
            "nextEpisodeTitle": ch.get("nextEpisodeTitle", ""),
            "totalDurationSec": total_chapter_sec,
            "totalFrames": total_frames,
            "scenes": scenes_out,
        })

    available_videos = {
        f"videos/{p.name}": True
        for p in sorted(VIDEOS_DIR.glob("*.mp4"))
    }

    manifest = {
        "bookTitle": "Hazreti Ali: Hayatı, Öğütleri, Cenkleri",
        "author": "Ziya Şakir",
        "fps": FPS,
        "width": WIDTH,
        "height": HEIGHT,
        "bgMusicFile": "audio/ambient_bed.wav",
        "watermarkText": "Antigravity&M.Y&E.A.",
        "availableVideos": available_videos,
        "chapters": manifest_chapters,
    }

    manifest_path = DATA_DIR / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nManifest written to {manifest_path} ({len(manifest_chapters)} chapters).")


if __name__ == "__main__":
    asyncio.run(main())
