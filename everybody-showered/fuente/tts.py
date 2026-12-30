import sys,torch,soundfile as sf,os
from script import L
torch.set_num_threads(2)
_l=torch.load
torch.load=lambda *a,**k:_l(*a,**{**k,'map_location':'cpu'})
from chatterbox.mtl_tts import ChatterboxMultilingualTTS as C
m=C.from_pretrained(device='cpu')
for i,(s,t,_) in enumerate(L):
    if i%2!=int(sys.argv[1]):continue
    f=f'voice/{i:02d}.wav'
    if os.path.exists(f):continue
    torch.manual_seed(41+i)
    w=m.generate(t,language_id='en',audio_prompt_path='ref'+s+'.wav',exaggeration=.5 if s=='n' else .45,cfg_weight=.4,temperature=.65)
    sf.write(f,w.squeeze().numpy(),m.sr);print('OK',f,w.shape[-1]/m.sr,flush=True)
