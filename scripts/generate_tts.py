#!/usr/bin/env python3
"""Unified bilingual kids TTS runner supporting MiniMax, Doubao (Volcengine), Edge-TTS, and offline macOS say.

Reads API credentials from environment variables or `<project_root>/.env`.
"""

from __future__ import annotations

import argparse
import base64
import json
import math
import os
import shutil
import struct
import subprocess
import sys
import urllib.error
import urllib.request
import uuid
import wave
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def load_dotenv(env_path: Path) -> None:
    if not env_path.exists():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip()
        val = val.strip().strip('"').strip("'")
        if key and key not in os.environ and val:
            os.environ[key] = val


def synthesize_bgm_wav(out_path: Path, duration_sec: float = 115.0, sample_rate: int = 24000) -> None:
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
            env = math.exp(-local_t * 7.5) * min(1.0, local_t / 0.01)
            bass_env = math.exp(-local_t * 4.0) * min(1.0, local_t / 0.015)
            melody = 0.55 * math.sin(2 * math.pi * freq * t) + 0.15 * math.sin(4 * math.pi * freq * t)
            low = 0.30 * math.sin(2 * math.pi * bass_freq * t)
            sample = (melody * env + low * bass_env) * 0.16
            val = max(-32767, min(32767, int(sample * 32767)))
            frames.extend(struct.pack("<h", val))
        wf.writeframes(bytes(frames))


def synthesize_chime_wav(out_path: Path, sample_rate: int = 24000) -> None:
    notes = [659.25, 783.99, 1046.50]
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


def http_post_json(url: str, headers: dict[str, str], payload: dict) -> dict:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {e.code} from {url}: {body}") from e


