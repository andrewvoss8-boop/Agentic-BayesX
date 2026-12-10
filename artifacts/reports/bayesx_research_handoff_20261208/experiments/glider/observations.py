"""Read a requested class of UFF datasets; other numeric payloads never enter memory as observations."""
import itertools
import numpy as np

def channel(text):
    _,node,direction=text.split(':')
    return int(node),direction

def read_curves(path, target=False):
    values={}
    with path.open() as f:
        for line in f:
            if line.strip()!='58':continue
            head=[v.strip() for v in itertools.islice(f,11)]
            response,drive=map(channel,head[0].removeprefix('FRF for ').split('/'))
            if target:
                use=response==(102,'S')
            else:
                use=response[1]=='+Z' and response[0]<100 and head[8].split()[-1]=='m/s^2'
            if not use:continue
            assert head[6].split()[:3]==['5','2561','1']
            assert np.isclose(float(head[6].split()[4]),.1)
            if target:assert head[8].split()[-1]=='uE'
            lines=[]
            for line in f:
                if line.strip()=='-1':break
                lines.append(line)
            nums=np.fromstring(' '.join(lines),sep=' ')
            assert 2*2561<=nums.size<=2*2561+5 and np.all(nums[2*2561:]==0)
            nums=nums[:2*2561]
            assert np.isfinite(nums).all()
            values[response,drive]=(nums[::2]+1j*nums[1::2])[50:501]
    return values
