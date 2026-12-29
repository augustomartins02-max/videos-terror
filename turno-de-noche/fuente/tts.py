import sys,torch,soundfile as sf,os
sys.path.insert(0,'work');from script import EP
torch.set_num_threads(3)
_l=torch.load
torch.load=lambda *a,**k:_l(*a,**{**k,'map_location':'cpu'})
from chatterbox.mtl_tts import ChatterboxMultilingualTTS as C
m=C.from_pretrained(device='cpu')
only=[int(x) for x in sys.argv[1:]]
for e in only:
  for i,(s,t,_) in enumerate(EP[e]):
    f=f'work/voice/{e}_{i:02d}.wav'
    if os.path.exists(f):continue
    torch.manual_seed(19+i)
    ex=.85 if t.startswith('¡') else .55
    w=m.generate(t,language_id='es',audio_prompt_path='work/ref.wav' if s!='nino' else 'work/refn.wav',exaggeration=ex,cfg_weight=.4,temperature=.65)
    sf.write(f,w.squeeze().numpy(),m.sr);print(f,w.shape[-1]/m.sr,flush=True)
