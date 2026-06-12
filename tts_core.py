"""Shared logic for converting Chinese dialogue/monologue scripts to audio via edge-tts."""

import asyncio
import re
import tempfile
from pathlib import Path

import edge_tts
from pydub import AudioSegment

# Voices for known speaker labels.
VOICE_MAP = {
    "旁白": "zh-CN-XiaoxiaoNeural",
    "老师": "zh-CN-YunxiNeural",
    "学生": "zh-CN-XiaoxiaoNeural",
}

# Fallback voices cycled through for any speaker not in VOICE_MAP.
DEFAULT_VOICES = ["zh-CN-XiaoxiaoNeural", "zh-CN-YunxiNeural"]

PAUSE_BETWEEN_TURNS_MS = 500
SLOW_RATE = "-25%"


def parse_script(text: str):
    """Split "Speaker：line" text into a list of (speaker, line) tuples."""
    turns = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        match = re.match(r"^(.+?)[：:](.+)$", line)
        if match:
            speaker, content = match.group(1).strip(), match.group(2).strip()
        else:
            speaker, content = "旁白", line
        if content:
            turns.append((speaker, content))
    return turns


def voice_for_speaker(speaker: str, assigned: dict, default_voices) -> str:
    if speaker in VOICE_MAP:
        return VOICE_MAP[speaker]
    if speaker not in assigned:
        assigned[speaker] = default_voices[len(assigned) % len(default_voices)]
    return assigned[speaker]


async def _synthesize_turn(text: str, voice: str, out_path: Path, rate: str = "+0%"):
    communicate = edge_tts.Communicate(text, voice, rate=rate)
    await communicate.save(str(out_path))


async def generate_to_file(text: str, output_path: Path, progress=None, male_first=False, slow=False):
    """Generate combined audio for a script and write it to output_path (mp3)."""
    turns = parse_script(text)
    if not turns:
        raise ValueError("No dialogue lines found in input")

    default_voices = list(reversed(DEFAULT_VOICES)) if male_first else DEFAULT_VOICES
    rate = SLOW_RATE if slow else "+0%"
    assigned_voices: dict = {}

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        segment_paths = []
        for i, (speaker, line) in enumerate(turns):
            voice = voice_for_speaker(speaker, assigned_voices, default_voices)
            segment_path = tmp_dir / f"turn_{i:03d}.mp3"
            if progress:
                progress(i + 1, len(turns), speaker, line, voice)
            await _synthesize_turn(line, voice, segment_path, rate=rate)
            segment_paths.append(segment_path)

        combined = AudioSegment.empty()
        silence = AudioSegment.silent(duration=PAUSE_BETWEEN_TURNS_MS)
        for path in segment_paths:
            combined += AudioSegment.from_file(path, format="mp3") + silence

        output_path.parent.mkdir(parents=True, exist_ok=True)
        combined.export(output_path, format="mp3")

    return output_path
