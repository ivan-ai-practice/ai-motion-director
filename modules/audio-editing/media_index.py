#!/usr/bin/env python3
"""
Compact Media Indexer (_index/) for AI Motion Director Studio.
Generates lightweight contact sheets (4x4 grids with timestamps) for videos,
a single labeled assets_sheet.jpg for photos/images, and a starter MEDIA_README.md.

Usage:
  python3 tools/media_index.py <media_dir> [--cols 4] [--rows 4] [--width 1920]
"""
import argparse
import json
import math
import shutil
import subprocess
import sys
from pathlib import Path

VIDEO_EXTS = {".mp4", ".mov", ".m4v", ".mkv", ".webm"}
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp"}


def run(cmd):
    return subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)


def probe_video(path: Path) -> dict:
    r = run([
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height,r_frame_rate:format=duration",
        "-of", "json", str(path),
    ])
    if r.returncode != 0:
        return {"width": 0, "height": 0, "fps": "?", "duration": 0.0}
    data = json.loads(r.stdout)
    st = (data.get("streams") or [{}])[0]
    dur = float((data.get("format") or {}).get("duration") or 0.0)
    fps_raw = st.get("r_frame_rate", "0/1")
    try:
        num, den = fps_raw.split("/")
        fps = f"{float(num) / float(den):.2f}".rstrip("0").rstrip(".")
    except Exception:
        fps = fps_raw
    return {
        "width": int(st.get("width") or 0),
        "height": int(st.get("height") or 0),
        "fps": fps,
        "duration": dur,
    }


def fmt_time(sec: float) -> str:
    sec = max(0, int(round(sec)))
    m, s = divmod(sec, 60)
    h, m = divmod(m, 60)
    return f"{h:02d}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def build_video_sheet(video: Path, out_jpg: Path, duration: float, cols: int, rows: int, width: int) -> bool:
    total = cols * rows
    if duration <= 0.2:
        return False
    tile_w = width // cols
    fps_sample = max(total / duration, 0.001)
    # Use ffmpeg fps + scale + tile (no drawtext dependency required)
    vf = (
        f"fps={fps_sample:.6f},"
        f"scale={tile_w}:-2:force_original_aspect_ratio=decrease,"
        f"pad={tile_w}:ceil(ih/2)*2:(ow-iw)/2:(oh-ih)/2:color=#171614,"
        f"tile={cols}x{rows}:padding=4:margin=4:color=#171614"
    )
    r = run([
        "ffmpeg", "-y", "-v", "error", "-i", str(video),
        "-frames:v", "1", "-vf", vf, "-q:v", "4", str(out_jpg),
    ])
    return r.returncode == 0 and out_jpg.exists()


def build_assets_sheet(images: list[Path], out_jpg: Path, cols: int = 4, width: int = 1920) -> bool:
    if not images:
        return False
    try:
        from PIL import Image, ImageDraw, ImageOps
    except ImportError:
        return False
    tile_w = width // cols
    tile_h = int(tile_w * 0.72)
    label_h = 34
    rows = math.ceil(len(images) / cols)
    canvas = Image.new("RGB", (cols * tile_w, rows * (tile_h + label_h)), (23, 22, 20))
    draw = ImageDraw.Draw(canvas)
    for idx, img_path in enumerate(images):
        r_idx, c_idx = divmod(idx, cols)
        x0 = c_idx * tile_w
        y0 = r_idx * (tile_h + label_h)
        try:
            with Image.open(img_path) as im:
                im = ImageOps.exif_transpose(im).convert("RGB")
                im.thumbnail((tile_w - 16, tile_h - 16))
                ox = x0 + (tile_w - im.width) // 2
                oy = y0 + (tile_h - im.height) // 2
                canvas.paste(im, (ox, oy))
        except Exception:
            pass
        draw.text((x0 + 12, y0 + tile_h + 6), img_path.name[:42], fill=(244, 242, 238))
    canvas.save(out_jpg, "JPEG", quality=84, optimize=True)
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description="Build compact _index/ media pack for a video project.")
    parser.add_argument("media_dir", help="Path to raw media folder")
    parser.add_argument("--cols", type=int, default=4)
    parser.add_argument("--rows", type=int, default=4)
    parser.add_argument("--width", type=int, default=1920)
    args = parser.parse_args()

    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        print("Error: ffmpeg/ffprobe not found in PATH", file=sys.stderr)
        return 1

    root = Path(args.media_dir).expanduser().resolve()
    if not root.is_dir():
        print(f"Error: directory not found: {root}", file=sys.stderr)
        return 1

    index_dir = root / "_index"
    sheets_dir = index_dir / "sheets"
    sheets_dir.mkdir(parents=True, exist_ok=True)

    videos = sorted([p for p in root.iterdir() if p.is_file() and p.suffix.lower() in VIDEO_EXTS])
    images = sorted([p for p in root.iterdir() if p.is_file() and p.suffix.lower() in IMAGE_EXTS])

    md = [
        f"# Паспорт исходников · {root.name}",
        "",
        "Компактный индекс для экономии контекста. Новый чат читает этот файл + нужный контакт-лист из `sheets/`, не открывая сырые файлы без необходимости.",
        "",
        "## Видео-исходники",
        "",
        "| Файл | Разрешение / FPS | Длина | Контакт-лист | Что внутри и ключевые таймкоды |",
        "|---|---|---|---|---|",
    ]

    for v in videos:
        info = probe_video(v)
        sheet_name = f"{v.stem}_sheet.jpg"
        sheet_path = sheets_dir / sheet_name
        ok = build_video_sheet(v, sheet_path, info["duration"], args.cols, args.rows, args.width)
        sheet_ref = f"`sheets/{sheet_name}`" if ok else "—"
        md.append(
            f"| `{v.name}` | {info['width']}×{info['height']} @ {info['fps']}fps | "
            f"{fmt_time(info['duration'])} | {sheet_ref} | *(заполнить)* |"
        )

    if images:
        assets_ok = build_assets_sheet(images, sheets_dir / "assets_sheet.jpg", cols=args.cols, width=args.width)
        md += [
            "",
            "## Фото и графические ассеты",
            "",
            f"Общий контакт-лист: `sheets/assets_sheet.jpg`" if assets_ok else "(Pillow не установлен — общий лист пропущен)",
            "",
        ]
        for im in images:
            md.append(f"- `{im.name}` — *(описание)*")

    md += [
        "",
        "## Транскрипт и правила выпуска",
        "",
        "- Транскрипт (`elevenlabs/scribe-v2`): `transcript.md` *(снимается 1 раз, повторно не перерасшифровывать)*",
        "- Дизайн-система: `Studio Graphite` (`motion/themes/studio-graphite/recipes/`)",
        "- Ограничения / что не светить: *(заполнить при наличии)*",
        "",
    ]

    readme_path = index_dir / "MEDIA_README.md"
    readme_path.write_text("\n".join(md), encoding="utf-8")
    print(f"OK: indexed {len(videos)} videos and {len(images)} images -> {readme_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
