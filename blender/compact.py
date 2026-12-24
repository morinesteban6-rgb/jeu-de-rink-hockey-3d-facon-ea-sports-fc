"""Allège un .glb sans perte visible : normales, couleurs, poids et UV rangés sur 8 ou 16 bits au lieu de 32. Lu tel quel par three.js.
python blender/compact.py game/assets/heads.glb …"""
import sys,json,struct,numpy as np
CT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}; NC=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4,MAT4=16)
def alleger(p):
    b=open(p,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); bin_=b[28+n:]; V=j['bufferViews']; A=j['accessors']
    if j.get('extras',{}).get('compact'): print(p,'déjà allégé'); return
    def lire(v,off,ct,k,c): o=V[v].get('byteOffset',0)+off; assert 'byteStride' not in V[v] or V[v]['byteStride']==k*CT[ct]().nbytes; return np.frombuffer(bin_,CT[ct],c*k,o).reshape(c,k)
    neuf={}; role={}
    for m in j['meshes']:
        for q in m['primitives']:
            for k,a in q['attributes'].items(): role[a]=k
            for t in q.get('targets',[]):
                for k,a in t.items(): role.setdefault(a,'M_'+k)
    def conv(r,x,A_):
        f=x.astype(np.float64)/({5121:255,5123:65535}.get(A_['componentType'],1))
        if r=='NORMAL': return 5122,np.round(f.clip(-1,1)*32767).astype(np.int16)
        if r=='M_NORMAL': return 5120,np.round(f.clip(-1,1)*127).astype(np.int8)
        if r=='COLOR_0': return 5121,np.round(f.clip(0,1)*255).astype(np.uint8)
        if r=='TEXCOORD_0' and f.min()>=0 and f.max()<=1: return 5123,np.round(f*65535).astype(np.uint16)
        if r=='WEIGHTS_0':
            w=np.round(f/f.sum(1,keepdims=True).clip(1e-9)*255).astype(int); w[np.arange(len(w)),w.argmax(1)]+=255-w.sum(1); return 5121,w.astype(np.uint8)
    for a,r in role.items():
        q=A[a]; k=NC[q['type']]
        if q['componentType']!=5126 and r!='COLOR_0': continue
        if 'bufferView' in q:
            c=conv(r,lire(q['bufferView'],q.get('byteOffset',0),q['componentType'],k,q['count']),q)
            if not c: continue
            neuf[q['bufferView']]=c[1]; assert q.get('byteOffset',0)==0
        if 'sparse' in q:
            v=q['sparse']['values']; c=conv(r,lire(v['bufferView'],v.get('byteOffset',0),q['componentType'],k,q['sparse']['count']),q)
            if not c: continue
            neuf[v['bufferView']]=c[1]
        elif 'bufferView' not in q:
            if r!='M_NORMAL': continue
            c=(5120,)
        q['componentType']=c[0]; q['normalized']=True; q.pop('min',None); q.pop('max',None)
    out=bytearray()
    for i,v in enumerate(V):
        d=neuf[i].tobytes() if i in neuf else bin_[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']]
        out+=b'\0'*(-len(out)%4); v['byteOffset']=len(out); v['byteLength']=len(d); v.pop('byteStride',None); out+=d
    out+=b'\0'*(-len(out)%4); j['buffers'][0]['byteLength']=len(out); j['extras']={'compact':1}
    for k in('extensionsUsed','extensionsRequired'): j[k]=sorted(set(j.get(k,[]))|{'KHR_mesh_quantization'})
    s=json.dumps(j,separators=(',',':')).encode(); s+=b' '*(-len(s)%4); open(p,'wb').write(struct.pack('<4sII',b'glTF',2,28+len(s)+len(out))+struct.pack('<I4s',len(s),b'JSON')+s+struct.pack('<I4s',len(out),b'BIN\0')+out); print(p,len(b),'->',28+len(s)+len(out))
if __name__=='__main__': [alleger(p) for p in sys.argv[1:]]
