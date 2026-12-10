from kokoro_onnx import Kokoro
from pathlib import Path
import os
import numpy as np,soundfile as sf,json
p=Path(os.environ['BEAM_FILM_WORK'])
models = Path(os.environ['KOKORO_MODEL_DIR'])
k = Kokoro(str(models / 'kokoro-v1.0.onnx'), str(models / 'voices-v1.0.bin'))
script=[('nasa','Here is a real example from NASA. On this graph, black is the measured motion per unit force. Red is the model. Compare the heights of the peaks.'),('nasa','Across two hundred and sixty-two curves on this spacecraft test article, the typical amplitude difference was about a factor of three.'),('agent','A computer agent can propose a different joint model. We can test its understanding by asking where the change will help, then revealing measurements it has never seen.')]
meta=[]
for i,(scene,s) in enumerate(script):
 y,rate=k.create(s,voice='bf_emma',speed=.99,lang='en-gb');n=int(np.ceil((len(y)+18000)/1000))*1000
 sf.write(p/f'extra-{i}.wav',np.pad(y,(2400,n-2400-len(y))),rate)
 meta.append(dict(scene=scene,text=s,start=0,end=n/rate,speech_start=.1,speech_end=.1+len(y)/rate))
(p/'extra.json').write_text(json.dumps(meta))
