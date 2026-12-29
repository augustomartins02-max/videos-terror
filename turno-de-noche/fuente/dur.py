import json,os,numpy as np,wave
import soundfile as sf
from script import EP
D={}
for e in EP:
    for i,(s,t,p) in enumerate(EP[e]):
        k=f'{e}_{i:02d}';f=f'vf/{k}.wav'
        if os.path.exists(f):
            a,sr=sf.read(f)
            ix=np.where(np.abs(a)>.012)[0];lo=max(0,ix[0]-int(.04*sr));hi=min(len(a),ix[-1]+int(.09*sr));a=a[lo:hi]
            os.makedirs('vt',exist_ok=True)
            h=sr//30;n=len(a)//h;r=np.sqrt((a[:n*h].reshape(n,h)**2).mean(1));r=r/np.percentile(r,95);D[k]=len(a)/sr;sf.write(f'vt/{k}.wav',a/np.abs(a).max()*.9,sr)
        else:D[k]=.35+len(t)*.065;r=np.abs(np.sin(np.arange(int(D[k]*30))*.6))
        np.save(f'voice/{k}.npy',np.clip(r,0,1))
json.dump(D,open('voice/dur.json','w'))
for e in EP:print(e,sum(D[f'{e}_{i:02d}']+x[2] for i,x in enumerate(EP[e])))
