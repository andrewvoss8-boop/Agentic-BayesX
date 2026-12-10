from kokoro_onnx import Kokoro
from pathlib import Path
import os
import json,numpy as np,soundfile as sf
p=Path(os.environ['BEAM_FILM_WORK'])
models = Path(os.environ['KOKORO_MODEL_DIR'])
k = Kokoro(str(models / 'kokoro-v1.0.onnx'), str(models / 'voices-v1.0.bin'))
lines=json.loads(Path(__file__).with_name('lines.json').read_text())
pieces=[];timing=[];start=0
for i,(scene,line) in enumerate(lines):
    y,rate=k.create(line,voice='bf_emma',speed=0.99,lang='en-gb')
    assert rate==24000 and np.max(np.abs(y))>0.01
    gap=1.9 if i==7 else (0.65 if i+1<len(lines) and lines[i+1][0]!=scene else 0.35)
    lead=0.20 if i==0 else 0.08
    duration=round((len(y)/rate+lead+gap)*24+0.5)/24
    end=start+round(duration*rate)
    pieces.extend([np.zeros(round(lead*rate)),y,np.zeros(end-start-len(y)-round(lead*rate))])
    timing.append(dict(scene=scene,text=line,start=start/rate,end=end/rate,speech_start=start/rate+lead,speech_end=start/rate+lead+len(y)/rate))
    start=end
    print(i,round(end/rate,2),flush=True)
sf.write(p/'narration.wav',np.concatenate(pieces),rate);(p/'cues.json').write_text(json.dumps(timing,indent=1))
