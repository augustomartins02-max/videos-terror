# cut anything the voice adds after the scripted sentence
import sys,re,os,soundfile as sf,numpy as np
from scipy.signal import resample_poly
from faster_whisper import WhisperModel
from script import L
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=2);nz=lambda s:re.sub(r'\W','',s.lower())
for i in map(int,sys.argv[1:]):
    f=f'voice/{i:02d}.wav';a,sr=sf.read(f);g,_=m.transcribe(resample_poly(a,2,3).astype('float32'),language='en',word_timestamps=True);W=[(q.word,q.start,q.end) for v in g for q in v.words]
    n=len(L[i][1].split());last=nz(L[i][1].split()[-1]);print(i,[(x,round(float(b),2)) for x,_,b in W])
    if len(W)>n and nz(W[n-1][0])==last:
        t0=int((W[n-1][2]-.05)*sr);h=int(.02*sr);e=np.array([np.sqrt((a[k:k+h]**2).mean()) for k in range(t0,len(a)-h,h)]);q=np.where(e<.008)[0];c=t0+(q[0]+3)*h
        sf.write(f,a[:c],sr);print('cut',i,c/sr)
        for d in('vf','vt'):
            p=f'{d}/{i:02d}.wav'
            if os.path.exists(p):os.remove(p)
