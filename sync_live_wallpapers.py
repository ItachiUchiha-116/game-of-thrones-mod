"""Drop-in Live Wallpaper Sync Utility for the Game of Thrones Opera GX Mod.

How to use:
1. Drop 1 or 2 video files into:
       live_uploads/
   (or directly into gxmods/documentation/Mod_Template/wallpaper/live/)
   Name them starting with `live1` and/or `live2` (.webm, .mp4, .mov, .mkv, .m4v).
2. Run:
       python sync_live_wallpapers.py
3. Reload the mod in Opera GX at opera://extensions.

Note: Themes (`mod.payload.theme`) are kept completely separate from wallpapers
(`mod.payload.wallpaper`) so you can mix any theme color with any wallpaper.
"""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

WORKSPACE = Path(__file__).resolve().parent
UPLOAD_DIR = WORKSPACE / "live_uploads"
MOD_ROOT = WORKSPACE / "gxmods" / "documentation" / "Mod_Template"
LIVE_DIR = MOD_ROOT / "wallpaper" / "live"
MANIFEST_PATH = MOD_ROOT / "manifest.json"
VIDEO_EXTS = (".mp4", ".webm", ".mov", ".mkv", ".m4v")

SLOTS = [
    ("live_1", "Live Wallpaper 1", "live1"),
    ("live_2", "Live Wallpaper 2", "live2"),
]

STATIC_WALLPAPERS = [
    {
        "id": "iron_throne",
        "name": "Iron Throne & Winterfell",
        "dark": {
            "image": "wallpaper/dark.jpg",
            "text_color": "#F5D78E",
            "text_shadow": "#090608",
        },
        "light": {
            "image": "wallpaper/light.jpg",
            "text_color": "#1A2634",
            "text_shadow": "#E8F1F8",
        },
    },
    {
        "id": "loot_train",
        "name": "Field of Fire (Dark 2)",
        "dark": {
            "image": "wallpaper/dark2.jpg",
            "text_color": "#FFE0B2",
            "text_shadow": "#0B0606",
        },
        "light": {
            "image": "wallpaper/light.jpg",
            "text_color": "#1A2634",
            "text_shadow": "#E8F1F8",
        },
    },
]


def find_ffmpeg() -> str:
    sys_ff = shutil.which("ffmpeg")
    if sys_ff:
        return sys_ff
    try:
        import imageio_ffmpeg  # type: ignore

        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        raise SystemExit(
            "ERROR: ffmpeg not found. Install with: python -m pip install imageio-ffmpeg"
        )


def find_slot_source(stem: str) -> Path | None:
    # Check live_uploads/ first (preferred staging area), then wallpaper/live/
    candidates: list[Path] = []
    for folder in (UPLOAD_DIR, LIVE_DIR):
        if not folder.is_dir():
            continue
        for ext in VIDEO_EXTS:
            p = folder / f"{stem}{ext}"
            if p.is_file():
                candidates.append(p)
    if not candidates:
        return None
    # Prefer live_uploads/ newest file if present
    candidates.sort(key=lambda x: (0 if x.parent == UPLOAD_DIR else 1, -x.stat().st_mtime))
    return candidates[0]


def process_video(ffmpeg: str, src: Path, stem: str) -> tuple[str, str]:
    dst_webm = LIVE_DIR / f"{stem}.webm"
    dst_frame = LIVE_DIR / f"{stem}_first_frame.jpg"

    if src.resolve() != dst_webm.resolve():
        print(f"[convert] {src} -> {dst_webm.name} (VP9, <=1080p, muted)...")
        cmd_conv = [
            ffmpeg, "-y", "-i", str(src),
            "-an",
            "-vf", "scale='min(1920,iw)':-2",
            "-c:v", "libvpx-vp9",
            "-crf", "32",
            "-b:v", "0",
            "-deadline", "good",
            "-cpu-used", "2",
            "-row-mt", "1",
            "-pix_fmt", "yuv420p",
            str(dst_webm),
        ]
        subprocess.run(cmd_conv, check=True)
        print(f"[done]    {dst_webm.name} ({dst_webm.stat().st_size / (1024 * 1024):.2f} MB)")
    else:
        print(f"[use]     {dst_webm.name} ({dst_webm.stat().st_size / (1024 * 1024):.2f} MB)")

    cmd_frame = [
        ffmpeg, "-y", "-i", str(dst_webm),
        "-frames:v", "1",
        "-q:v", "2",
        str(dst_frame),
    ]
    subprocess.run(cmd_frame, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"[frame]   {dst_frame.name} ({dst_frame.stat().st_size / 1024:.1f} KB)")

    return f"wallpaper/live/{dst_webm.name}", f"wallpaper/live/{dst_frame.name}"


def sync() -> int:
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    LIVE_DIR.mkdir(parents=True, exist_ok=True)

    with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    wallpapers = list(STATIC_WALLPAPERS)
    active_live = 0
    ffmpeg: str | None = None

    for slot_id, slot_name, stem in SLOTS:
        src = find_slot_source(stem)
        if src is None:
            print(f"[skip]    No upload found for {stem}.* (drop in live_uploads/)")
            continue
        if ffmpeg is None:
            ffmpeg = find_ffmpeg()
        rel_video, rel_frame = process_video(ffmpeg, src, stem)
        wallpapers.append({
            "id": slot_id,
            "name": slot_name,
            "dark": {
                "image": rel_video,
                "first_frame": rel_frame,
                "text_color": "#FFFFFF",
                "text_shadow": "#090608",
            },
            "light": {
                "image": rel_video,
                "first_frame": rel_frame,
                "text_color": "#FFFFFF",
                "text_shadow": "#090608",
            },
        })
        active_live += 1

    # Keep theme completely separate from wallpaper!
    manifest["mod"]["schema_version"] = 2
    manifest["mod"]["payload"]["wallpaper"] = wallpapers

    with open(MANIFEST_PATH, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=4)
        f.write("\n")

    print(f"\nSynced manifest.json: {len(STATIC_WALLPAPERS)} static + {active_live} live wallpaper(s).")
    return active_live


if __name__ == "__main__":
    sync()
