#!/usr/bin/env python3
"""Assemble episode video shots, voiceover, BGM, and subtitles using ffmpeg."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path


def resolve_asset(episode_dir: Path, raw_path: str) -> Path:
    p = Path(raw_path)
    return p if p.is_absolute() else (episode_dir / p)


def main() -> int:
    parser = argparse.ArgumentParser(description="Render kids English animation episode via ffmpeg.")
    parser.add_argument("--episode", type=Path, required=True, help="Path to episodes/<EP_ID>")
    parser.add_argument("--dry-run", action="store_true", help="Verify assets and print render plan only.")
    args = parser.parse_args()

    episode_dir: Path = args.episode
    shots_path = episode_dir / "shots.json"
    if not shots_path.exists():
        print(f"[ERROR] Missing {shots_path}")
        return 1

    shots_data = json.loads(shots_path.read_text(encoding="utf-8"))
    shots = shots_data.get("shots", [])
    if not shots:
        print("[ERROR] No shots found in shots.json")
        return 1

    video_inputs: list[Path] = []
    missing: list[str] = []
    for shot in shots:
        raw = shot.get("video_path", "")
        if not raw:
            missing.append(f"{shot.get('shot_id')}: empty video_path")
            continue
        resolved = resolve_asset(episode_dir, raw)
        if not resolved.exists():
            missing.append(f"{shot.get('shot_id')}: missing {resolved}")
        else:
            video_inputs.append(resolved)

    subtitles_path = episode_dir / "subtitles.srt"
    output_path = episode_dir / "final.mp4"

    print(f"=== Render Plan: {episode_dir.name} ===")
    print(f"Shots ready: {len(video_inputs)} / {len(shots)}")
    print(f"Subtitles: {subtitles_path if subtitles_path.exists() else 'none'}")
    print(f"Output: {output_path}")

    if missing:
        for m in missing:
            print(f"[MISSING] {m}")
        if args.dry_run:
            return 0
        print("[ERROR] Cannot render while assets are missing.")
        return 1

    if args.dry_run:
        print("Dry-run passed. Ready to render.")
        return 0

    if not shutil.which("ffmpeg"):
        print("[ERROR] ffmpeg not found in PATH. Install ffmpeg first (e.g. brew install ffmpeg).")
        return 1

    concat_list = episode_dir / "assets" / "concat_list.txt"
    concat_list.parent.mkdir(parents=True, exist_ok=True)
    concat_list.write_text(
        "\n".join(f"file '{p.resolve()}'" for p in video_inputs) + "\n",
        encoding="utf-8",
    )

    cmd = [
        "ffmpeg",
        "-y",
        "-f",
        "concat",
        "-safe",
        "0",
        "-i",
        str(concat_list),
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        str(output_path),
    ]
    print("Running:", " ".join(cmd))
    res = subprocess.run(cmd, check=False)
    return res.returncode


if __name__ == "__main__":
    sys.exit(main())
