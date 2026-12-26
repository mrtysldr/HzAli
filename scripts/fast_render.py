#!/usr/bin/env python3
"""
Hızlı FFmpeg + Pillow 1080p Render Motoru (Remotion tasarımını ~1-2 dakikada render alır).
Kullanım:
  python3 scripts/fast_render.py --chapter 1
  python3 scripts/fast_render.py            # tüm bölümler
"""

import argparse
import json
import subprocess
import sys
import textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = ROOT / "src" / "data" / "manifest.json"
PUBLIC_DIR = ROOT / "public"
OUT_DIR = ROOT / "out"
TMP_DIR = ROOT / ".render_tmp"

FONT_SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
FONT_SERIF_ITALIC = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
FONT_SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

GOLD = (212, 175, 55, 255)
CREAM = (248, 241, 229, 255)


def load_font(path: str, size: int) -> ImageFont.FreeTypeFont:
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()


def draw_centered_text(draw: ImageDraw.ImageDraw, text: str, y: int, font: ImageFont.FreeTypeFont, fill, width: int = 1920, max_chars: int = 44, line_spacing: int = 12) -> int:
    lines = []
    for para in text.split("\n"):
        lines.extend(textwrap.wrap(para, width=max_chars) or [""])
    curr_y = y
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        draw.text(((width - tw) // 2, curr_y), line, font=font, fill=fill)
        curr_y += th + line_spacing
    return curr_y


def make_intro_png(chapter: dict, out_png: Path, watermark: str):
    img = Image.new("RGBA", (1920, 1080), (12, 9, 6, 255))
    draw = ImageDraw.Draw(img)

    # Subtle radial-like vignette border
    draw.rectangle([280, 220, 1640, 860], fill=(14, 10, 7, 235), outline=(212, 175, 55, 110), width=2)

    f_top = load_font(FONT_SERIF_BOLD, 24)
    f_sub = load_font(FONT_SANS, 22)
    f_title = load_font(FONT_SERIF_BOLD, 56)
    f_desc = load_font(FONT_SANS, 25)
    f_wm = load_font(FONT_SERIF_BOLD, 22)

    y = draw_centered_text(draw, "ZİYA ŞAKİR • HAZRETİ ALİ: HAYATI, ÖĞÜTLERİ, CENKLERİ", 275, f_top, GOLD, max_chars=70)
    y = draw_centered_text(draw, f"DİZİ SERİSİ • {chapter['chapterNumber']} / 8. BÖLÜM • {chapter['part']}", y + 14, f_sub, (255, 255, 255, 190), max_chars=70)
    y = draw_centered_text(draw, chapter["title"], y + 28, f_title, CREAM, max_chars=34, line_spacing=14)
    draw.line([(860, y + 18), (1060, y + 18)], fill=GOLD, width=2)
    draw_centered_text(draw, chapter["subtitle"], y + 42, f_desc, (248, 241, 229, 210), max_chars=65)

    if watermark:
        wb = draw.textbbox((0, 0), watermark, font=f_wm)
        draw.text((1920 - 54 - (wb[2] - wb[0]), 38), watermark, font=f_wm, fill=(248, 241, 229, 72))

    img.convert("RGB").save(out_png)


def make_outro_png(chapter: dict, out_png: Path, watermark: str):
    img = Image.new("RGBA", (1920, 1080), (10, 7, 5, 255))
    draw = ImageDraw.Draw(img)
    draw.rectangle([340, 290, 1580, 790], fill=(14, 10, 7, 235), outline=(212, 175, 55, 100), width=2)

    f_top = load_font(FONT_SERIF_BOLD, 24)
    f_title = load_font(FONT_SERIF_BOLD, 48)
    f_sub = load_font(FONT_SANS, 22)
    f_wm = load_font(FONT_SERIF_BOLD, 22)

    header = "DİZİ FİNALİ" if chapter["chapterNumber"] == 8 else "GELECEK BÖLÜMDE"
    y = draw_centered_text(draw, header, 360, f_top, GOLD, max_chars=60)
    y = draw_centered_text(draw, chapter.get("nextEpisodeTitle") or "Ziya Şakir — Hazreti Ali", y + 26, f_title, CREAM, max_chars=38)
    draw_centered_text(draw, f"Hazreti Ali: Hayatı, Öğütleri, Cenkleri • {chapter['chapterNumber']}. Bölüm Sonu", y + 28, f_sub, (248, 241, 229, 185), max_chars=70)

    if watermark:
        wb = draw.textbbox((0, 0), watermark, font=f_wm)
        draw.text((1920 - 54 - (wb[2] - wb[0]), 38), watermark, font=f_wm, fill=(248, 241, 229, 72))

    img.convert("RGB").save(out_png)


def make_scene_overlay_png(chapter: dict, scene: dict, out_png: Path, watermark: str):
    img = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Top & bottom subtle cinema vignette
    for i in range(180):
        alpha = int(155 * (1 - i / 180))
        draw.line([(0, i), (1920, i)], fill=(6, 5, 4, alpha))
    for i in range(260):
        alpha = int(200 * (i / 260))
        draw.line([(0, 1080 - 260 + i), (1920, 1080 - 260 + i)], fill=(6, 5, 4, alpha))

    f_part = load_font(FONT_SANS_BOLD, 16)
    f_stitle = load_font(FONT_SERIF_BOLD, 30)
    f_quote = load_font(FONT_SERIF_ITALIC, 26)
    f_qsrc = load_font(FONT_SANS, 16)
    f_wm = load_font(FONT_SERIF_BOLD, 22)

    # Top-left header box
    part_txt = f"{chapter['chapterNumber']}. BÖLÜM • {scene['subtitleYear']}"
    b1 = draw.textbbox((0, 0), part_txt, font=f_part)
    b2 = draw.textbbox((0, 0), scene["title"], font=f_stitle)
    box_w = max(b1[2] - b1[0], b2[2] - b2[0]) + 44
    draw.rounded_rectangle([54, 38, 54 + box_w, 126], radius=8, fill=(12, 9, 6, 185), outline=(212, 175, 55, 110), width=1)
    draw.text((74, 50), part_txt, font=f_part, fill=GOLD)
    draw.text((74, 74), scene["title"], font=f_stitle, fill=CREAM)

    # Quote box
    q_lines = textwrap.wrap(scene["quote"], width=42)
    q_h = len(q_lines) * 34 + 62
    draw.rectangle([54, 152, 700, 152 + q_h], fill=(12, 9, 6, 175))
    draw.rectangle([54, 152, 58, 152 + q_h], fill=GOLD)
    qy = 168
    for ql in q_lines:
        draw.text((76, qy), ql, font=f_quote, fill=(245, 235, 214, 255))
        qy += 34
    draw.text((76, qy + 6), f"— {scene['quoteSource']}", font=f_qsrc, fill=GOLD)

    # Continuous ghost watermark top-right
    if watermark:
        wb = draw.textbbox((0, 0), watermark, font=f_wm)
        draw.text((1920 - 54 - (wb[2] - wb[0]), 38), watermark, font=f_wm, fill=(248, 241, 229, 72))

    img.save(out_png)


def fmt_ass_time(sec: float) -> str:
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = sec % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def make_scene_ass(subtitles: list[dict], out_ass: Path):
    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,DejaVu Sans,34,&H00FFFFFF,&H000000FF,&H00040608,&HD0040608,1,0,0,0,100,100,0,0,4,12,0,2,120,120,56,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = []
    for cue in subtitles:
        txt = cue["text"].replace("\n", "\\N")
        events.append(f"Dialogue: 0,{fmt_ass_time(cue['start'])},{fmt_ass_time(cue['end'])},Default,,0,0,0,,{{\\fad(240,240)}}{txt}")
    out_ass.write_text(header + "\n".join(events) + "\n", encoding="utf-8")


def render_chapter(chapter: dict, manifest: dict):
    cid = chapter["id"]
    work = TMP_DIR / cid
    work.mkdir(parents=True, exist_ok=True)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    watermark = manifest.get("watermarkText", "Antigravity&M.Y&E.A.")
    bg_music = PUBLIC_DIR / manifest["bgMusicFile"]
    available = manifest.get("availableVideos", {})

    concat_list = []

    # 1. Intro (5s silent)
    intro_png = work / "intro.png"
    intro_mp4 = work / "00_intro.mp4"
    make_intro_png(chapter, intro_png, watermark)
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-loop", "1", "-t", "5", "-i", str(intro_png),
            "-f", "lavfi", "-t", "5", "-i", "anullsrc=r=44100:cl=stereo",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-r", "30",
            "-c:a", "aac", "-b:a", "192k", "-shortest", str(intro_mp4),
        ],
        check=True,
    )
    concat_list.append(intro_mp4)

    # 2. Each scene
    for idx, sc in enumerate(chapter["scenes"], start=1):
        sid = sc["id"]
        dur = sc["durationSec"]
        scene_out = work / f"{idx:02d}_{sid}.mp4"
        if scene_out.exists() and scene_out.stat().st_size > 100_000:
            probe = subprocess.run(
                ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(scene_out)],
                capture_output=True, text=True
            )
            if probe.returncode == 0 and probe.stdout.strip():
                concat_list.append(scene_out)
                print(f"  [SKIP] Scene {idx}/{len(chapter['scenes'])}: {sid} (already rendered)")
                continue

        candidates = sc.get("videoFiles") or [sc["videoFile"]]
        clips = [PUBLIC_DIR / c for c in candidates if available.get(c) and (PUBLIC_DIR / c).exists()]
        if not clips and available.get(sc["videoFile"]) and (PUBLIC_DIR / sc["videoFile"]).exists():
            clips = [PUBLIC_DIR / sc["videoFile"]]

        overlay_png = work / f"{sid}_overlay.png"
        ass_file = work / f"{sid}.ass"
        make_scene_overlay_png(chapter, sc, overlay_png, watermark)
        make_scene_ass(sc["subtitles"], ass_file)

        # Build scene video background (either concatenated clips or dark fallback)
        raw_bg = work / f"{sid}_bg.mp4"
        if clips:
            clip_dur = dur / len(clips)
            part_mp4s = []
            for c_idx, c_path in enumerate(clips):
                part_out = work / f"{sid}_part{c_idx}.mp4"
                # Slow down to 0.85x, loop if needed, scale/crop to 1920x1080
                subprocess.run(
                    [
                        "ffmpeg", "-y", "-v", "error",
                        "-stream_loop", "-1", "-i", str(c_path),
                        "-t", f"{clip_dur:.3f}",
                        "-vf", "setpts=PTS/0.85,scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps=30",
                        "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
                        str(part_out),
                    ],
                    check=True,
                )
                part_mp4s.append(part_out)
            if len(part_mp4s) == 1:
                raw_bg = part_mp4s[0]
            else:
                clist = work / f"{sid}_parts.txt"
                clist.write_text("\n".join(f"file '{p}'" for p in part_mp4s), encoding="utf-8")
                subprocess.run(
                    ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(clist), "-c", "copy", str(raw_bg)],
                    check=True,
                )
        else:
            subprocess.run(
                [
                    "ffmpeg", "-y", "-v", "error",
                    "-f", "lavfi", "-t", f"{dur:.3f}", "-i", "color=c=#120d08:s=1920x1080:r=30",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-pix_fmt", "yuv420p",
                    str(raw_bg),
                ],
                check=True,
            )

        # Composite overlay + subtitles + delayed narration audio
        scene_out = work / f"{idx:02d}_{sid}.mp4"
        audio_path = PUBLIC_DIR / sc["audioFile"]
        delay_ms = int(round(sc["leadPad"] * 1000))
        ass_escaped = str(ass_file).replace(":", "\\:")

        fade_out_bg = max(0.5, dur - 0.5)
        fade_out_ov = max(0.5, dur - 0.6)
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-i", str(raw_bg),
                "-loop", "1", "-t", f"{dur:.3f}", "-i", str(overlay_png),
                "-i", str(audio_path),
                "-filter_complex",
                f"[0:v]fade=t=in:st=0:d=0.45,fade=t=out:st={fade_out_bg:.3f}:d=0.45[bg];"
                f"[1:v]format=rgba,fade=t=in:st=0:d=0.75:alpha=1,fade=t=out:st={fade_out_ov:.3f}:d=0.6:alpha=1[ov];"
                f"[bg][ov]overlay=0:0:shortest=1,ass='{ass_escaped}'[v];"
                f"[2:a]adelay={delay_ms}|{delay_ms},apad=whole_dur={dur:.3f}[a]",
                "-map", "[v]", "-map", "[a]",
                "-t", f"{dur:.3f}",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-r", "30",
                "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2",
                str(scene_out),
            ],
            check=True,
        )
        concat_list.append(scene_out)
        print(f"  [OK] Scene {idx}/{len(chapter['scenes'])}: {sid} ({dur:.2f}s)")

    # 3. Outro (5s silent)
    outro_png = work / "outro.png"
    outro_mp4 = work / "99_outro.mp4"
    make_outro_png(chapter, outro_png, watermark)
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-loop", "1", "-t", "5", "-i", str(outro_png),
            "-f", "lavfi", "-t", "5", "-i", "anullsrc=r=44100:cl=stereo",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-r", "30",
            "-c:a", "aac", "-b:a", "192k", "-shortest", str(outro_mp4),
        ],
        check=True,
    )
    concat_list.append(outro_mp4)

    # 4. Concatenate all segments and mix ambient music bed
    merged_mp4 = work / "merged_no_music.mp4"
    flist = work / "concat.txt"
    flist.write_text("\n".join(f"file '{p}'" for p in concat_list), encoding="utf-8")
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(flist), "-c", "copy", str(merged_mp4)],
        check=True,
    )

    final_out = OUT_DIR / f"{cid}.mp4"
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-i", str(merged_mp4),
            "-stream_loop", "-1", "-i", str(bg_music),
            "-filter_complex", "[1:a]volume=0.18[bg];[0:a][bg]amix=inputs=2:duration=first:dropout_transition=2[aout]",
            "-map", "0:v", "-map", "[aout]",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
            str(final_out),
        ],
        check=True,
    )
    print(f"\n>>> TAMAMLANDI: {final_out} ({final_out.stat().st_size / (1024*1024):.1f} MB)")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--chapter", type=int, default=0)
    args = parser.parse_args()

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    for ch in manifest["chapters"]:
        if args.chapter and ch["chapterNumber"] != args.chapter:
            continue
        print(f"\n=== Fast Render: Bölüm {ch['chapterNumber']} ({ch['id']}) ===")
        render_chapter(ch, manifest)


if __name__ == "__main__":
    main()
