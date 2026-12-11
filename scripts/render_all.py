#!/usr/bin/env python3
"""
Her önemli başlığı ayrı bir 1080p MP4 videosu olarak out/ klasörüne render alır.
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = ROOT / "src" / "data" / "manifest.json"
OUT_DIR = ROOT / "out"


def main():
    parser = argparse.ArgumentParser(description="Render all HzAli chapter videos with Remotion.")
    parser.add_argument("--chapter", type=int, default=0, help="Render only specific chapter number (0 = all)")
    args = parser.parse_args()

    if not MANIFEST_PATH.exists():
        print("HATA: src/data/manifest.json bulunamadı. Önce 'python3 scripts/generate_assets.py' çalıştırın.", file=sys.stderr)
        sys.exit(1)

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    for ch in manifest["chapters"]:
        if args.chapter and ch["chapterNumber"] != args.chapter:
            continue
        comp_id = ch["id"]
        out_file = OUT_DIR / f"{comp_id}.mp4"
        print(f"\n>>> Rendering {comp_id} -> {out_file} ({ch['totalDurationSec']}s)...")
        cmd = ["npx", "remotion", "render", "src/index.ts", comp_id, str(out_file)]
        subprocess.run(cmd, cwd=ROOT, check=True)

    print("\nTüm bölüm videoları başarıyla render edildi!")


if __name__ == "__main__":
    main()
