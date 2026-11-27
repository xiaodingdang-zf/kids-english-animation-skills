#!/usr/bin/env python3
"""Validate episode.json, shots.json, and audio.json contracts and report resume status."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

VALID_STAGES = {
    "curriculum_ready",
    "bible_ready",
    "story_ready",
    "storyboard_ready",
    "prompts_ready",
    "media_generating",
    "audio_ready",
    "rendered",
    "published",
}

VALID_SHOT_STATUS = {"pending", "in_progress", "generated", "approved", "failed"}


def load_json(path: Path) -> dict | None:
    if not path.exists():
        return None
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def validate_episode(episode_dir: Path, check_files: bool = False) -> int:
    errors: list[str] = []
    warnings: list[str] = []

    ep_path = episode_dir / "episode.json"
    ep = load_json(ep_path)
    if ep is None:
        print(f"[ERROR] Missing {ep_path}")
        return 1

    for field in ("episode_id", "title_zh", "age_group", "language_mode", "target_words", "stage"):
        if field not in ep:
            errors.append(f"episode.json missing required field: {field}")

    if ep.get("stage") and ep["stage"] not in VALID_STAGES:
        errors.append(f"episode.json invalid stage: {ep['stage']}")

    target_words = ep.get("target_words", [])
    if not (1 <= len(target_words) <= 5):
        warnings.append(f"3-5岁建议每集 3-4 个核心词（当前 {len(target_words)} 个）")

    shots_path = episode_dir / "shots.json"
    shots_data = load_json(shots_path)
    shot_ids: set[str] = set()
    status_counts = {s: 0 for s in VALID_SHOT_STATUS}
    total_duration = 0.0

    if shots_data is not None:
        shots = shots_data.get("shots", [])
        if not shots:
            errors.append("shots.json contains no shots")
        for idx, shot in enumerate(shots, start=1):
            sid = shot.get("shot_id")
            if not sid:
                errors.append(f"shots.json item #{idx} missing shot_id")
                continue
            if sid in shot_ids:
                errors.append(f"Duplicate shot_id: {sid}")
            shot_ids.add(sid)

            dur = float(shot.get("duration_sec", 0))
            total_duration += dur
            if dur < 2.5 or dur > 10.0:
                warnings.append(f"{sid}: duration_sec={dur}s（幼儿动画建议 3.5-6.0s）")

            st = shot.get("status", "pending")
            if st not in VALID_SHOT_STATUS:
                errors.append(f"{sid}: invalid status '{st}'")
            else:
                status_counts[st] += 1

            if check_files:
                vpath = shot.get("video_path") or shot.get("keyframe_path")
                if not vpath:
                    errors.append(f"{sid}: missing video_path/keyframe_path for render")
                elif not (episode_dir / vpath).exists() and not Path(vpath).exists():
                    errors.append(f"{sid}: media file not found: {vpath}")

        target_dur = float(ep.get("target_duration_sec", 90))
        if target_dur > 0 and abs(total_duration - target_dur) / target_dur > 0.2:
            warnings.append(
                f"Total shot duration ({total_duration:.1f}s) differs >20% from target ({target_dur:.1f}s)"
            )

    audio_path = episode_dir / "audio.json"
    audio_data = load_json(audio_path)
    audio_pending = 0
    if audio_data is not None:
        for track in audio_data.get("tracks", []):
            sid = track.get("shot_id")
            if shot_ids and sid not in shot_ids:
                errors.append(f"audio.json track {track.get('line_id')} references unknown shot_id: {sid}")
            if track.get("status", "pending") in {"pending", "failed"}:
                audio_pending += 1
            if check_files:
                apath = track.get("audio_path")
                if not apath or (not (episode_dir / apath).exists() and not Path(apath).exists()):
                    errors.append(f"audio.json track {track.get('line_id')}: missing audio file '{apath}'")

    print(f"=== Episode Validation: {ep.get('episode_id', episode_dir.name)} ===")
    print(f"Stage: {ep.get('stage')} | Target Words: {len(target_words)}")
    if shots_data is not None:
        print(
            f"Shots: {len(shot_ids)} | Total Duration: {total_duration:.1f}s | "
            f"Status: {status_counts}"
        )
    if audio_data is not None:
        print(f"Audio Tracks: {len(audio_data.get('tracks', []))} | Pending/Failed: {audio_pending}")

    for w in warnings:
        print(f"[WARN] {w}")
    for e in errors:
        print(f"[ERROR] {e}")

    if errors:
        print("Validation FAILED.")
        return 1
    print("Validation PASSED.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a kids English animation episode directory.")
    parser.add_argument("episode_dir", type=Path, help="Path to episodes/<EP_ID>")
    parser.add_argument(
        "--check-files",
        action="store_true",
        help="Also verify that referenced image/video/audio files exist on disk.",
    )
    args = parser.parse_args()
    return validate_episode(args.episode_dir, check_files=args.check_files)


if __name__ == "__main__":
    sys.exit(main())
