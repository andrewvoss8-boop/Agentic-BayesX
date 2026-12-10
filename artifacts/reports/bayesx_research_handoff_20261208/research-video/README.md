# BayesX research briefing

Five-minute overview for Andrew Voss, with British English narration. The embedded subtitle track and standalone SRT both contain 29 cues. It explains the vehicle-level question, information transfer across a spacecraft flange, the glider symmetry failure and orientation bound, the matched margin comparison, and the next installation experiment.

The latest source status is December 10, 2026. On the glider, the five-degree axis envelope does not explain the 10 Hz cross-axis response. The video presents the most useful next discriminator, measuring a phase-consistent mode shape around the vehicle. It does not identify a structural cause.

## Files

- `script.json` is the narration and scene text.
- `narration.py` creates British English speech and cue timings.
- `render.py` creates schematic slides, encodes the video, and muxes captions.
- `briefing.srt` is the standalone subtitle file.
- `bayesx-research-briefing.mp4` is the finished H.264 video.

## Rebuild

The original production Mac used Python with `kokoro_onnx`, NumPy and SoundFile, the Kokoro model files, and FFmpeg. The generated narration cache is intentionally stored in scratch. Set paths to the model files and FFmpeg for another machine.

```sh
python3 research-video/narration.py /path/to/scratch --models /path/to/kokoro-models
python3 research-video/render.py /path/to/scratch --ffmpeg /path/to/ffmpeg
```

The checked render is 1280 × 720 at 24 frames per second, 4 minutes 47 seconds, with AAC narration and an embedded text subtitle stream. The narration is synthesized, not Andrew's voice.
