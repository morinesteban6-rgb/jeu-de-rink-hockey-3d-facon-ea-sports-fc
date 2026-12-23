"""Commentaires : synthèse Piper -> MP3 -> un seul paquet assets/voice.bin + index voice.json.
Usage : python tools/voice.py MODELE_UPMC.onnx MODELE_SIWIS.onnx"""
import sys,json,subprocess,wave,io,os,re
from concurrent.futures import ThreadPoolExecutor
from piper import PiperVoice,SynthesisConfig
sys.path.insert(0,os.path.dirname(__file__));import voice_lines as L
root=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');D=json.loads(subprocess.check_output(['node',root+'/tools/dump_names.mjs']))
jobs=[]
for k,v in L.G.items():
    hot=k.startswith(('goal','savebig','wood','bar','equal','penalty','trophy','lead'))
    for t in v: jobs.append(('g',k,t,.80 if hot else .90 if k!='lineup' else 1.0))
for k,v in L.S.items():
    for t in v: jobs.append(('s',k,t,.92))
for n in D['names']: jobs.append(('g','@'+n,n+' !',.95))
for i,n in D['teams']: jobs.append(('g','#'+i,n.replace(' RH',''),.92))
V={'g':PiperVoice.load(sys.argv[1]),'s':PiperVoice.load(sys.argv[2])}
def syn(j):
    v,k,t,ls=j;b=io.BytesIO()
    with wave.open(b,'wb') as w: V[v].synthesize_wav(t,w,syn_config=SynthesisConfig(speaker_id=1 if v=='g' else None,length_scale=ls*(1.02 if v=='g' else 1),noise_scale=.72,noise_w_scale=.85))
    r=subprocess.run(['ffmpeg','-v','error','-i','-','-af','silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,highpass=f=90,acompressor=threshold=-20dB:ratio=3:makeup=5dB,loudnorm=I=-15:TP=-1.5:LRA=7','-ar','22050','-ac','1','-b:a','40k','-f','mp3','-'],input=b.getvalue(),capture_output=True);assert r.returncode==0,r.stderr;return r.stdout
with ThreadPoolExecutor(4) as ex: R=list(ex.map(syn,jobs))
idx={};out=bytearray()
for (v,k,t,_),b in zip(jobs,R):
    idx.setdefault(k,[]).append([len(out),len(b),t.rstrip(' !') if k[0]=='@' else t]);out+=b
open(root+'/game/assets/voice.bin','wb').write(out);json.dump(idx,open(root+'/game/assets/voice.json','w'),ensure_ascii=False,separators=(',',':'));print(len(jobs),'clips',len(out)//1024,'Ko')
