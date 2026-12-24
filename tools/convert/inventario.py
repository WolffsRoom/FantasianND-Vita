# inventario.py: todas as texturas convertidas (bundle, nome, w, h, formato, mips, bytes, usada por sprite) -> /root/w/conv/texturas.pkl
import sys,os,glob,pickle; sys.path[:0]=['/root/w/conv']
import UnityPy
O='/root/w/psp2/Media/StreamingAssets/StandaloneWindows64/'
def um(k):
    r=[]
    try:
        for o in UnityPy.load(O+k).objects:
            if o.type.name!='Texture2D': continue
            x=o.read(); r.append((k,o.assets_file.name.lower(),o.path_id,x.m_Name,x.m_Width,x.m_Height,int(x.m_TextureFormat),x.m_MipCount,x.m_StreamData.size or len(x.image_data)))
    except Exception as e: r.append((k,'','','ERRO '+str(e)[:80],0,0,0,0,0))
    return r
if __name__=='__main__':
    from multiprocessing import get_context
    fs=[os.path.relpath(f,O) for d in('png','tga','jpg','tif','psd','scenes','prefab','asset','mat','spriteatlas') for f in glob.glob(O+'packA/'+d+'/*')]
    with get_context('fork').Pool(2,maxtasksperchild=400) as p: T=[x for r in p.imap_unordered(um,fs,8) for x in r]
    IX=pickle.load(open('/root/w/conv/indice.pkl','rb')); TI={};RE={}
    for v in IX.values(): TI.update(v[1]); RE.update(v[2])
    S={q for k,r in RE.items() if TI.get(k) in('Sprite','SpriteAtlas','Font') for q in r if TI.get(q)=='Texture2D'}
    T=[t+((t[1],t[2]) in S,) for t in T]; pickle.dump(T,open('/root/w/conv/texturas.pkl','wb')); print(len(T),sum(t[8] for t in T)>>20,'MB',[t for t in T if t[3].startswith('ERRO')][:5])
