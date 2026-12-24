#!/usr/bin/env python3
"""Transcribe an audio or video file on this machine with transcribe.cpp.

Run it with the micr-research runtime, which `rankings.py transcribe` prints:
    ~/.local/share/micr-research/venv/bin/python scripts/transcribe.py \
        --model MODEL.gguf --language en AUDIO

ffmpeg converts any input to the 16 kHz mono PCM the models expect, so video
files work too. Audio never leaves the machine.
"""
import argparse
import array
import json
from pathlib import Path
import shutil
import subprocess
import sys

try:
    import transcribe_cpp
except ImportError:
    sys.exit("transcribe-cpp is missing. Run `python3 scripts/rankings.py transcribe` for the install command.")


def pcm(audio):
    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg is required to decode audio.")
    raw = subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-i", str(audio), "-ac", "1", "-ar", "16000",
                          "-f", "s16le", "-"], stdout=subprocess.PIPE, check=True).stdout
    samples = array.array("h")
    samples.frombytes(raw)
    if sys.byteorder == "big":
        samples.byteswap()  # s16le is little-endian.
    return array.array("f", (sample / 32768.0 for sample in samples))


def srt_time(ms):
    hours, rest = divmod(int(ms), 3_600_000)
    minutes, rest = divmod(rest, 60_000)
    seconds, millis = divmod(rest, 1000)
    return f"{hours:02}:{minutes:02}:{seconds:02},{millis:03}"


def render(result, fmt):
    if fmt == "txt":
        return result.text.strip() + "\n"
    if fmt == "srt":
        blocks = [f"{index}\n{srt_time(segment.t0_ms)} --> {srt_time(segment.t1_ms)}\n{segment.text.strip()}\n"
                  for index, segment in enumerate(result.segments or [], start=1)]
        return "\n".join(blocks)
    return json.dumps({
        "text": result.text.strip(),
        "language": result.language or None,
        "segments": [{"start_ms": s.t0_ms, "end_ms": s.t1_ms, "text": s.text.strip()} for s in result.segments or []],
        "words": [{"start_ms": w.t0_ms, "end_ms": w.t1_ms, "text": w.text} for w in result.words or []],
    }, ensure_ascii=False, indent=2) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("audio", type=Path)
    parser.add_argument("--model", type=Path, required=True, help="GGUF model file")
    parser.add_argument("--language", help="Language code such as en or es; omit to let the model detect it")
    parser.add_argument("--format", choices=["txt", "srt", "json"], default="txt",
                        help="txt is plain text; srt and json keep timestamps (json adds words when available)")
    parser.add_argument("--output", type=Path, help="Write here instead of stdout")
    args = parser.parse_args()
    timestamps = {"txt": "none", "srt": "segment", "json": "word"}[args.format]
    with transcribe_cpp.Model(str(args.model)) as model, model.session() as session:
        result = session.run(pcm(args.audio), language=args.language, timestamps=timestamps)
    text = render(result, args.format)
    if args.output:
        args.output.write_text(text, encoding="utf-8")
        print(args.output)
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
