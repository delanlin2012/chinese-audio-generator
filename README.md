# Chinese listening audio generator

Generates MP3 audio from a Chinese script using free Microsoft Edge TTS voices
(via [edge-tts](https://github.com/rany2/edge-tts)).

## Setup

```bash
pip install -r requirements.txt
# pydub needs ffmpeg installed on the system
```

## Input format

Plain text file, one turn per line, formatted as `Speaker：line` (Chinese or
English colon). Lines without a recognised speaker are spoken by `旁白`
(narrator). Each speaker is mapped to a distinct voice in `VOICE_MAP`
(`tts_core.py`); unlisted speakers cycle through `DEFAULT_VOICES`.

See `dialogues/dagong_monologue.txt` (single-speaker passage) and
`dialogues/dagong_dialogue.txt` (two-way Q&A dialogue) for examples, both
based on the 打工 listening text in `Listening/3B Exercises.tex`.

For speakers without a fixed voice in `VOICE_MAP`, the first new speaker gets
the female voice (`zh-CN-XiaoxiaoNeural`) and the second gets the male voice
(`zh-CN-YunxiNeural`) by default. Pass `--male-first` (CLI) or select "Male
voice first" (web app) to swap that order.

Pass `--slow` (CLI) or select "Slower" (web app) to generate speech at a
reduced rate (`SLOW_RATE` in `tts_core.py`, default `-25%`).

## Command line usage

```bash
python3 generate_audio.py dialogues/dagong_dialogue.txt output/dagong_dialogue.mp3
python3 generate_audio.py --male-first --slow dialogues/dagong_dialogue.txt output/dagong_dialogue.mp3
```

This produces a single MP3 with each turn spoken in its assigned voice and a
short pause between turns.

## Web app

```bash
python3 app.py
```

Then open http://localhost:5000, paste or upload a script, and click
"Generate & Download MP3".

## Note

This requires outbound network access to `speech.platform.bing.com`
(Microsoft's free Edge TTS endpoint).
