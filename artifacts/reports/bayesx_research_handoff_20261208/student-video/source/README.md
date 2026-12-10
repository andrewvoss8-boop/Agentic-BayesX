# Building the student film

The project created the diagrams, scene sequence, worked example, narration and captions for “Where would you put the next sensor?” The NASA scene crops the original test-versus-FEM figure for drive 11101X and response 9203Z. Its source, selection and scoring method are documented with the survey analysis. The numerical beam example in the film is illustrative. [Original NASA figure](../../tier4-result/representative-nasa-curve.png) · [Survey analysis](../../tier4-result/README.md) · [Worked example](../../student-project.md)

The delivered version has 24 caption cues, 4,480 frames, 1280 × 720 H.264 video at 24 fps, and 24 kHz AAC narration. Its duration is 186.667 seconds. Captions appear in the video and are supplied separately as SRT. The cue record includes final order, caption line breaks, scene duration and speech onset. [Video](../where-would-you-put-the-sensor.mp4) · [Captions](../where-would-you-put-the-sensor.srt) · [Final production cues](final-cues.json)

To edit the original narration use [lines.json](lines.json) and the three additional NASA/agent passages in [extra.py](extra.py). Kokoro v1.0 supplies synthetic British English female voice `bf_emma`, speed 0.99, language `en-gb`. The renderer draws diagrams using Pillow and encodes H.264/AAC using FFmpeg. Its defaults use the original Mac fonts Avenir Next and Georgia. The project supplies the authored scripts, timing and NASA figure. Obtain the Kokoro ONNX model and voices file separately. Third-party software and fonts are external dependencies.

Run the following from this source directory in an environment with NumPy, Pillow, SoundFile, kokoro-onnx, ONNX Runtime and FFmpeg. On the handoff Mac the available versions were NumPy 2.5.3, Pillow 12.3.0, SoundFile 0.14.0, kokoro-onnx 0.6.1 and ONNX Runtime 1.30.0. The handoff copies of the scripts resolve input files relative to their source and let you select output, model, executable and font paths.

```sh
export BEAM_FILM_WORK="$(mktemp -d)"
export KOKORO_MODEL_DIR="$HOME/.cache/kokoro"
python voice.py
python extra.py
python animate.py
```

The model directory must contain `kokoro-v1.0.onnx` and `voices-v1.0.bin`. Set `FFMPEG` if the executable is outside the active PATH. On another platform set `BEAM_SANS_FONT` and `BEAM_SERIF_FONT` to font files that Pillow can open. Changing fonts can change caption wrapping. The new video and SRT appear in `$BEAM_FILM_WORK/rendered`. Compare the generated SRT and timing with the delivered versions when exact caption timing matters.

The handoff check reproduced all 24 mid-scene reference frames byte-for-byte from the portable renderer and the original production audio. The 24 stored final cues also regenerated the distributed SRT byte-for-byte. Stream inspection verified the frame count, timing, audio rate and codecs above. Speech synthesis and complete video encoding were last run during original production.
