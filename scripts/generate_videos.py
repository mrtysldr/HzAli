#!/usr/bin/env python3
"""
Gerçek insan niteliğinde, akıcı hareketli AI video kliplerini üretir.
Desteklenen sağlayıcılar:
  1) Google Gemini / Veo API (`GEMINI_API_KEY`): veo-3.1-generate-preview, veo-3.0-generate-001
  2) inference.sh (`belt` CLI): google/veo-3-1, klingai/video-v4, bytedance/seedance-2-5, alibaba/happyhorse-1-0-t2v

Kullanım:
  python3 scripts/generate_videos.py --provider gemini --model veo-3.1-generate-preview
  python3 scripts/generate_videos.py --provider belt --model google/veo-3-1
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from chapters_data import CHAPTERS

ROOT = Path(__file__).resolve().parent.parent
VIDEOS_DIR = ROOT / "public" / "videos"


def generate_with_gemini(prompt: str, out_file: Path, model: str, duration: int = 8) -> bool:
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("HATA: GEMINI_API_KEY ortam değişkeni tanımlı değil.", file=sys.stderr)
        return False

    try:
        from google import genai
        from google.genai import types
    except ImportError:
        print("HATA: google-genai paketi kurulu değil. 'pip install google-genai' çalıştırın.", file=sys.stderr)
        return False

    client = genai.Client(api_key=api_key)
    print(f"  Running: Gemini Veo ({model}) ...")
    try:
        operation = client.models.generate_videos(
            model=model,
            prompt=prompt,
            config=types.GenerateVideosConfig(
                aspect_ratio="16:9",
                duration_seconds=duration,
            ),
        )
        while not operation.done:
            time.sleep(10)
            operation = client.operations.get(operation)

        if not operation.response or not operation.response.generated_videos:
            print(f"  [ERROR] Video üretilemedi: {operation}")
            return False

        generated_video = operation.response.generated_videos[0]
        client.files.download(file=generated_video.video)
        generated_video.video.save(str(out_file))
        print(f"  [OK] Saved {out_file.name}")
        return True
    except Exception as e:
        print(f"  [ERROR] Gemini Veo hatası: {e}")
        return False


def generate_with_belt(prompt: str, out_file: Path, model: str, duration: int = 8) -> bool:
    payload = {"prompt": prompt}
    if "seedance" in model or "happyhorse" in model or "grok" in model:
        payload["duration"] = min(max(duration, 5), 15)
    if "seedance" in model:
        payload["generate_audio"] = False
    if "happyhorse" in model:
        payload["resolution"] = "1080P"

    cmd = ["belt", "app", "run", model, "--input", json.dumps(payload), "--json"]
    print(f"  Running: belt app run {model} ...")
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print(f"  [ERROR] belt failed: {res.stderr or res.stdout}")
        return False

    try:
        data = json.loads(res.stdout)
        video_url = (
            data.get("video")
            or data.get("output", {}).get("video")
            or data.get("url")
            or (data.get("videos")[0] if isinstance(data.get("videos"), list) and data.get("videos") else None)
        )
        if not video_url:
            print(f"  [WARN] Could not parse video URL from output: {res.stdout[:300]}")
            return False
        urllib.request.urlretrieve(video_url, out_file)
        print(f"  [OK] Saved {out_file.name}")
        return True
    except Exception as e:
        print(f"  [ERROR] Failed to download video: {e}")
        return False


def main():
    parser = argparse.ArgumentParser(description="Generate photorealistic live-action video clips for HzAli chapters.")
    parser.add_argument("--provider", choices=["gemini", "belt"], default="gemini")
    parser.add_argument(
        "--model",
        default=None,
        help="Model ID (gemini: veo-3.1-generate-preview | belt: google/veo-3-1, klingai/video-v4, bytedance/seedance-2-5)",
    )
    parser.add_argument("--chapter", type=int, default=0, help="Only generate for specific chapter number (0 = all)")
    parser.add_argument("--overwrite", action="store_true", help="Overwrite existing .mp4 files")
    args = parser.parse_args()

    model = args.model or ("veo-3.1-generate-preview" if args.provider == "gemini" else "google/veo-3-1")

    if args.provider == "belt" and not shutil.which("belt"):
        print(
            "HATA: 'belt' CLI bulunamadı. Kurmak için:\n"
            "  npx skills add belt-sh/cli\n"
            "  belt login\n"
            "Ardından bu betiği tekrar çalıştırın.",
            file=sys.stderr,
        )
        sys.exit(1)

    if args.provider == "gemini" and not os.environ.get("GEMINI_API_KEY"):
        print("HATA: GEMINI_API_KEY ortam değişkeni tanımlı değil.", file=sys.stderr)
        sys.exit(1)

    VIDEOS_DIR.mkdir(parents=True, exist_ok=True)
    generated = 0
    for ch in CHAPTERS:
        if args.chapter and ch["chapterNumber"] != args.chapter:
            continue
        print(f"\n=== Bölüm {ch['chapterNumber']}: {ch['title']} ===")
        for sc in ch["scenes"]:
            out_file = VIDEOS_DIR / f"{sc['id']}.mp4"
            if out_file.exists() and not args.overwrite:
                print(f"  [SKIP] {out_file.name} already exists")
                continue
            print(f"  Generating {out_file.name}: {sc['title']}")
            ok = (
                generate_with_gemini(sc["videoPrompt"], out_file, model)
                if args.provider == "gemini"
                else generate_with_belt(sc["videoPrompt"], out_file, model)
            )
            if ok:
                generated += 1

    print(f"\nTamamlandı. Üretilen yeni video klip sayısı: {generated}")


if __name__ == "__main__":
    main()
