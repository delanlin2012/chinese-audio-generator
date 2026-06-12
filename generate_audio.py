#!/usr/bin/env python3
"""
Convert a Chinese dialogue/monologue script into an audio file using edge-tts.

Input file format: one line per turn, "SpeakerName：text" (Chinese or English colon).
Each distinct speaker is assigned a voice from VOICE_MAP (cycling through
DEFAULT_VOICES for any speaker not listed explicitly).

Usage:
    python3 generate_audio.py dialogues/dagong_dialogue.txt output/dagong_dialogue.mp3
"""

import argparse
import asyncio
from pathlib import Path

from tts_core import generate_to_file


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument(
        "--male-first",
        action="store_true",
        help="For speakers without a fixed voice, assign the male voice first instead of the female voice.",
    )
    parser.add_argument(
        "--slow",
        action="store_true",
        help="Generate speech at a slower rate.",
    )
    args = parser.parse_args()

    text = args.input.read_text(encoding="utf-8")

    def progress(i, total, speaker, line, voice):
        print(f"[{i}/{total}] {speaker} ({voice}): {line}")

    asyncio.run(generate_to_file(text, args.output, progress=progress, male_first=args.male_first, slow=args.slow))
    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()
