import json,re,unicodedata,sys
from faster_whisper import WhisperModel
from script import EP
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=4);out=json.load(open('words.json'))
nz=lambda s:re.sub(r'\W','',unicodedata.normalize('NFD',s.lower()).encode('ascii','ignore').decode())
import difflib,sys,soundfile as sf,numpy as np
from scipy.signal import resample_poly
def au(f):a,sr=sf.read(f);return resample_poly(a,16000,sr).astype('float32')
D=json.load(open('voice/dur.json'))
for e in [int(x) for x in sys.argv[1:]] or EP:
    for i,(s,t,p) in enumerate(EP[e]):
        k=f'{e}_{i:02d}';seg,_=m.transcribe(au(f'vt/{k}.wav'),language='es',word_timestamps=True);w=[(x.word.strip(),x.start,x.end) for g in seg for x in g.words]
        r=difflib.SequenceMatcher(None,nz(t),nz(''.join(x[0] for x in w))).ratio();W=t.split();d=D[k]
        if len(w)==len(W):ts=[(x[1],x[2]) for x in w]
        else:
            c=[len(x)+1 for x in W];a=0;ts=[]
            for n in c:ts.append((a/sum(c)*d,(a+n)/sum(c)*d));a+=n
        out[k]=[(x,*y) for x,y in zip(W,ts)]
        print(('OK ' if r>.93 else '?? ')+k,round(r,2),round(d,2),'' if r>.93 else ' '.join(x[0] for x in w),flush=True)
json.dump(out,open('words.json','w'))
