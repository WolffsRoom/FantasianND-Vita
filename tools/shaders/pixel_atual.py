"""pixel_atual.py: shaders que copiavam a tela (GrabPass) so para ler o proprio pixel passam a le-lo do framebuffer (FRAGCOLOR do GXM).
Evita uma copia de 960x544 e a quebra da cena por quadro. Vale so quando a coordenada e a propria posicao na tela e o alvo e RGBA8."""
import pickle,re
SO_O_PIXEL={'Fantasian/PostEffect/FogPrepass':'v1.xy'}
def trocar(t,uv):
    t=re.sub(r'uniform sampler2D _GrabTexture[^\n]*\n','',t); t=t.replace(f'(tex2D(_GrabTexture, {uv})).xyzw','fbcolor'); assert '_GrabTexture' not in t,t
    t=t.replace('    float4 STARGET0 : COLOR0;','    __regformat unsigned char4 STARGET0 : COLOR0;')
    t=t.replace('Sai main(Ent I) {\n    Sai O;','__nativecolor Sai main(Ent I, __regformat unsigned char4 fb : FRAGCOLOR) {\n    Sai O;\n    float4 fbcolor = float4(fb) * (1.0 / 255.0);')
    return t.replace('O.STARGET0 = o0.xyzw;','O.STARGET0 = (unsigned char4)(saturate(o0.xyzw) * 255.0 + 0.5);')
if __name__=='__main__':
    T=pickle.load(open('T.pkl','rb')); n=0
    for k,v in T.items():
        if v and k[3]=='gxm' and v[2] in SO_O_PIXEL and v[1]=='progFragment':
            t=v[0]
            if 'nativecolor' in t or 'tex2D(_GrabTexture' not in t: continue
            d=dict(v[4]); d.pop('_GrabTexture',None); T[k]=(trocar(t,SO_O_PIXEL[v[2]]),v[1],v[2],v[3],d); n+=1
    pickle.dump(T,open('T.pkl','wb')); print(n,'variantes')
