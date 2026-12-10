"""Synthesise the briefing from the script. Cache clips by text so updated sections can be rerendered."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

ROOT = Path(__file__).resolve().parent
RATE = 24000


def stamp(seconds):
    millis = round(seconds * 1000)
    return f"{millis // 3600000:02}:{millis // 60000 % 60:02}:{millis // 1000 % 60:02},{millis % 1000:03}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scratch", type=Path)
    parser.add_argument("--models", type=Path, default=Path.home() / ".cache/kokoro")
    args = parser.parse_args()
    args.scratch.mkdir(parents=True, exist_ok=True)
    engine = None
    parts, cues = [], []
    position = 0
    for chapter in json.loads((ROOT / "script.json").read_text()):
        for index, line in enumerate(chapter["lines"]):
            key = hashlib.sha256(("bf_emma/en-gb/1.00/" + line).encode()).hexdigest()
            clip = args.scratch / f"{key}.wav"
            if not clip.exists():
                if engine is None:
                    engine = Kokoro(str(args.models / "kokoro-v1.0.onnx"), str(args.models / "voices-v1.0.bin"))
                samples, rate = engine.create(line, voice="bf_emma", speed=1.0, lang="en-gb")
                assert rate == RATE and np.max(np.abs(samples)) > .02
                sf.write(clip, samples, RATE)
            samples, rate = sf.read(clip)
            assert rate == RATE
            lead = 9600 if index == 0 else 2000
            tail = 12000 if index == len(chapter["lines"]) - 1 else 3800
            start = position + lead
            end = start + len(samples)
            parts.extend([np.zeros(lead), samples, np.zeros(tail)])
            cues.append(dict(scene=chapter["id"], text=line, start=start / RATE, end=end / RATE,
                             scene_frame_start=position / RATE))
            position = end + tail
    sf.write(args.scratch / "narration.wav", np.concatenate(parts), RATE)
    (args.scratch / "timing.json").write_text(json.dumps(cues, indent=2))
    (ROOT / "briefing.srt").write_text("\n\n".join(
        f"{i}\n{stamp(c['start'])} --> {stamp(c['end'])}\n{c['text']}" for i, c in enumerate(cues, 1)) + "\n")
    print(f"{len(cues)} narrated cues, {position / RATE:.2f} seconds")


if __name__ == "__main__":
    main()