def tts_minimax(track: dict, out_mp3: Path) -> None:
    api_key = os.getenv("MINIMAX_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("Missing MINIMAX_API_KEY. Set it in .env or environment variables.")

    base_url = os.getenv("MINIMAX_BASE_URL", "https://api.minimaxi.com/v1/t2a_v2").strip()
    group_id = os.getenv("MINIMAX_GROUP_ID", "").strip()
    url = f"{base_url}?GroupId={group_id}" if group_id else base_url
    model = os.getenv("MINIMAX_MODEL", "speech-02-hd").strip()

    speaker = track["speaker"]
    default_voices = {
        "NARRATOR_ZH": "Sweet_Girl_2",
        "CHAR_BOBO": "Cute_Boy",
        "CHAR_MIMI": "Lovely_Girl",
        "NARRATOR_EN": "Friendly_Person",
    }
    voice_id = os.getenv(f"MINIMAX_VOICE_{speaker}", default_voices.get(speaker, "Sweet_Girl_2")).strip()
    speed = float(track.get("speech_rate", 0.9))

    payload = {
        "model": model,
        "text": track["text"],
        "stream": False,
        "voice_setting": {
            "voice_id": voice_id,
            "speed": max(0.5, min(2.0, speed)),
            "vol": 1.0,
            "pitch": 0,
            "emotion": "happy",
        },
        "audio_setting": {
            "sample_rate": 24000,
            "bitrate": 128000,
            "format": "mp3",
            "channel": 1,
        },
    }
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    res = http_post_json(url, headers, payload)
    base_resp = res.get("base_resp", {})
    if base_resp.get("status_code", 0) != 0:
        raise RuntimeError(f"MiniMax API error {base_resp.get('status_code')}: {base_resp.get('status_msg')}")

    audio_hex = res.get("data", {}).get("audio", "")
    if not audio_hex:
        raise RuntimeError(f"MiniMax returned no audio data: {res}")
    out_mp3.write_bytes(bytes.fromhex(audio_hex))


def tts_doubao_v3(track: dict, out_mp3: Path, speaker_id: str) -> None:
    """Volcengine Seed-TTS 2.0 (V3 unidirectional HTTP API) for *_uranus_bigtts voices."""
    api_key = os.getenv("VOLC_API_KEY", "").strip()
    app_id = os.getenv("VOLC_APP_ID", "").strip()
    access_token = os.getenv("VOLC_ACCESS_TOKEN", "").strip()
    resource_id = os.getenv("VOLC_RESOURCE_ID", "seed-tts-2.0").strip()

    headers: dict[str, str] = {
        "Content-Type": "application/json",
        "X-Api-Resource-Id": resource_id,
        "X-Api-Request-Id": str(uuid.uuid4()),
    }
    if api_key:
        headers["X-Api-Key"] = api_key
    elif app_id and access_token:
        headers["X-Api-App-Id"] = app_id
        headers["X-Api-Access-Key"] = access_token
    else:
        raise RuntimeError(
            "Missing Volcengine credentials. Set VOLC_API_KEY (or VOLC_APP_ID + VOLC_ACCESS_TOKEN) in .env."
        )

    # Convert speech_rate ratio (e.g. 0.8 -> -20, 0.92 -> -8, 1.0 -> 0) to Seed-TTS 2.0 [-50, 100] scale
    ratio = float(track.get("speech_rate", 0.9))
    speech_rate_int = max(-50, min(100, int(round((ratio - 1.0) * 100))))

    url = "https://openspeech.bytedance.com/api/v3/tts/unidirectional"
    payload = {
        "user": {"uid": "kids_english_pipeline"},
        "req_params": {
            "text": track["text"],
            "speaker": speaker_id,
            "audio_params": {
                "format": "mp3",
                "sample_rate": 24000,
                "speech_rate": speech_rate_int,
            },
        },
    }

    req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST")
    audio_bytes = bytearray()
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            for raw_line in resp:
                line = raw_line.decode("utf-8", errors="ignore").strip()
                if not line:
                    continue
                if line.startswith("data:"):
                    line = line[5:].strip()
                try:
                    chunk = json.loads(line)
                except json.JSONDecodeError:
                    continue
                code = chunk.get("code", 0)
                if code not in (0, 20000000):
                    raise RuntimeError(f"Doubao Seed-TTS 2.0 error {code}: {chunk.get('message') or chunk}")
                b64 = chunk.get("data")
                if b64:
                    audio_bytes.extend(base64.b64decode(b64))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {e.code} from {url}: {body}") from e

    if not audio_bytes:
        raise RuntimeError("Doubao Seed-TTS 2.0 returned empty audio stream.")
    out_mp3.write_bytes(bytes(audio_bytes))


def tts_doubao(track: dict, out_mp3: Path) -> None:
    speaker = track["speaker"]
    default_voice = os.getenv("VOLC_VOICE_DEFAULT", "zh_female_xiaohe_uranus_bigtts").strip()
    voice_type = os.getenv(f"VOLC_VOICE_{speaker}", default_voice).strip()

    # Route Seed-TTS 2.0 (*_uranus_bigtts or seed-tts-2.0) to V3 unidirectional API automatically
    resource_id = os.getenv("VOLC_RESOURCE_ID", "").strip()
    if "_uranus_" in voice_type or resource_id == "seed-tts-2.0" or os.getenv("VOLC_API_KEY", "").strip():
        tts_doubao_v3(track, out_mp3, voice_type)
        return

    app_id = os.getenv("VOLC_APP_ID", "").strip()
    access_token = os.getenv("VOLC_ACCESS_TOKEN", "").strip()
    cluster = os.getenv("VOLC_CLUSTER", "volcano_tts").strip()
    if not app_id or not access_token:
        raise RuntimeError("Missing VOLC_APP_ID or VOLC_ACCESS_TOKEN. Set them in .env or environment variables.")

    speed = float(track.get("speech_rate", 0.9))
    url = "https://openspeech.bytedance.com/api/v1/tts"
    headers = {
        "Authorization": f"Bearer;{access_token}",
        "Content-Type": "application/json",
    }
    payload = {
        "app": {
            "appid": app_id,
            "token": access_token,
            "cluster": cluster,
        },
        "user": {"uid": "kids_english_pipeline"},
        "audio": {
            "voice_type": voice_type,
            "encoding": "mp3",
            "speed_ratio": max(0.5, min(2.0, speed)),
            "volume_ratio": 1.0,
            "pitch_ratio": 1.0,
        },
        "request": {
            "reqid": str(uuid.uuid4()),
            "text": track["text"],
            "text_type": "plain",
            "operation": "query",
        },
    }
    res = http_post_json(url, headers, payload)
    if res.get("code") != 3000:
        raise RuntimeError(f"Doubao TTS error {res.get('code')}: {res.get('message')}")
    b64_data = res.get("data", "")
    if not b64_data:
        raise RuntimeError(f"Doubao TTS returned empty audio: {res}")
    out_mp3.write_bytes(base64.b64decode(b64_data))


def tts_macos(track: dict, out_mp3: Path) -> None:
    voice_map = {
        "NARRATOR_ZH": ("Tingting", "170"),
        "CHAR_BOBO": ("Tingting", "185"),
        "CHAR_MIMI": ("Tingting", "180"),
        "NARRATOR_EN": ("Samantha", "140"),
    }
    voice, rate = voice_map.get(track["speaker"], ("Tingting", "170"))
    tmp_aiff = out_mp3.with_suffix(".aiff")
    subprocess.run(["say", "-v", voice, "-r", rate, "-o", str(tmp_aiff), track["text"]], check=True)
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", str(tmp_aiff), "-ac", "1", "-ar", "24000", str(out_mp3)],
        check=True,
    )
    tmp_aiff.unlink(missing_ok=True)


