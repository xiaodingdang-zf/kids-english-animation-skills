#!/usr/bin/env python3
"""Provider-agnostic media generation runner stub (dry-run & adapter interface).

Plug in your preferred image, video (I2V), and TTS APIs by implementing the
Adapter classes below without touching upstream storyboards or skills.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


class MediaAdapter:
    """Base adapter interface. Subclass this for Jimeng/Kling/Veo/Flux/Edge-TTS/ElevenLabs."""

    name = "stub"

    def generate_keyframe(self, shot: dict, out_dir: Path) -> str:
        raise NotImplementedError("Configure a concrete image provider adapter before live execution.")

    def generate_video(self, shot: dict, keyframe_path: str, out_dir: Path) -> str:
        raise NotImplementedError("Configure a concrete I2V provider adapter before live execution.")

    def generate_tts(self, track: dict, out_dir: Path) -> str:
        raise NotImplementedError("Configure a concrete TTS provider adapter before live execution.")


def filter_shots(shots: list[dict], shot_filter: set[str] | None) -> list[dict]:
    selected = []
    for shot in shots:
        if shot.get("status", "pending") not in {"pending", "failed"}:
            continue
        if shot_filter and shot.get("shot_id") not in shot_filter:
            continue
        selected.append(shot)
    return selected


def run_dry_run(episode_dir: Path, shot_filter: set[str] | None) -> int:
    shots_path = episode_dir / "shots.json"
    audio_path = episode_dir / "audio.json"

    if not shots_path.exists():
        print(f"[ERROR] Missing {shots_path}")
        return 1

    shots_data = json.loads(shots_path.read_text(encoding="utf-8"))
    pending_shots = filter_shots(shots_data.get("shots", []), shot_filter)

    total_video_sec = sum(float(s.get("duration_sec", 0)) for s in pending_shots)
    missing_prompts = [
        s["shot_id"]
        for s in pending_shots
        if not s.get("keyframe_prompt") or not s.get("motion_prompt")
    ]

    print(f"=== DRY-RUN Media Queue: {episode_dir.name} ===")
    print(f"Pending/Failed Shots to generate: {len(pending_shots)}")
    print(f"Total Video Duration: {total_video_sec:.1f}s")
    for s in pending_shots:
        has_kf = "Y" if s.get("keyframe_prompt") else "N"
        has_mo = "Y" if s.get("motion_prompt") else "N"
        print(
            f"  - {s['shot_id']} ({s.get('duration_sec')}s) | tag={s.get('pedagogy_tag')} | "
            f"word={s.get('target_word_focus')} | prompts(kf={has_kf}, motion={has_mo})"
        )

    if missing_prompts:
        print(f"[WARN] Missing keyframe_prompt or motion_prompt on: {', '.join(missing_prompts)}")

    if audio_path.exists():
        audio_data = json.loads(audio_path.read_text(encoding="utf-8"))
        pending_tracks = [
            t for t in audio_data.get("tracks", []) if t.get("status", "pending") in {"pending", "failed"}
        ]
        print(f"Pending/Failed TTS Tracks: {len(pending_tracks)}")

    print("Dry-run complete. No paid APIs were called.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Provider-agnostic media queue runner.")
    parser.add_argument("--episode", type=Path, required=True, help="Path to episodes/<EP_ID>")
    parser.add_argument(
        "--shots",
        type=str,
        default="",
        help="Optional comma-separated shot IDs for pilot run, e.g. S001,S002,S003",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="List pending tasks and verify prompts without calling external providers.",
    )
    args = parser.parse_args()

    shot_filter = {s.strip() for s in args.shots.split(",") if s.strip()} or None

    if args.dry_run:
        return run_dry_run(args.episode, shot_filter)

    print(
        "[INFO] Live generation requires plugging a concrete MediaAdapter (e.g. Jimeng, Kling, Veo, "
        "Flux, Edge-TTS, Doubao, ElevenLabs) into scripts/media_provider_stub.py. "
        "Re-run with --dry-run to inspect the queue."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
