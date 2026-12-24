"""Voix du jeu : Qwen3-TTS (licence Apache 2.0). Aucune voix de personne réelle : elles sont inventées à partir d'une description.
1. python tools/voice.py gen  MODELES REFS SORTIE   une prise par réplique, relue par transcription, refaite si elle est mal dite ; reprend où il s'était arrêté
2. python tools/voice.py pack SORTIE                → game/assets/voice.bin + voice.json
MODELES : dossier avec Qwen3-TTS-12Hz-1.7B-Base et ws (openai/whisper-small). REFS : dossier avec v, p, s, a .wav et .txt."""
import sys,json,subprocess,os,re,unicodedata,difflib,hashlib
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import voice_lines as L
root=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');D=json.loads(subprocess.check_output(['node',root+'/tools/dump_names.mjs']))
def repliques():
    """(voix, clé, texte dit, sous-titre) par ordre d'importance"""
    J=[]
    for v,T in(('v',L.V),('p',L.P),('s',L.S)):
        for k,x in T.items(): J+=[(v,k,t,t) for t in x]
    maj=lambda s:s[0].upper()+s[1:]
    for i,n in D['equipes']:
        s,de=L.equipe(n); J+=[('p','#h'+i,f'À domicile ce soir, {s}.',None),('p','#a'+i,f'Et en face, {s}.',None),('v','#w'+i,f'Victoire {de} !',None),('a','%b'+i,f'Et le but pour {s} !',None)]
    J+=[('a',f'%n{n}',f'Marqué par le numéro {n} !',None) for n in D['nums']]
    for a in range(9):
        for b in range(9):
            if a+b==0 or abs(a-b)>6: continue
            t=(f'{"Un" if a==1 else maj(L.NB[a])} partout.' if a==b else f'{maj(L.NB[a])} à {L.NB[b]}.'); J.append(('p',f's{a}-{b}',t,None))
    # noms : N1 Élite d'abord ; les joueurs sans extrait sont annoncés par leur numéro
    for c in('fr1','eu','fr2'):
        q=D['joueurs'][c]; J+=[('a','%@'+n,n+' !',None) for n in q]+[('v','@'+n,n+' !',None) for n in q if c!='fr2']
    return [(v,k,t,u or t) for v,k,t,u in J]
nom=lambda v,k,t:v+hashlib.md5((k+'|'+t).encode()).hexdigest()[:14]
def norme(s):
    s=re.sub(r'\d+',lambda m:L.NB[int(m[0])] if int(m[0])<16 else m[0],s); s=unicodedata.normalize('NFD',s.lower()); return re.sub(r'[^a-z0-9]','',''.join(c for c in s if not unicodedata.combining(c)))
def gen(M,R,O):
    import torch,numpy as np,soundfile as sf,librosa,time
    from qwen_tts import Qwen3TTSModel; from qwen_tts.inference.qwen3_tts_model import VoiceClonePromptItem
    from transformers import WhisperForConditionalGeneration,AutoProcessor
    torch.set_num_threads(os.cpu_count()); os.makedirs(O,exist_ok=True)
    m=Qwen3TTSModel.from_pretrained(M+'/Qwen3-TTS-12Hz-1.7B-Base',device_map='cpu',dtype=torch.bfloat16); P=AutoProcessor.from_pretrained(M+'/ws'); W=WhisperForConditionalGeneration.from_pretrained(M+'/ws',dtype=torch.bfloat16)
    ref={v:m.create_voice_clone_prompt(ref_audio=f'{R}/{v}.wav',ref_text=open(f'{R}/{v}.txt').read().strip())[0] for v in'vpsa'}
    ref['p'].ref_spk_embedding=ref['v'].ref_spk_embedding   # même homme, lancé ou posé
    J=[j for j in repliques() if not os.path.exists(f'{O}/{nom(*j[:3])}.wav')]; print(len(J),'à faire',flush=True); t0=time.time(); B=16
    for b in range(0,len(J),B):
        reste=J[b:b+B]; best={}
        for essai in range(4):
            t2=time.time(); torch.manual_seed(1000*essai+b); mx=int(12*max(3,max(len(j[2]) for j in reste)/9+2.5))
            X,sr=m.generate_voice_clone(text=[j[2] for j in reste],language=['French']*len(reste),voice_clone_prompt=[ref[j[0]] for j in reste],max_new_tokens=mx)
            t1=time.time(); Y=[librosa.resample(x,orig_sr=sr,target_sr=16000) for x in X]; i=P(Y,sampling_rate=16000,return_tensors='pt'); T=P.batch_decode(W.generate(i.input_features.to(torch.bfloat16),language='fr',task='transcribe',max_new_tokens=60),skip_special_tokens=True)
            suite=[]; print('  voix',round(t1-t2),'relecture',round(time.time()-t1),flush=True)
            for j,x,t in zip(reste,X,T):
                n=difflib.SequenceMatcher(None,norme(j[2]),norme(t)).ratio(); y=librosa.effects.trim(x,top_db=38)[0]; d=len(y)/sr; attendu=len(j[2])/14+.35
                if d>2.6*attendu+.6 or d<.3*attendu: n-=.5
                k=j[:3]
                if k not in best or n>best[k][0]: best[k]=(n,y,t)
                if best[k][0]<(.62 if '@' in j[1] else .86): suite.append(j)
            if not suite or(essai==1 and all('@' in j[1] for j in suite)): break
            reste=suite
        for k,(n,y,t) in best.items():
            sf.write(f'{O}/{nom(*k)}.wav',y,sr)
            with open(O+'/notes.tsv','a') as h: h.write(f'{n:.2f}\t{len(y)/sr:.2f}\t{nom(*k)}\t{k[1]}\t{k[2]}\t{t}\n')
        print(b+B,'/',len(J),round(time.time()-t0),'s',flush=True)
def pack(O):
    from concurrent.futures import ThreadPoolExecutor
    notes={l.split('\t')[2]:float(l.split('\t')[0]) for l in open(O+'/notes.tsv')}
    J=[j for j in repliques() if notes.get(nom(*j[:3]),0)>=(.45 if '@' in j[1] else .7)]; print(len(repliques())-len(J),'répliques écartées')
    def enc(j):
        r=subprocess.run(['ffmpeg','-v','error','-i',f'{O}/{nom(*j[:3])}.wav','-af','highpass=f=75,acompressor=threshold=-22dB:ratio=2.5:attack=6:release=90:makeup=4dB,areverse,afade=d=0.03,areverse,speechnorm=p=0.85:e=6,alimiter=limit=0.89,volume=-4.5dB','-ar','24000','-ac','1','-b:a','32k','-f','mp3','-'],capture_output=True); assert r.returncode==0,r.stderr; return r.stdout
    with ThreadPoolExecutor(4) as ex: X=list(ex.map(enc,J))
    idx={};out=bytearray()
    N=dict(D['equipes'])                                  # dans le jeu, une équipe se retrouve par son nom : renommée, elle n'est plus annoncée
    for(v,k,t,u),x in zip(J,X):
        if k[:2] in('#h','#a','#w','%b'): k=k[:2]+N[k[2:]]
        idx.setdefault(k,[]).append([len(out),len(x),u]); out+=x
    open(root+'/game/assets/voice.bin','wb').write(out); json.dump(idx,open(root+'/game/assets/voice.json','w'),ensure_ascii=False,separators=(',',':')); print(len(J),'extraits',len(out)>>10,'Ko')
if __name__=='__main__': {'gen':gen,'pack':pack}[sys.argv[1]](*sys.argv[2:])
