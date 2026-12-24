from gera import *
import gera
def grade(H,sai='c'): return (MATRIZ if H else SIMPLES)+'''    if (_ColorGradingBlackLevel.x * _ColorGradingBlackLevel.z != 0.0) { half l = saturate(dot(c, (half3)(float3(0.219999999, 0.707000017, 0.0710000023) / _ColorGradingBlackLevel.y))); half k = (half)(_ColorGradingBlackLevel.x * _ColorGradingBlackLevel.z); k = k - k * l; c += (c - c * c) * k; }
    c = c * (half3)_ColorGradingGainContrast.xyz + (half3)(_ColorGradingLift.xyz * _ColorGradingGainContrast.xyz);
    if (_ColorGradingBlackLevel.w != 0.5) c = pow(c, (half)(_ColorGradingBlackLevel.w * 2.0));
'''
MAPA='''uniform float4 _ColorGradingBlackLevel; uniform float4 _ColorGradingGainContrast; uniform float4 _ColorGradingHSV; uniform float4 _ColorGradingLift; uniform sampler2D _BGTex2 : TEXUNIT0;
struct Ent { float4 p : TEXCOORD2; };
half4 main(Ent I) : COLOR0 { half4 t = tex2Dproj(_BGTex2, I.p.xyw); half3 c = %s;
%s
 return half4(c, t.a); }'''
def d(n):
    return subprocess.run(['w32','/root/w/sdk/host_tools/bin/psp2shaderperf.exe','-disasm','-stats',w('/tmp/ot/%s.gxp'%n)],capture_output=True,text=True,errors='replace').stdout
if __name__=='__main__':
    for H in (0,1):
        for nm,g in (('ramo',grade(H)),('curto',re.sub(r'(?m)^    if .*$','',grade(H)))):
            for div in ('t.rgb / max(t.a, (half)0.004)','t.a > (half)0.99 ? t.rgb : t.rgb / max(t.a, (half)0.004)'):
                print(H,nm,div[:12],[cyc(comp('m',MAPA%(div,g),*o)) for o in (('-O3','-fastmath','-nofastint'),('-O3','-fastmath','-nofastint','-fastprecision'))])
    comp('m',MAPA%('t.rgb / max(t.a, (half)0.004)',grade(1)),'-O3','-fastmath','-nofastint','-fastprecision'); print(d('m')[600:])