def tts_edge(track: dict, out_mp3: Path) -> None:
    voice_map = {
        "NARRATOR_ZH": ("zh-CN-XiaoxiaoNeural", "-5%"),
        "CHAR_BOBO": ("zh-CN-YunxiaNeural", "+0%"),
        "CHAR_MIMI": ("zh-CN-XiaoyiNeural", "+0%"),
        "NARRATOR_EN": ("en-US-AnaNeural", "-18%"),
    }
    voice, rate = voice_map.get(track["speaker"], ("zh-CN-XiaoxiaoNeural", "-5%"))
    edge_bin = shutil.which("edge-tts") or "/Users/Apple/.local/bin/edge-tts"
    subprocess.run(
        [edge_bin, "--voice", voice, f"--rate={rate}", "--text", track["text"], "--write-media", str(out_mp3)],
        check=True,
    )


def main() -> int:
    load_dotenv(PROJECT_ROOT / ".env")

    parser = argparse.ArgumentParser(description="Generate bilingual kids voiceovers and BGM.")
    parser.add_argument("--episode", type=Path, required=True, help="Path to episodes/<EP_ID>")
    parser.add_argument(
        "--engine",
        choices=["minimax", "doubao", "edge", "macos"],
        required=True,
        help="TTS engine to use.",
    )
    parser.add_argument(
        "--only-pending",
        action="store_true",
        help="Skip tracks already marked approved (resume mode).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview tracks and check credentials without calling paid APIs.",
    )
    args = parser.parse_args()

    episode_dir: Path = args.episode
    audio_json_path = episode_dir / "audio.json"
    audio_data = json.loads(audio_json_path.read_text(encoding="utf-8"))
    tracks = audio_data.get("tracks", [])

    target_tracks = [
        t for t in tracks if not (args.only_pending and t.get("status") == "approved")
    ]

    if args.dry_run:
        print(f"=== TTS Dry-Run ({args.engine}) | Episode: {episode_dir.name} ===")
        print(f"Tracks to synthesize: {len(target_tracks)} / {len(tracks)}")
        if args.engine == "minimax":
            print(f"MINIMAX_API_KEY configured: {'YES' if os.getenv('MINIMAX_API_KEY') else 'NO'}")
            print(f"MINIMAX_BASE_URL: {os.getenv('MINIMAX_BASE_URL', 'https://api.minimaxi.com/v1/t2a_v2')}")
            print(f"MINIMAX_MODEL: {os.getenv('MINIMAX_MODEL', 'speech-02-hd')}")
        elif args.engine == "doubao":
            print(f"VOLC_API_KEY configured: {'YES' if os.getenv('VOLC_API_KEY') else 'NO'}")
            print(f"VOLC_APP_ID configured: {'YES' if os.getenv('VOLC_APP_ID') else 'NO'}")
            print(f"VOLC_ACCESS_TOKEN configured: {'YES' if os.getenv('VOLC_ACCESS_TOKEN') else 'NO'}")
            print(f"VOLC_RESOURCE_ID: {os.getenv('VOLC_RESOURCE_ID', 'seed-tts-2.0')}")
            print(f"VOLC_VOICE_DEFAULT: {os.getenv('VOLC_VOICE_DEFAULT', 'zh_female_xiaohe_uranus_bigtts')}")
        for t in target_tracks[:5]:
            print(f"  - {t['line_id']} ({t['speaker']}, rate={t.get('speech_rate')}): {t['text']}")
        if len(target_tracks) > 5:
            print(f"  ... and {len(target_tracks) - 5} more tracks")
        return 0

    out_dir = episode_dir / "assets" / "audio"
    out_dir.mkdir(parents=True, exist_ok=True)

    bgm_path = out_dir / "bgm_kids_happy.wav"
    chime_path = out_dir / "sfx_sparkle_chime.wav"
    if not bgm_path.exists():
        synthesize_bgm_wav(bgm_path)
    if not chime_path.exists():
        synthesize_chime_wav(chime_path)
    audio_data["bgm"]["file_path"] = "assets/audio/bgm_kids_happy.wav"

    engine_fn = {
        "minimax": tts_minimax,
        "doubao": tts_doubao,
        "edge": tts_edge,
        "macos": tts_macos,
    }[args.engine]

    for track in target_tracks:
        line_id = track["line_id"]
        out_mp3 = out_dir / f"{line_id}.mp3"
        engine_fn(track, out_mp3)
        track["audio_path"] = f"assets/audio/{line_id}.mp3"
        track["status"] = "approved"
        print(f"[OK:{args.engine}] {line_id} ({track['speaker']}): {track['text']}")

    audio_json_path.write_text(json.dumps(audio_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Done! Synthesized {len(target_tracks)} tracks via {args.engine}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
