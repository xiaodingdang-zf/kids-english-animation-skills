#!/usr/bin/env python3
"""Generate bilingual kids TTS voiceovers (edge-tts with macOS say fallback) + procedural BGM & chimes."""

from __future__ import annotations

import argparse
import asyncio
import json
import math
import shutil
import struct
import subprocess
import sys
import wave
from pathlib import Path

VOICE_MAP = {
    "NARRATOR_ZH": ("zh-CN-XiaoxiaoNeural", "-5%"),
    "CHAR_BOBO": ("zh-CN-YunxiaNeural", "+0%"),
    "CHAR_MIMI": ("zh-CN-XiaoyiNeural", "+0%"),
    "NARRATOR_EN": ("en-US-AnaNeural", "-18%"),
}

MACOS_FALLBACK_VOICE = {
    "NARRATOR_ZH": ("Tingting", "170"),
    "CHAR_BOBO": ("Tingting", "185"),
    "CHAR_MIMI": ("Tingting", "180"),
    "NARRATOR_EN": ("Samantha", "140"),
}


def synthesize_bgm_wav(out_path: Path, duration_sec: float = 110.0, sample_rate: int = 24000) -> None:
    """Create a gentle, cheerful pentatonic marimba/music-box kids BGM."""
    # C major pentatonic notes (Hz)
    scale = [523.25, 587.33, 659.25, 783.99, 880.00, 1046.50]
    pattern = [0, 2, 3, 2, 4, 3, 2, 0, 1, 2, 3, 4, 3, 2, 1, 0]
    bass = [261.63, 261.63, 196.00, 196.00, 220.00, 220.00, 196.00, 261.63]
    beat_sec = 0.5
    n_samples = int(duration_sec * sample_rate)

    with wave.open(str(out_path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        frames = bytearray()
        for i in range(n_samples):
            t = i / sample_rate
            beat_idx = int(t / beat_sec)
            local_t = t - beat_idx * beat_sec
            freq = scale[pattern[beat_idx % len(pattern)]]
            bass_freq = bass[(beat_idx // 2) % len(bass)]

            # Soft marimba-like exponential decay
            env = math.exp(-local_t * 7.5) * min(1.0, local_t / 0.01)
            bass_env = math.exp(-local_t * 4.0) * min(1.0, local_t / 0.015)

            melody = 0.55 * math.sin(2 * math.pi * freq * t) + 0.15 * math.sin(4 * math.pi * freq * t)
            low = 0.30 * math.sin(2 * math.pi * bass_freq * t)
            sample = (melody * env + low * bass_env) * 0.16
            val = max(-32767, min(32767, int(sample * 32767)))
            frames.extend(struct.pack("<h", val))
        wf.writeframes(bytes(frames))


def synthesize_chime_wav(out_path: Path, sample_rate: int = 24000) -> None:
    """Create a bright, cheerful 3-note ascending sparkle chime for word reveals / praise."""
    notes = [659.25, 783.99, 1046.50]  # E5, G5, C6
    note_dur = 0.14
    total_dur = 0.65
    n_samples = int(total_dur * sample_rate)

    with wave.open(str(out_path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        frames = bytearray()
        for i in range(n_samples):
            t = i / sample_rate
            val_f = 0.0
            for idx, freq in enumerate(notes):
                start = idx * note_dur
                if t >= start:
                    dt = t - start
                    env = math.exp(-dt * 9.0) * min(1.0, dt / 0.008)
                    val_f += (0.6 * math.sin(2 * math.pi * freq * dt) + 0.25 * math.sin(4 * math.pi * freq * dt)) * env
            val = max(-32767, min(32767, int(val_f * 0.35 * 32767)))
            frames.extend(struct.pack("<h", val))
        wf.writeframes(bytes(frames))


async def generate_one_edge_tts(text: str, voice: str, rate: str, out_mp3: Path) -> None:
    edge_bin = shutil.which("edge-tts") or "/Users/Apple/.local/bin/edge-tts"
    subprocess.run(
        [edge_bin, "--voice", voice, f"--rate={rate}", "--text", text, "--write-media", str(out_mp3)],
        check=True,
    )


def generate_one_macos_say(text: str, speaker: str, out_mp3: Path) -> None:
    voice, rate = MACOS_FALLBACK_VOICE.get(speaker, ("Tingting", "170"))
    tmp_aiff = out_mp3.with_suffix(".aiff")
    subprocess.run(["say", "-v", voice, "-r", rate, "-o", str(tmp_aiff), text], check=True)
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", str(tmp_aiff), "-ac", "1", "-ar", "24000", str(out_mp3)],
        check=True,
    )
    tmp_aiff.unlink(missing_ok=True)


async def run_tts(episode_dir: Path, use_edge: bool) -> int:
    audio_json_path = episode_dir / "audio.json"
    audio_data = json.loads(audio_json_path.read_text(encoding="utf-8"))
    out_dir = episode_dir / "assets" / "audio"
    out_dir.mkdir(parents=True, exist_ok=True)

    # Always generate BGM + chime locally (offline, zero copyright)
    bgm_path = out_dir / "bgm_kids_happy.wav"
    chime_path = out_dir / "sfx_sparkle_chime.wav"
    synthesize_bgm_wav(bgm_path)
    synthesize_chime_wav(chime_path)
    audio_data["bgm"]["file_path"] = "assets/audio/bgm_kids_happy.wav"

    for track in audio_data.get("tracks", []):
        line_id = track["line_id"]
        speaker = track["speaker"]
        text = track["text"]
        out_mp3 = out_dir / f"{line_id}.mp3"

        if use_edge:
            voice, rate = VOICE_MAP.get(speaker, ("zh-CN-XiaoxiaoNeural", "-5%"))
            await generate_one_edge_tts(text, voice, rate, out_mp3)
        else:
            generate_one_macos_say(text, speaker, out_mp3)

        track["audio_path"] = f"assets/audio/{line_id}.mp3"
        track["status"] = "approved"
        print(f"[OK] {line_id} ({speaker}): {text}")

    audio_json_path.write_text(json.dumps(audio_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Generated {len(audio_data.get('tracks', []))} voice tracks + BGM + chime.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate TTS tracks and BGM for an episode.")
    parser.add_argument("--episode", type=Path, required=True)
    parser.add_argument("--engine", choices=["edge", "macos"], default="edge")
    args = parser.parse_args()
    return asyncio.run(run_tts(args.episode, use_edge=(args.engine == "edge")))


if __name__ == "__main__":
    sys.exit(main())
