import os,json,subprocess,numpy as np,soundfile as sf,re,sys,difflib,unicodedata
from script import L
T=[];t=.25;EN=[];WD=[];old=json.load(open('wcache.json')) if os.path.exists('wcache.json') else {}
m=None;nz=lambda s:re.sub(r'\W','',unicodedata.normalize('NFD',s.lower()).encode('ascii','ignore').decode())
os.makedirs('vt',exist_ok=True)
for i,(s,x,p) in enumerate(L):
    f=f'voice/{i:02d}.wav';W=x.split()
    if os.path.exists(f):
        o=f'vf/{i:02d}.wav'
        if not os.path.exists(o):subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-af','asetrate=24000*0.94,aresample=24000,atempo=1.10' if s=='n' else 'asetrate=24000*0.93,aresample=24000,atempo=1.06',o],check=True)
        a,sr=sf.read(o);ix=np.where(np.abs(a)>.015)[0];a=a[max(0,ix[0]-int(.04*sr)):ix[-1]+int(.10*sr)]
        sf.write(f'vt/{i:02d}.wav',a/np.abs(a).max()*.9,sr);n=len(a)/sr
        h=sr//30;k=len(a)//h;e=np.sqrt((a[:k*h].reshape(k,h)**2).mean(1));e=e/np.percentile(e,95)
        key=f'{i}:{n:.3f}:{x}'
        if key not in old:
            if m is None:
                from faster_whisper import WhisperModel;m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=2)
            from scipy.signal import resample_poly
            g,_=m.transcribe(resample_poly(a,16000,sr).astype('float32'),language='es',word_timestamps=True);w=[(q.word.strip(),q.start,q.end) for v in g for q in v.words]
            hs=''.join(q[0] for q in w);r=difflib.SequenceMatcher(None,nz(x),nz(hs)).ratio()
            if len(w)==len(W):ts=[(q[1],q[2]) for q in w]
            else: # map through character positions
                ch=[];[ch.extend([(q[1]+(q[2]-q[1])*j/max(1,len(nz(q[0]))),) for j in range(len(nz(q[0])))]) for q in w];N=sum(len(nz(q)) for q in W);ts=[];c=0
                for q in W:
                    l=max(1,len(nz(q)));a0=ch[min(len(ch)-1,int(c/N*len(ch)))][0];c+=l;ts.append((a0,ch[min(len(ch)-1,int(c/N*len(ch)))][0]))
            old[key]=ts;print('OK' if r>.93 else '??',i,round(r,2),round(n,2),'' if r>.93 else ' '.join(q[0] for q in w),flush=True)
        ts=old[key]
    else:
        n=len(x)*.068+.1;e=np.abs(np.sin(np.arange(int(n*30))*.55));c=0;ts=[]
        for q in W:ts.append((c/len(x)*n,(c+len(q))/len(x)*n));c+=len(q)+1
    T.append((round(t,3),round(t+n,3)));t+=n+p;EN.append([round(float(v),2) for v in np.clip(e,0,1.2)]);WD.append([(q,round(a,3),round(b,3)) for q,(a,b) in zip(W,ts)])
json.dump(old,open('wcache.json','w'));json.dump({'T':T,'end':round(t,3),'sp':[q[0] for q in L]},open('dur.json','w'));json.dump(EN,open('env.json','w'));json.dump(WD,open('words.json','w'));print('END',t)
