#!/usr/bin/env python3
"""Build a playable animated storybook MP4 sample with Ken Burns motion, rounded subtitles,
highlighted vocabulary word badges, interactive repeat-after-me pauses, voiceovers, chimes, and BGM.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1280, 720
FPS = 25

FONT_CANDIDATES = [
    "/System/Library/Fonts/PingFang.ttc",
    "/System/Library/Fonts/STHeiti Medium.ttc",
    "/System/Library/Fonts/Hiragino Sans GB.ttc",
    "/Library/Fonts/Arial Unicode.ttf",
]

def build_word_map(episode_data: dict) -> dict[str, tuple[str, str]]:
    """Build dynamic word card mapping from episode.json target_words."""
    word_map: dict[str, tuple[str, str]] = {}
    for item in episode_data.get("target_words", []):
        w = item.get("word", "").strip().lower()
        zh = item.get("zh_meaning", "").strip()
        syllables = item.get("syllables", w)
        if w:
            word_map[w] = (w.upper(), f"{zh}  •  {syllables}")
    return word_map


def load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for path in FONT_CANDIDATES:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
    return ImageFont.load_default()


def ffprobe_duration(path: Path) -> float:
    res = subprocess.run(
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
        capture_output=True,
        text=True,
        check=True,
    )
    return float(res.stdout.strip())


def make_overlay_png(
    out_png: Path,
    subtitle_text: str,
    word_focus: str | None,
    is_repeat_prompt: bool,
    word_map: dict[str, tuple[str, str]],
) -> None:
    """Create a transparent 1280x720 RGBA overlay with storybook subtitle bar and word badge."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    font_sub = load_font(30)
    font_word = load_font(44)
    font_sub_word = load_font(22)
    font_badge = load_font(26)

    # 1. Top-right highlighted vocabulary word card (when focusing a single word)
    if word_focus and word_focus.lower() in word_map:
        en_big, zh_sub = word_map[word_focus.lower()]
        box_w, box_h = 330, 108
        x0, y0 = W - box_w - 36, 28
        draw.rounded_rectangle(
            [x0, y0, x0 + box_w, y0 + box_h],
            radius=28,
            fill=(255, 248, 220, 235),
            outline=(255, 179, 71, 255),
            width=5,
        )
        en_bbox = draw.textbbox((0, 0), en_big, font=font_word)
        en_w = en_bbox[2] - en_bbox[0]
        draw.text((x0 + (box_w - en_w) // 2, y0 + 12), en_big, font=font_word, fill=(230, 92, 46, 255))

        zh_bbox = draw.textbbox((0, 0), zh_sub, font=font_sub_word)
        zh_w = zh_bbox[2] - zh_bbox[0]
        draw.text((x0 + (box_w - zh_w) // 2, y0 + 66), zh_sub, font=font_sub_word, fill=(92, 74, 58, 255))
    elif word_focus and "," in word_focus:
        # Review pill showing all words in this episode
        parts = [w.strip().upper() for w in word_focus.split(",") if w.strip()]
        review_text = "  •  ".join(parts)
        bbox = draw.textbbox((0, 0), review_text, font=font_badge)
        tw = bbox[2] - bbox[0]
        pad_x = 34
        rx0 = (W - tw) // 2 - pad_x
        ry0 = 28
        draw.rounded_rectangle(
            [rx0, ry0, rx0 + tw + pad_x * 2, ry0 + 58],
            radius=28,
            fill=(255, 248, 220, 238),
            outline=(255, 179, 71, 255),
            width=4,
        )
        draw.text((rx0 + pad_x, ry0 + 14), review_text, font=font_badge, fill=(230, 92, 46, 255))

    # 2. Top-left interactive repeat-after-me pill
    if is_repeat_prompt:
        prompt_text = "请大声跟着读一读吧！"
        bbox = draw.textbbox((0, 0), prompt_text, font=font_badge)
        tw = bbox[2] - bbox[0]
        x0, y0 = 36, 32
        draw.rounded_rectangle(
            [x0, y0, x0 + tw + 44, y0 + 56],
            radius=26,
            fill=(110, 203, 145, 238),
            outline=(255, 255, 255, 255),
            width=4,
        )
        draw.text((x0 + 22, y0 + 13), prompt_text, font=font_badge, fill=(255, 255, 255, 255))

    # 3. Bottom soft storybook subtitle bar
    if subtitle_text:
        bbox = draw.textbbox((0, 0), subtitle_text, font=font_sub)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        pad_x, pad_y = 32, 16
        bw = min(W - 60, tw + pad_x * 2)
        bh = th + pad_y * 2
        x0 = (W - bw) // 2
        y0 = H - bh - 28
        draw.rounded_rectangle(
            [x0, y0, x0 + bw, y0 + bh],
            radius=24,
            fill=(45, 38, 34, 198),
            outline=(255, 240, 210, 180),
            width=3,
        )
        draw.text((x0 + (bw - tw) // 2, y0 + pad_y - 2), subtitle_text, font=font_sub, fill=(255, 252, 242, 255))

    img.save(out_png)


def build_shot_audio(
    shot_tracks: list[dict],
    episode_dir: Path,
    chime_wav: Path,
    add_chime: bool,
    min_duration: float,
    out_wav: Path,
) -> float:
    """Concatenate shot voice tracks with their configured pause_after_sec and optional sparkle chime."""
    parts: list[Path] = []
    tmp_dir = out_wav.parent

    if add_chime and chime_wav.exists():
        parts.append(chime_wav)

    for idx, t in enumerate(shot_tracks):
        src = episode_dir / t["audio_path"]
        norm_wav = tmp_dir / f"{out_wav.stem}_t{idx}.wav"
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-ac", "1", "-ar", "24000", str(norm_wav)],
            check=True,
        )
        parts.append(norm_wav)

        pause = float(t.get("pause_after_sec", 0.3))
        if pause > 0.05:
            sil_wav = tmp_dir / f"{out_wav.stem}_sil{idx}.wav"
            subprocess.run(
                [
                    "ffmpeg",
                    "-y",
                    "-loglevel",
                    "error",
                    "-f",
                    "lavfi",
                    "-i",
                    "anullsrc=r=24000:cl=mono",
                    "-t",
                    f"{pause:.2f}",
                    str(sil_wav),
                ],
                check=True,
            )
            parts.append(sil_wav)

    concat_txt = tmp_dir / f"{out_wav.stem}_aconcat.txt"
    concat_txt.write_text("\n".join(f"file '{p.resolve()}'" for p in parts) + "\n", encoding="utf-8")
    raw_wav = tmp_dir / f"{out_wav.stem}_raw.wav"
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c:a", "pcm_s16le", str(raw_wav)],
        check=True,
    )

    dur = ffprobe_duration(raw_wav)
    final_dur = max(dur + 0.25, min_duration)
    pad_sec = final_dur - dur
    if pad_sec > 0.05:
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-loglevel",
                "error",
                "-i",
                str(raw_wav),
                "-af",
                f"apad=pad_dur={pad_sec:.2f}",
                "-t",
                f"{final_dur:.2f}",
                str(out_wav),
            ],
            check=True,
        )
    else:
        raw_wav.replace(out_wav)
    return final_dur


def main() -> int:
    parser = argparse.ArgumentParser(description="Build EP001 animated storybook sample MP4.")
    parser.add_argument("--episode", type=Path, required=True)
    args = parser.parse_args()

    episode_dir = args.episode
    episode_data = json.loads((episode_dir / "episode.json").read_text(encoding="utf-8"))
    word_map = build_word_map(episode_data)
    shots_data = json.loads((episode_dir / "shots.json").read_text(encoding="utf-8"))
    audio_data = json.loads((episode_dir / "audio.json").read_text(encoding="utf-8"))

    tracks_by_shot: dict[str, list[dict]] = {}
    for t in audio_data.get("tracks", []):
        tracks_by_shot.setdefault(t["shot_id"], []).append(t)

    work_dir = episode_dir / "assets" / "render_tmp"
    work_dir.mkdir(parents=True, exist_ok=True)
    chime_wav = episode_dir / "assets" / "audio" / "sfx_sparkle_chime.wav"
    bgm_wav = episode_dir / "assets" / "audio" / "bgm_kids_happy.wav"

    clip_paths: list[Path] = []
    for idx, shot in enumerate(shots_data["shots"]):
        sid = shot["shot_id"]
        kf_rel = shot.get("keyframe_path", "")
        kf_path = episode_dir / kf_rel
        if not kf_rel or not kf_path.exists():
            print(f"[ERROR] {sid} missing keyframe_path: {kf_path}")
            return 1

        shot_tracks = tracks_by_shot.get(sid, [])
        add_chime = shot.get("pedagogy_tag") in {"introduce_word", "review"}
        shot_wav = work_dir / f"{sid}.wav"
        dur = build_shot_audio(
            shot_tracks=shot_tracks,
            episode_dir=episode_dir,
            chime_wav=chime_wav,
            add_chime=add_chime,
            min_duration=float(shot.get("duration_sec", 4.5)),
            out_wav=shot_wav,
        )

        # Build concise subtitle line from shot tracks
        sub_text = "  ".join(t["text"] for t in shot_tracks)
        overlay_png = work_dir / f"{sid}_overlay.png"
        make_overlay_png(
            out_png=overlay_png,
            subtitle_text=sub_text,
            word_focus=shot.get("target_word_focus"),
            is_repeat_prompt=(shot.get("pedagogy_tag") == "repeat_prompt"),
            word_map=word_map,
        )

        # Alternate gentle Ken Burns zoom-in / zoom-out so every shot feels alive
        frames = int(round(dur * FPS))
        if idx % 2 == 0:
            zp = f"zoompan=z='min(zoom+0.0005,1.08)':d={frames}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={W}x{H}:fps={FPS}"
        else:
            zp = f"zoompan=z='if(eq(on,1),1.07,max(zoom-0.0005,1.0))':d={frames}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={W}x{H}:fps={FPS}"

        clip_mp4 = work_dir / f"{sid}.mp4"
        cmd = [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-i",
            str(kf_path),
            "-i",
            str(overlay_png),
            "-i",
            str(shot_wav),
            "-filter_complex",
            f"[0:v]scale=1600:900:force_original_aspect_ratio=increase,crop=1600:900,{zp}[bg];[bg][1:v]overlay=0:0,format=yuv420p[v]",
            "-map",
            "[v]",
            "-map",
            "2:a",
            "-t",
            f"{dur:.2f}",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "20",
            "-c:a",
            "aac",
            "-b:a",
            "128k",
            str(clip_mp4),
        ]
        subprocess.run(cmd, check=True)
        clip_paths.append(clip_mp4)
        print(f"[CLIP] {sid} rendered ({dur:.1f}s)")

    # Concatenate all shot clips
    concat_file = work_dir / "clips_concat.txt"
    concat_file.write_text("\n".join(f"file '{p.resolve()}'" for p in clip_paths) + "\n", encoding="utf-8")
    merged_mp4 = work_dir / "merged_no_bgm.mp4"
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(concat_file), "-c", "copy", str(merged_mp4)],
        check=True,
    )

    # Mix gentle kids BGM underneath voiceovers
    ep_id = episode_data.get("episode_id", episode_dir.name)
    final_mp4 = episode_dir / f"{ep_id}.mp4"
    if bgm_wav.exists():
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-loglevel",
                "error",
                "-i",
                str(merged_mp4),
                "-stream_loop",
                "-1",
                "-i",
                str(bgm_wav),
                "-filter_complex",
                "[1:a]volume=0.22[bgm];[0:a][bgm]amix=inputs=2:duration=first:dropout_transition=2[aout]",
                "-map",
                "0:v",
                "-map",
                "[aout]",
                "-c:v",
                "copy",
                "-c:a",
                "aac",
                "-b:a",
                "160k",
                "-shortest",
                str(final_mp4),
            ],
            check=True,
        )
    else:
        merged_mp4.replace(final_mp4)

    total_dur = ffprobe_duration(final_mp4)
    print(f"[DONE] Final sample video: {final_mp4} ({total_dur:.1f}s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
